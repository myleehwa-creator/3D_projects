"""
Native Autodesk Inventor 2026 Assembly (.iam) Builder & Interference Checker — Rev 2.0.
Assembles Separated Pump Mount (X = 609.6 mm) + Seesaw Push-to-Open Purge Valve (X = 702.0 mm).
"""

import math
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))
import config as cfg
import inv_helpers as ih
from build_inventor_parts import build_all_ipts, INV_OUT_DIR


def _make_matrix(tg, tx_mm=0.0, ty_mm=0.0, tz_mm=0.0, rot_y_deg=0.0):
    m = tg.CreateMatrix()
    if abs(rot_y_deg) > 1e-6:
        m.SetToRotation(math.radians(rot_y_deg), tg.CreateVector(0.0, 1.0, 0.0), tg.CreatePoint(0.0, 0.0, 0.0))
    m.SetTranslation(tg.CreateVector(ih.mm(tx_mm), ih.mm(ty_mm), ih.mm(tz_mm)))
    return m


def build_assembly(inv, paths: dict) -> str:
    print("\nBuilding native Inventor 2026 Assembly (Rev 2.0): 00_Full_Gripper_Assembly.iam ...")
    asm_doc = ih.new_asm_doc(inv)
    acd = asm_doc.ComponentDefinition
    occs = acd.Occurrences
    tg = inv.TransientGeometry

    # 1. Grounded Aluminum Square Tube
    occ_tube = occs.Add(paths["tube"], _make_matrix(tg, 0.0, 0.0, 0.0))
    occ_tube.Grounded = True

    # 2. 12x Suction Cups along bottom centerline (X = 100.85..1118.35 mm @ 92.5 mm pitch)
    for cx in cfg.CUP_X_POSITIONS:
        occ_c = occs.Add(paths["cup"], _make_matrix(tg, cx, 0.0, -cfg.TUBE_HALF))
        occ_c.Grounded = True

    # 3. Pump Dummy docked vertically at center (X = 609.6 mm, low-profile Z = 47.0 mm)
    occ_pump = occs.Add(paths["pump"], _make_matrix(tg, cfg.X_CENTER, 0.0, cfg.PUMP_BASE_Z))
    occ_pump.Grounded = True

    # 4. Simplified Center Pump Docking Manifold & TPU Sleeve (X = 609.6 mm)
    occ_p01 = occs.Add(paths["p01"], _make_matrix(tg, cfg.X_CENTER, 0.0, 0.0))
    occ_p01.Grounded = True

    occ_p02 = occs.Add(paths["p02"], _make_matrix(tg, cfg.X_CENTER, 0.0, 0.0))
    occ_p02.Grounded = True

    # 5. Separated Seesaw Push-to-Open Purge Valve (X = 702.0 mm, right next to RH Handle!)
    occ_p03a = occs.Add(paths["p03a"], _make_matrix(tg, cfg.PURGE_VALVE_X, 0.0, 0.0))
    occ_p03a.Grounded = True

    occ_p03b = occs.Add(paths["p03b"], _make_matrix(tg, cfg.PURGE_VALVE_X, 0.0, 0.0))
    occ_p03b.Grounded = True

    # 6. Sleek Operator Handles LH & RH (X = 609.6 ± 150.0 mm)
    occ_p04_lh = occs.Add(paths["p04_lh"], _make_matrix(tg, cfg.HANDLE_LH_X, 0.0, 0.0))
    occ_p04_lh.Grounded = True

    occ_p04_rh = occs.Add(paths["p04_rh"], _make_matrix(tg, cfg.HANDLE_RH_X, 0.0, 0.0))
    occ_p04_rh.Grounded = True

    # 7. Tube End Caps x2
    occ_p05_lh = occs.Add(paths["p05"], _make_matrix(tg, -cfg.END_CAP_FLANGE_THK, 0.0, 0.0, rot_y_deg=+90.0))
    occ_p05_lh.Grounded = True

    occ_p05_rh = occs.Add(paths["p05"], _make_matrix(tg, cfg.TUBE_LENGTH + cfg.END_CAP_FLANGE_THK, 0.0, 0.0, rot_y_deg=-90.0))
    occ_p05_rh.Grounded = True

    # 8. 3D-Printable TPU Gaskets, Soft Seal Pad & Compliant Bellows Return Spring (Prusa XL Ready!)
    occ_p06a = occs.Add(paths["p06a"], _make_matrix(tg, cfg.X_CENTER, 0.0, 0.0))
    occ_p06a.Grounded = True

    occ_p06b = occs.Add(paths["p06b"], _make_matrix(tg, cfg.PURGE_VALVE_X, 0.0, 0.0))
    occ_p06b.Grounded = True

    occ_p06c = occs.Add(paths["p06c"], _make_matrix(tg, cfg.PURGE_VALVE_X, 0.0, 0.0))
    occ_p06c.Grounded = True

    occ_p07 = occs.Add(paths["p07"], _make_matrix(tg, cfg.PURGE_VALVE_X + cfg.SEESAW_SPRING_X, 0.0, 0.0))
    occ_p07.Grounded = True

    asm_doc.Update()

    # ---------------- NATIVE INVENTOR INTERFERENCE ANALYSIS ----------------
    print("\n" + "=" * 92)
    print(" NATIVE AUTODESK INVENTOR 2026 INTERFERENCE ANALYSIS (100% PRUSA XL PRINTABLE)")
    print("=" * 92)
    set_tube = inv.TransientObjects.CreateObjectCollection()
    set_tube.Add(occ_tube)

    printed_occs = [
        ("01_Center_Manifold_Body",      occ_p01),
        ("02_TPU_Docking_Sleeve",        occ_p02),
        ("03A_Seesaw_Valve_Base",        occ_p03a),
        ("03B_Seesaw_Purge_Lever",       occ_p03b),
        ("04_Operator_Handle_LH",        occ_p04_lh),
        ("04_Operator_Handle_RH",        occ_p04_rh),
        ("05_Tube_End_Cap_LH",           occ_p05_lh),
        ("05_Tube_End_Cap_RH",           occ_p05_rh),
        ("06A_TPU_Pump_Manifold_Gasket", occ_p06a),
        ("06B_TPU_Seesaw_Base_Gasket",   occ_p06b),
        ("06C_TPU_Seesaw_Seal_Pad",      occ_p06c),
        ("07_TPU_Return_Bellows_Spring", occ_p07),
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
        print(f"  Tube vs {lbl:<28} | Count: {res.Count} | Vol: {vol_mm3:7.3f} mm³ | {'PASS' if ok else 'FAIL'}")

    for lbl, oa, ob in [
        ("Seesaw Base vs Seesaw Lever",     occ_p03a, occ_p03b),
        ("Seesaw Base vs Pump Manifold",    occ_p03a, occ_p01),
        ("Seesaw Base vs RH Handle",        occ_p03a, occ_p04_rh),
        ("Seesaw Lever vs RH Handle",       occ_p03b, occ_p04_rh),
        ("06A Gasket vs Pump Manifold",     occ_p06a, occ_p01),
        ("06B Gasket vs Seesaw Base",       occ_p06b, occ_p03a),
        ("06C Seal Pad vs Seesaw Base",     occ_p06c, occ_p03a),
        ("06C Seal Pad vs Seesaw Lever",    occ_p06c, occ_p03b),
        ("07 Bellows Spring vs Seesaw Base",occ_p07,  occ_p03a),
        ("07 Bellows Spring vs Seesaw Lvr", occ_p07,  occ_p03b),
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

    sa = inv.TransientObjects.CreateObjectCollection()
    sb = inv.TransientObjects.CreateObjectCollection()
    sa.Add(occ_p02)
    sb.Add(occ_pump)
    res_sp = acd.AnalyzeInterference(sa, sb)
    vol_sp = sum(res_sp.Item(k).Volume * 1000.0 for k in range(1, res_sp.Count + 1))
    print(f"  TPU Sleeve vs Pump Nozzle          | Count: {res_sp.Count} | Vol: {vol_sp:7.2f} mm³ (Intentional 0.35mm TPU fit)")
    print("=" * 90)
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
