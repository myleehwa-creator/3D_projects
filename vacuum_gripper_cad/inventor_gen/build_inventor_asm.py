"""
Native Autodesk Inventor 2026 Assembly (.iam) Builder & Interference Checker.

Places all native .ipt components into 00_Full_Gripper_Assembly.iam in exact working
coordinates, grounds the 6061 aluminum square tube, locks all printed/hardware
components cleanly, runs Inventor's native AnalyzeInterference() engine, and saves
the complete native assembly!
"""

import math
import os
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))
import config as cfg
import inv_helpers as ih
from build_inventor_parts import build_all_ipts, INV_OUT_DIR


def _make_matrix(tg, tx_mm=0.0, ty_mm=0.0, tz_mm=0.0, rot_y_deg=0.0):
    """Builds a 4x4 Inventor transformation matrix (translation in mm -> cm, optional Y rotation)."""
    m = tg.CreateMatrix()
    if abs(rot_y_deg) > 1e-6:
        m.SetToRotation(math.radians(rot_y_deg), tg.CreateVector(0.0, 1.0, 0.0), tg.CreatePoint(0.0, 0.0, 0.0))
    m.SetTranslation(tg.CreateVector(ih.mm(tx_mm), ih.mm(ty_mm), ih.mm(tz_mm)))
    return m


def build_assembly(inv, paths: dict) -> str:
    print("\nBuilding native Inventor 2026 Assembly: 00_Full_Gripper_Assembly.iam ...")
    asm_doc = ih.new_asm_doc(inv)
    acd = asm_doc.ComponentDefinition
    occs = acd.Occurrences
    tg = inv.TransientGeometry

    # 1. Grounded Reference Aluminum Square Tube at Global Origin
    occ_tube = occs.Add(paths["tube"], _make_matrix(tg, 0.0, 0.0, 0.0))
    occ_tube.Grounded = True

    # 2. 12x Suction Cups (McMaster 5427A642) along bottom centerline (X = 100.85..1118.35 mm @ 92.5 mm pitch)
    occ_cups = []
    for i, cx in enumerate(cfg.CUP_X_POSITIONS, start=1):
        occ_c = occs.Add(paths["cup"], _make_matrix(tg, cx, 0.0, -cfg.TUBE_HALF))
        occ_c.Grounded = True
        occ_cups.append(occ_c)

    # 3. ETENWOLF AIR 3 Pump Dummy docked vertically at center (X = 609.6 mm, Z = 75.0 mm)
    occ_pump = occs.Add(paths["pump"], _make_matrix(tg, cfg.X_CENTER, 0.0, cfg.PUMP_BASE_Z))
    occ_pump.Grounded = True

    # 4. Printed Parts positioned in exact working coordinates
    occ_p01 = occs.Add(paths["p01"], _make_matrix(tg, cfg.X_CENTER, 0.0, 0.0))
    occ_p01.Grounded = True

    occ_p02 = occs.Add(paths["p02"], _make_matrix(tg, cfg.X_CENTER, 0.0, 0.0))
    occ_p02.Grounded = True

    occ_p03 = occs.Add(paths["p03"], _make_matrix(tg, cfg.X_CENTER, 0.0, 0.0))
    occ_p03.Grounded = True

    occ_p04_lh = occs.Add(paths["p04_lh"], _make_matrix(tg, cfg.HANDLE_LH_X, 0.0, 0.0))
    occ_p04_lh.Grounded = True

    occ_p04_rh = occs.Add(paths["p04_rh"], _make_matrix(tg, cfg.HANDLE_RH_X, 0.0, 0.0))
    occ_p04_rh.Grounded = True

    # 5. Tube End Caps x2 (native +Z plug rotated ±90° about Y into tube ends)
    occ_p05_lh = occs.Add(
        paths["p05"],
        _make_matrix(tg, -cfg.END_CAP_FLANGE_THK, 0.0, 0.0, rot_y_deg=+90.0),
    )
    occ_p05_lh.Grounded = True

    occ_p05_rh = occs.Add(
        paths["p05"],
        _make_matrix(tg, cfg.TUBE_LENGTH + cfg.END_CAP_FLANGE_THK, 0.0, 0.0, rot_y_deg=-90.0),
    )
    occ_p05_rh.Grounded = True

    asm_doc.Update()

    # ---------------- NATIVE INVENTOR INTERFERENCE ANALYSIS ----------------
    print("\n" + "=" * 86)
    print(" NATIVE AUTODESK INVENTOR 2026 INTERFERENCE ANALYSIS (AnalyzeInterference)")
    print("=" * 86)
    set_tube = inv.TransientObjects.CreateObjectCollection()
    set_tube.Add(occ_tube)

    printed_occs = [
        ("01_Center_Manifold_Body", occ_p01),
        ("02_TPU_Docking_Sleeve",   occ_p02),
        ("03_Purge_Flapper_Door",   occ_p03),
        ("04_Operator_Handle_LH",   occ_p04_lh),
        ("04_Operator_Handle_RH",   occ_p04_rh),
        ("05_Tube_End_Cap_LH",      occ_p05_lh),
        ("05_Tube_End_Cap_RH",      occ_p05_rh),
    ]

    all_ok = True
    for lbl, occ in printed_occs:
        s_part = inv.TransientObjects.CreateObjectCollection()
        s_part.Add(occ)
        res = acd.AnalyzeInterference(set_tube, s_part)
        vol_mm3 = sum(res.Item(k).Volume * 1000.0 for k in range(1, res.Count + 1))
        ok = vol_mm3 < 1e-2
        if not ok:
            all_ok = False
        print(f"  Tube vs {lbl:<26} | Count: {res.Count} | Vol: {vol_mm3:7.3f} mm³ | {'PASS' if ok else 'FAIL'}")

    # Check Manifold vs Flapper & Flapper vs RH Handle
    for lbl, oa, ob in [
        ("Manifold vs Flapper (Closed)", occ_p01, occ_p03),
        ("Flapper Lever vs RH Handle",   occ_p03, occ_p04_rh),
    ]:
        sa = inv.TransientObjects.CreateObjectCollection()
        sb = inv.TransientObjects.CreateObjectCollection()
        sa.Add(oa)
        sb.Add(ob)
        res = acd.AnalyzeInterference(sa, sb)
        vol_mm3 = sum(res.Item(k).Volume * 1000.0 for k in range(1, res.Count + 1))
        ok = vol_mm3 < 1e-2
        if not ok:
            all_ok = False
        print(f"  {lbl:<34} | Count: {res.Count} | Vol: {vol_mm3:7.3f} mm³ | {'PASS' if ok else 'FAIL'}")

    # Check TPU Sleeve vs Pump Nozzle (intentional 0.35 mm crush rib overlap)
    sa = inv.TransientObjects.CreateObjectCollection()
    sb = inv.TransientObjects.CreateObjectCollection()
    sa.Add(occ_p02)
    sb.Add(occ_pump)
    res_sp = acd.AnalyzeInterference(sa, sb)
    vol_sp = sum(res_sp.Item(k).Volume * 1000.0 for k in range(1, res_sp.Count + 1))
    print(f"  TPU Sleeve vs Pump Nozzle          | Count: {res_sp.Count} | Vol: {vol_sp:7.2f} mm³ (Intentional 0.35mm TPU fit)")
    print("=" * 86)
    print(f"NATIVE INVENTOR CHECK STATUS: {'ALL CHECKS PASSED' if all_ok else 'ISSUES DETECTED'}\n")

    asm_path = str(INV_OUT_DIR / "00_Full_Gripper_Assembly.iam")
    ih.save_and_close(asm_doc, asm_path)
    print(f"Saved native assembly: {asm_path}")

    if not all_ok:
        raise RuntimeError("Native Inventor interference check detected issues!")
    return asm_path


if __name__ == "__main__":
    inv, created = ih.get_inventor(visible=False)
    try:
        paths = build_all_ipts(inv)
        build_assembly(inv, paths)
    finally:
        if created:
            inv.Quit()
