"""
Native Autodesk Inventor 2026 Parametric Part (.ipt) Generator — Rev 2.0.
Separated Center Pump Docking Mount (X=609.6) + Dedicated Seesaw Push-to-Open Purge Valve (X=702.0).

Generates 10 native Inventor .ipt parts with live UserParameters (fx) & clean named feature trees:
  Reference Hardware:
    - Ref_Aluminum_Square_Tube_6061.ipt  (Dual top ports: Pump Slot + Seesaw Purge Port)
    - Ref_Suction_Cup_5427A642.ipt
    - Ref_ETENWOLF_AIR3_Pump.ipt
  3D-Printable Parts:
    - 01_Center_Manifold_Body.ipt        (Simplified Low-Profile Pump Docking Manifold)
    - 02_TPU_Docking_Sleeve.ipt
    - 03A_Seesaw_Valve_Base.ipt          (Separated Purge Base + Clevis Fulcrum + Spring Pocket)
    - 03B_Seesaw_Purge_Lever.ipt         (Push-Down Seesaw Thumb Rocker)
    - 04_Operator_Handle_LH.ipt
    - 04_Operator_Handle_RH.ipt
    - 05_Tube_End_Cap.ipt
"""

import os
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))
import config as cfg
import inv_helpers as ih

INV_OUT_DIR = PROJECT_DIR / "inventor"


def build_ref_aluminum_tube(inv) -> str:
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "TUBE_OD":        (f"{cfg.TUBE_OD} mm", ih.kMillimeterLengthUnits, "1x1 in 6061 Aluminum tube OD"),
        "TUBE_WALL":      (f"{cfg.TUBE_WALL} mm", ih.kMillimeterLengthUnits, "1/8 in wall thickness"),
        "TUBE_LENGTH":    (f"{cfg.TUBE_LENGTH} mm", ih.kMillimeterLengthUnits, "4 ft tube length"),
        "CUP_PITCH":      (f"{cfg.CUP_PITCH} mm", ih.kMillimeterLengthUnits, "12-cell M10 half-cut pitch"),
        "PURGE_VALVE_X":  (f"{cfg.PURGE_VALVE_X} mm", ih.kMillimeterLengthUnits, "Separated seesaw purge port X"),
    })

    # 1. Hollow Square Tube Profile on YZ Plane (X = 0..1219.2 mm)
    sk_tube = cd.Sketches.Add(cd.WorkPlanes.Item(1))
    sk_tube.Name = "Sketch_Tube_Profile"
    ih.sketch_rounded_rect_yz(sk_tube, tg, 0.0, 0.0, cfg.TUBE_OD, cfg.TUBE_OD, cfg.TUBE_OUTER_RADIUS)
    ih.sketch_rounded_rect_yz(sk_tube, tg, 0.0, 0.0, cfg.TUBE_INNER_BORE, cfg.TUBE_INNER_BORE, cfg.TUBE_INNER_RADIUS)
    ih.extrude_sketch(cd, sk_tube, "TUBE_LENGTH", ih.kPositiveExtentDirection, ih.kJoinOperation, "Extrude_Square_Tube")

    # 2. Top Center Pump Air Slot (30 x 19 mm rounded slot at X = 609.6 mm)
    wp_top = ih.get_offset_plane(cd, 3, cfg.TUBE_HALF + 0.5)
    sk_slot = cd.Sketches.Add(wp_top)
    sk_slot.Name = "Sketch_Pump_Air_Slot"
    ih.sketch_slot_xy(sk_slot, tg, cfg.X_CENTER, 0.0, cfg.TOP_SLOT_LEN_X, cfg.TOP_SLOT_WID_Y)
    ih.extrude_sketch(cd, sk_slot, cfg.TUBE_WALL + 1.5, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_Pump_Air_Slot")

    # 3. Separated Top Seesaw Purge Port (22 x 19 mm rounded opening at X = 702.0 mm)
    sk_purge = cd.Sketches.Add(wp_top)
    sk_purge.Name = "Sketch_Seesaw_Purge_Port"
    ih.sketch_rounded_rect_xy(sk_purge, tg, cfg.PURGE_VALVE_X, 0.0, cfg.PURGE_TUBE_PORT_X, cfg.PURGE_TUBE_PORT_Y, 4.0)
    ih.extrude_sketch(cd, sk_purge, cfg.TUBE_WALL + 1.5, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_Seesaw_Purge_Port")

    # 4. Four Top M4 Tapped Mounting Holes (2 for Center Pump Mount + 2 for Seesaw Valve Base)
    sk_m4 = cd.Sketches.Add(wp_top)
    sk_m4.Name = "Sketch_Top_M4_Holes"
    for mx in [
        cfg.X_CENTER - cfg.MANIFOLD_MOUNT_OFFSET_X,
        cfg.X_CENTER + cfg.MANIFOLD_MOUNT_OFFSET_X,
        cfg.PURGE_VALVE_X + cfg.PURGE_MOUNT_X_LOCAL,
        cfg.PURGE_VALVE_X + cfg.PURGE_MOUNT_X_RIGHT,
    ]:
        ih.sketch_circle_xy(sk_m4, tg, mx, 0.0, cfg.M4_TAP_DIA)
    ih.extrude_sketch(cd, sk_m4, cfg.TUBE_WALL + 1.5, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_Top_M4_Mount_Holes")

    # 5. 12 Bottom Suction Cup Ports (X = 100.85..1118.35 mm @ 92.5 mm pitch)
    wp_bot = ih.get_offset_plane(cd, 3, -cfg.TUBE_HALF - 0.5)
    sk_ports = cd.Sketches.Add(wp_bot)
    sk_ports.Name = f"Sketch_12x_Cup_Ports_{cfg.CUP_THREAD.replace('/', '_')}"
    port_dia = cfg.CUP_THREAD_SPECS[cfg.CUP_THREAD]["tap_dia"]
    for cx in cfg.CUP_X_POSITIONS:
        ih.sketch_circle_xy(sk_ports, tg, cx, 0.0, port_dia)
    ih.extrude_sketch(cd, sk_ports, cfg.TUBE_WALL + 1.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_12x_Bottom_Cup_Ports")

    ih.set_part_color(inv, doc, "Aluminum_6061_Anodized", 196, 201, 207)
    out = str(INV_OUT_DIR / "Ref_Aluminum_Square_Tube_6061.ipt")
    ih.save_and_close(doc, out)
    return out


def build_ref_suction_cup(inv) -> str:
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry
    spec = cfg.CUP_THREAD_SPECS[cfg.CUP_THREAD]

    ih.add_user_params(doc, {
        "CUP_BELLOWS_OD":   (f"{cfg.CUP_BELLOWS_OD} mm", ih.kMillimeterLengthUnits, f"McMaster {cfg.CUP_MCMASTER_PN} cup OD"),
        "CUP_TOTAL_HEIGHT": (f"{cfg.CUP_TOTAL_HEIGHT} mm", ih.kMillimeterLengthUnits, "Height below aluminum tube"),
    })

    sk_hex = cd.Sketches.Add(cd.WorkPlanes.Item(3))
    sk_hex.Name = "Sketch_Fitting_Hex"
    ih.sketch_hex_xy(sk_hex, tg, 0.0, 0.0, spec["hex_af"])
    ih.extrude_sketch(cd, sk_hex, 4.0, ih.kNegativeExtentDirection, ih.kJoinOperation, "Extrude_Fitting_Hex")

    wp_stem = ih.get_offset_plane(cd, 3, -4.0)
    sk_stem = cd.Sketches.Add(wp_stem)
    sk_stem.Name = "Sketch_Fitting_Stem"
    ih.sketch_circle_xy(sk_stem, tg, 0.0, 0.0, spec["stem_od"] * 0.85)
    ih.extrude_sketch(cd, sk_stem, 3.5, ih.kNegativeExtentDirection, ih.kJoinOperation, "Extrude_Fitting_Stem")

    sk_rev = cd.Sketches.Add(cd.WorkPlanes.Item(2))
    sk_rev.Name = "Sketch_Bellows_Profile"
    r_in = 3.2
    r_lip = cfg.CUP_BELLOWS_OD / 2.0
    h_tot = cfg.CUP_TOTAL_HEIGHT
    bellows_pts = [
        (r_in, -7.5), (5.0, -7.5), (8.5, -11.0), (6.2, -14.5), (9.3, -18.0),
        (r_lip, -h_tot), (r_lip - 1.6, -h_tot), (5.0, -17.5), (r_in, -11.0),
    ]
    ih.sketch_closed_poly_xz(sk_rev, tg, bellows_pts)
    ih.revolve_sketch_z(cd, sk_rev, tg, ih.kJoinOperation, "Revolve_Bellows_Cup")

    ih.set_part_color(inv, doc, "Silicone_DarkGray", 62, 64, 72)
    out = str(INV_OUT_DIR / f"Ref_Suction_Cup_{cfg.CUP_MCMASTER_PN}.ipt")
    ih.save_and_close(doc, out)
    return out


def build_ref_pump(inv) -> str:
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry
    bx, by, bz = cfg.PUMP_BODY

    ih.add_user_params(doc, {
        "PUMP_NOZZLE_OD":  (f"{cfg.PUMP_NOZZLE_OD} mm", ih.kMillimeterLengthUnits, "Update after caliper check"),
        "PUMP_NOZZLE_LEN": (f"{cfg.PUMP_NOZZLE_LEN} mm", ih.kMillimeterLengthUnits, "Deflation port depth"),
    })

    sk_body = cd.Sketches.Add(cd.WorkPlanes.Item(3))
    sk_body.Name = "Sketch_Pump_Envelope"
    ih.sketch_rounded_rect_xy(sk_body, tg, 0.0, 0.0, bx, by, 4.0)
    ih.extrude_sketch(cd, sk_body, bz, ih.kPositiveExtentDirection, ih.kJoinOperation, "Extrude_Pump_Body")

    sk_bot = cd.Sketches.Add(cd.WorkPlanes.Item(3))
    sk_bot.Name = "Sketch_Deflation_Nozzle"
    ih.sketch_circle_xy(sk_bot, tg, 0.0, 0.0, cfg.PUMP_NOZZLE_OD)
    ih.extrude_sketch(cd, sk_bot, "PUMP_NOZZLE_LEN", ih.kNegativeExtentDirection, ih.kJoinOperation, "Extrude_Deflation_Nozzle")

    wp_top = ih.get_offset_plane(cd, 3, bz)
    sk_top = cd.Sketches.Add(wp_top)
    sk_top.Name = "Sketch_Inflation_Exhaust"
    ih.sketch_circle_xy(sk_top, tg, 0.0, 0.0, cfg.PUMP_NOZZLE_OD)
    ih.extrude_sketch(cd, sk_top, 10.0, ih.kPositiveExtentDirection, ih.kJoinOperation, "Extrude_Inflation_Exhaust")

    wp_nbot = ih.get_offset_plane(cd, 3, -cfg.PUMP_NOZZLE_LEN - 0.5)
    sk_ib = cd.Sketches.Add(wp_nbot)
    sk_ib.Name = "Sketch_Nozzle_Bore_Bot"
    ih.sketch_circle_xy(sk_ib, tg, 0.0, 0.0, cfg.PUMP_NOZZLE_ID)
    ih.extrude_sketch(cd, sk_ib, cfg.PUMP_NOZZLE_LEN + 2.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Deflation_Bore")

    wp_ntop = ih.get_offset_plane(cd, 3, bz + 10.5)
    sk_it = cd.Sketches.Add(wp_ntop)
    sk_it.Name = "Sketch_Nozzle_Bore_Top"
    ih.sketch_circle_xy(sk_it, tg, 0.0, 0.0, cfg.PUMP_NOZZLE_ID)
    ih.extrude_sketch(cd, sk_it, 12.0, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_Inflation_Bore")

    ih.set_part_color(inv, doc, "Pump_MatteCharcoal", 88, 92, 102)
    out = str(INV_OUT_DIR / "Ref_ETENWOLF_AIR3_Pump.ipt")
    ih.save_and_close(doc, out)
    return out


def build_01_center_manifold(inv) -> str:
    """Simplified Low-Profile Center Pump Docking Manifold (Z = -8.0..44.0 mm, L = 72 mm)."""
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "TUBE_OD":            (f"{cfg.TUBE_OD} mm", ih.kMillimeterLengthUnits, "Square tube OD"),
        "PRINT_CLEARANCE":    (f"{cfg.PRINT_CLEARANCE} mm", ih.kMillimeterLengthUnits, "PETG/ABS fit clearance"),
        "MANIFOLD_LENGTH_X":  (f"{cfg.MANIFOLD_LENGTH_X} mm", ih.kMillimeterLengthUnits, "Compact saddle length"),
        "MANIFOLD_PLENUM_ID": (f"{cfg.MANIFOLD_PLENUM_ID} mm", ih.kMillimeterLengthUnits, "Vertical plenum bore"),
        "MANIFOLD_SOCKET_ID": (f"{cfg.MANIFOLD_SOCKET_ID} mm", ih.kMillimeterLengthUnits, "TPU sleeve socket bore"),
        "MANIFOLD_BLEED_DIA": (f"{cfg.MANIFOLD_BLEED_DIA} mm", ih.kMillimeterLengthUnits, "Motor cooling bleed pinhole"),
    })

    saddle_y_total = 2.0 * cfg.SADDLE_OUTER_Y  # 34.9 mm
    saddle_top_z = 19.0
    tube_cut_top_z = cfg.TUBE_HALF + cfg.PRINT_CLEARANCE  # 12.95 mm

    # 1. Compact Saddle Base (Z = -8.0..19.0 mm)
    wp_sbot = ih.get_offset_plane(cd, 3, cfg.MANIFOLD_SADDLE_Z_BOT)
    sk_sad = cd.Sketches.Add(wp_sbot)
    sk_sad.Name = "Sketch_Pump_Saddle"
    ih.sketch_rect_xy(sk_sad, tg, 0.0, 0.0, cfg.MANIFOLD_LENGTH_X, saddle_y_total)
    ih.extrude_sketch(cd, sk_sad, saddle_top_z - cfg.MANIFOLD_SADDLE_Z_BOT, ih.kPositiveExtentDirection, ih.kJoinOperation, "Pump_Saddle_Housing")

    # 2. Low-Profile Cylindrical Docking Neck (Z = 18.0..44.0 mm) + Flat Rear Print Spine
    wp_neck = ih.get_offset_plane(cd, 3, 18.0)
    sk_neck = cd.Sketches.Add(wp_neck)
    sk_neck.Name = "Sketch_Docking_Neck"
    ih.sketch_circle_xy(sk_neck, tg, 0.0, 0.0, cfg.MANIFOLD_NECK_OD)
    ih.extrude_sketch(cd, sk_neck, cfg.MANIFOLD_TOP_Z - 18.0, ih.kPositiveExtentDirection, ih.kJoinOperation, "Pump_Docking_Neck")

    sk_spine = cd.Sketches.Add(wp_neck)
    sk_spine.Name = "Sketch_Flat_Rear_Spine"
    ih.sketch_rect_xy(sk_spine, tg, 0.0, cfg.SADDLE_OUTER_Y / 2.0, 24.0, cfg.SADDLE_OUTER_Y)
    ih.extrude_sketch(cd, sk_spine, cfg.MANIFOLD_TOP_Z - 18.0, ih.kPositiveExtentDirection, ih.kJoinOperation, "Flat_Rear_Print_Spine")

    # ---------------- SUBTRACTIVE CUTS ----------------

    wp_c1 = ih.get_offset_plane(cd, 3, cfg.MANIFOLD_SADDLE_Z_BOT - 1.0)
    sk_tc = cd.Sketches.Add(wp_c1)
    sk_tc.Name = "Sketch_Tube_Clearance_Cut"
    ih.sketch_rect_xy(sk_tc, tg, 0.0, 0.0, cfg.MANIFOLD_LENGTH_X + 4.0, cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE)
    ih.extrude_sketch(cd, sk_tc, tube_cut_top_z - (cfg.MANIFOLD_SADDLE_Z_BOT - 1.0), ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Tube_Saddle_Channel")

    wp_gask = ih.get_offset_plane(cd, 3, tube_cut_top_z - 0.5)
    sk_gask = cd.Sketches.Add(wp_gask)
    sk_gask.Name = "Sketch_EPDM_Gasket_Pocket"
    ih.sketch_rounded_rect_xy(sk_gask, tg, 0.0, 0.0, cfg.MANIFOLD_GASKET_X, cfg.MANIFOLD_GASKET_Y, 4.0)
    ih.extrude_sketch(cd, sk_gask, cfg.MANIFOLD_GASKET_POCKET_D + 0.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_EPDM_Gasket_Pocket")

    sk_tr = cd.Sketches.Add(wp_gask)
    sk_tr.Name = "Sketch_Slot_Transition"
    ih.sketch_slot_xy(sk_tr, tg, 0.0, 0.0, cfg.TOP_SLOT_LEN_X, cfg.TOP_SLOT_WID_Y)
    ih.extrude_sketch(cd, sk_tr, 8.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Plenum_Slot_Transition")

    sk_pl = cd.Sketches.Add(wp_gask)
    sk_pl.Name = "Sketch_Plenum_Bore"
    ih.sketch_circle_xy(sk_pl, tg, 0.0, 0.0, cfg.MANIFOLD_PLENUM_ID)
    ih.extrude_sketch(cd, sk_pl, cfg.MANIFOLD_TOP_Z - tube_cut_top_z + 2.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Vertical_Plenum_Bore")

    wp_top_m = ih.get_offset_plane(cd, 3, cfg.MANIFOLD_TOP_Z + 1.0)
    sk_sock = cd.Sketches.Add(wp_top_m)
    sk_sock.Name = "Sketch_TPU_Socket_Bore"
    ih.sketch_circle_xy(sk_sock, tg, 0.0, 0.0, cfg.MANIFOLD_SOCKET_ID)
    ih.extrude_sketch(cd, sk_sock, cfg.MANIFOLD_SOCKET_DEPTH + 1.0, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_TPU_Docking_Socket")

    sk_bl = cd.Sketches.Add(cd.WorkPlanes.Item(2))
    sk_bl.Name = "Sketch_Motor_Bleed_Pinhole"
    ih.sketch_circle_xz(sk_bl, tg, 0.0, cfg.MANIFOLD_BLEED_Z, cfg.MANIFOLD_BLEED_DIA)
    ih.extrude_sketch(cd, sk_bl, cfg.SADDLE_OUTER_Y + 3.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Motor_Bleed_Hole_1_8mm")

    wp_flange_top = ih.get_offset_plane(cd, 3, saddle_top_z + 1.0)
    sk_m4t = cd.Sketches.Add(wp_flange_top)
    sk_m4t.Name = "Sketch_M4_Mount_Holes"
    ih.sketch_circle_xy(sk_m4t, tg, -cfg.MANIFOLD_MOUNT_OFFSET_X, 0.0, cfg.M4_CLEAR_DIA)
    ih.sketch_circle_xy(sk_m4t, tg, +cfg.MANIFOLD_MOUNT_OFFSET_X, 0.0, cfg.M4_CLEAR_DIA)
    ih.extrude_sketch(cd, sk_m4t, 10.0, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_M4_Mount_Thru_Holes")

    sk_m4c = cd.Sketches.Add(wp_flange_top)
    sk_m4c.Name = "Sketch_M4_Counterbores"
    ih.sketch_circle_xy(sk_m4c, tg, -cfg.MANIFOLD_MOUNT_OFFSET_X, 0.0, cfg.M4_HEAD_DIA)
    ih.sketch_circle_xy(sk_m4c, tg, +cfg.MANIFOLD_MOUNT_OFFSET_X, 0.0, cfg.M4_HEAD_DIA)
    ih.extrude_sketch(cd, sk_m4c, 3.0, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_M4_Counterbores")

    ih.set_part_color(inv, doc, "PETG_IndustrialBlue", 41, 122, 214)
    out = str(INV_OUT_DIR / "01_Center_Manifold_Body.ipt")
    ih.save_and_close(doc, out)
    return out


def build_02_tpu_docking_sleeve(inv) -> str:
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "PUMP_NOZZLE_OD":          (f"{cfg.PUMP_NOZZLE_OD} mm", ih.kMillimeterLengthUnits, "Update after caliper check"),
        "PUMP_NOZZLE_LEN":         (f"{cfg.PUMP_NOZZLE_LEN} mm", ih.kMillimeterLengthUnits, "Pump nozzle insertion depth"),
        "TPU_NOZZLE_INTERFERENCE": (f"{cfg.TPU_NOZZLE_INTERFERENCE} mm", ih.kMillimeterLengthUnits, "Radial crush rib interference"),
    })

    z_bot = cfg.MANIFOLD_TOP_Z - cfg.MANIFOLD_SOCKET_DEPTH  # 28.0 mm
    h_barrel = cfg.MANIFOLD_SOCKET_DEPTH                    # 16.0 mm
    h_flange = cfg.SLEEVE_FLANGE_THK                        # 3.0 mm
    h_total = h_barrel + h_flange                           # 19.0 mm

    r_barrel = cfg.SLEEVE_BARREL_OD / 2.0
    r_flange = cfg.SLEEVE_FLANGE_OD / 2.0
    r_nozzle = cfg.PUMP_NOZZLE_OD / 2.0
    r_bore_nom = r_nozzle + 0.25
    r_rib_peak = r_nozzle - cfg.TPU_NOZZLE_INTERFERENCE
    r_flow_min = max(cfg.PUMP_NOZZLE_ID / 2.0 + 0.5, 7.25)
    z_shelf = h_total - cfg.PUMP_NOZZLE_LEN - 0.5

    rib_z_centers = [6.5, 10.5, 14.5]
    pts_rz = [
        (r_flow_min, z_bot),
        (r_barrel - 1.0, z_bot),
        (r_barrel, z_bot + 1.0),
        (r_barrel, z_bot + h_barrel),
        (r_flange, z_bot + h_barrel),
        (r_flange, z_bot + h_total - 0.8),
        (r_flange - 0.8, z_bot + h_total),
        (r_bore_nom + 1.5, z_bot + h_total),
        (r_bore_nom, z_bot + h_total - 1.8),
    ]
    for rz in reversed(rib_z_centers):
        pts_rz.extend([
            (r_bore_nom, z_bot + rz + 1.0),
            (r_rib_peak, z_bot + rz + 0.3),
            (r_rib_peak, z_bot + rz - 0.3),
            (r_bore_nom, z_bot + rz - 1.0),
        ])
    pts_rz.extend([
        (r_bore_nom, z_bot + z_shelf),
        (r_flow_min, z_bot + z_shelf - 1.0),
    ])

    sk_rev = cd.Sketches.Add(cd.WorkPlanes.Item(2))
    sk_rev.Name = "Sketch_TPU_Sleeve_Profile"
    ih.sketch_closed_poly_xz(sk_rev, tg, pts_rz)
    ih.revolve_sketch_z(cd, sk_rev, tg, ih.kJoinOperation, "Revolve_TPU_Docking_Sleeve")

    ih.set_part_color(inv, doc, "TPU95A_SafetyOrange", 242, 122, 26)
    out = str(INV_OUT_DIR / "02_TPU_Docking_Sleeve.ipt")
    ih.save_and_close(doc, out)
    return out


def build_03a_seesaw_valve_base(inv) -> str:
    """Separated Seesaw Purge Valve Base mounted at X = 702.0 mm (right next to RH Handle)."""
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "PURGE_OPENING":      (f"{cfg.PURGE_OPENING} mm", ih.kMillimeterLengthUnits, "22x22mm=484mm2 purge port"),
        "SEESAW_FULCRUM_X":   (f"{cfg.SEESAW_FULCRUM_X} mm", ih.kMillimeterLengthUnits, "M3 fulcrum pivot X"),
        "SEESAW_SPRING_DIA":  (f"{cfg.SEESAW_SPRING_DIA} mm", ih.kMillimeterLengthUnits, "Compression spring pocket"),
        "PRINT_CLEARANCE":    (f"{cfg.PRINT_CLEARANCE} mm", ih.kMillimeterLengthUnits, "PETG/ABS fit clearance"),
    })

    saddle_y_total = 2.0 * cfg.SADDLE_OUTER_Y  # 34.9 mm
    x_min = cfg.PURGE_BASE_X_MIN               # -24.0 mm
    x_max = cfg.PURGE_BASE_X_MAX               # +34.0 mm
    x_step = 24.0
    tube_cut_top_z = cfg.TUBE_HALF + cfg.PRINT_CLEARANCE  # 12.95 mm

    # 1. Main Left/Center Saddle Block (X = -24..+22 mm, Z = -8.0..19.5 mm)
    wp_sbot = ih.get_offset_plane(cd, 3, cfg.MANIFOLD_SADDLE_Z_BOT)
    sk_l = cd.Sketches.Add(wp_sbot)
    sk_l.Name = "Sketch_Valve_Base_Main"
    left_len = x_step - x_min
    ih.sketch_rect_xy(sk_l, tg, x_min + left_len / 2.0, 0.0, left_len, saddle_y_total)
    ih.extrude_sketch(cd, sk_l, cfg.PURGE_BASE_TOP_Z - cfg.MANIFOLD_SADDLE_Z_BOT, ih.kPositiveExtentDirection, ih.kJoinOperation, "Seesaw_Base_Main_Block")

    # 2. Stepped Right Spring Deck (X = +22..+33 mm, Z = -8.0..16.5 mm -> 8.5 mm thumb stroke!)
    sk_r = cd.Sketches.Add(wp_sbot)
    sk_r.Name = "Sketch_Spring_Deck_Step"
    right_len = x_max - x_step
    ih.sketch_rect_xy(sk_r, tg, x_step + right_len / 2.0, 0.0, right_len, saddle_y_total)
    ih.extrude_sketch(cd, sk_r, cfg.PURGE_SPRING_DECK_Z - cfg.MANIFOLD_SADDLE_Z_BOT, ih.kPositiveExtentDirection, ih.kJoinOperation, "Seesaw_Stepped_Spring_Deck")

    # 3. Raised 1.5 mm Top Sealing Lip around 22 x 22 mm Purge Window (Z = 19.5..21.0 mm)
    wp_deck = ih.get_offset_plane(cd, 3, cfg.PURGE_BASE_TOP_Z)
    sk_lip = cd.Sketches.Add(wp_deck)
    sk_lip.Name = "Sketch_Top_Sealing_Lip"
    lip_outer = cfg.PURGE_OPENING + 2.0 * cfg.PURGE_LIP_WALL
    ih.sketch_rect_xy(sk_lip, tg, 0.0, 0.0, lip_outer, lip_outer)
    ih.extrude_sketch(cd, sk_lip, cfg.PURGE_LIP_HEIGHT, ih.kPositiveExtentDirection, ih.kJoinOperation, "Raised_Top_Sealing_Lip")

    # 4. Twin M3 Fulcrum Clevis Ears (Y = -11.5..-7.5 and +7.5..+11.5, pivot at X=+18, Z=27.5)
    ear_r = 4.0
    for lbl, ys in [("Front", -(cfg.SEESAW_CLEVIS_GAP_Y / 2.0 + cfg.SEESAW_CLEVIS_EAR_Y)),
                    ("Rear",  +(cfg.SEESAW_CLEVIS_GAP_Y / 2.0))]:
        wp_ear = ih.get_offset_plane(cd, 2, ys)
        sk_ec = cd.Sketches.Add(wp_ear)
        sk_ec.Name = f"Sketch_Fulcrum_Boss_{lbl}"
        ih.sketch_circle_xz(sk_ec, tg, cfg.SEESAW_FULCRUM_X, cfg.SEESAW_FULCRUM_Z, 2.0 * ear_r)
        ih.extrude_sketch(cd, sk_ec, cfg.SEESAW_CLEVIS_EAR_Y, ih.kPositiveExtentDirection, ih.kJoinOperation, f"Fulcrum_Boss_{lbl}")

        sk_ep = cd.Sketches.Add(wp_ear)
        sk_ep.Name = f"Sketch_Fulcrum_Post_{lbl}"
        post_h = cfg.SEESAW_FULCRUM_Z - (cfg.PURGE_BASE_TOP_Z - 1.0)
        ih.sketch_rect_xz(sk_ep, tg, cfg.SEESAW_FULCRUM_X, cfg.PURGE_BASE_TOP_Z - 1.0 + post_h / 2.0, 2.0 * ear_r, post_h)
        ih.extrude_sketch(cd, sk_ep, cfg.SEESAW_CLEVIS_EAR_Y, ih.kPositiveExtentDirection, ih.kJoinOperation, f"Fulcrum_Post_{lbl}")

    # ---------------- SUBTRACTIVE CUTS ----------------

    # A. Tube Saddle Clearance Channel
    wp_c1 = ih.get_offset_plane(cd, 3, cfg.MANIFOLD_SADDLE_Z_BOT - 1.0)
    sk_tc = cd.Sketches.Add(wp_c1)
    sk_tc.Name = "Sketch_Tube_Clearance_Cut"
    total_len = x_max - x_min
    ih.sketch_rect_xy(sk_tc, tg, x_min + total_len / 2.0, 0.0, total_len + 4.0, cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE)
    ih.extrude_sketch(cd, sk_tc, tube_cut_top_z - (cfg.MANIFOLD_SADDLE_Z_BOT - 1.0), ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Tube_Saddle_Channel")

    # B. Bottom 2.0 mm EPDM Sealing Gasket Pocket (28 x 23 mm rounded)
    wp_gask = ih.get_offset_plane(cd, 3, tube_cut_top_z - 0.5)
    sk_gask = cd.Sketches.Add(wp_gask)
    sk_gask.Name = "Sketch_EPDM_Gasket_Pocket"
    ih.sketch_rounded_rect_xy(sk_gask, tg, 0.0, 0.0, 28.0, cfg.MANIFOLD_GASKET_Y, 4.0)
    ih.extrude_sketch(cd, sk_gask, cfg.MANIFOLD_GASKET_POCKET_D + 0.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_EPDM_Gasket_Pocket")

    # C. Top 22 x 22 mm (484 mm²) Purge Window Opening
    sk_pw = cd.Sketches.Add(wp_gask)
    sk_pw.Name = "Sketch_Purge_Window_22x22"
    ih.sketch_rect_xy(sk_pw, tg, 0.0, 0.0, cfg.PURGE_OPENING, cfg.PURGE_OPENING)
    ih.extrude_sketch(cd, sk_pw, cfg.PURGE_BASE_TOP_Z + cfg.PURGE_LIP_HEIGHT - tube_cut_top_z + 2.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Purge_Window_22x22")

    # D. Two M4 Mounting Holes & Counterbores (X_local = -18.5 & +18.0 mm)
    wp_mtop = ih.get_offset_plane(cd, 3, cfg.PURGE_BASE_TOP_Z + 1.0)
    sk_m4t = cd.Sketches.Add(wp_mtop)
    sk_m4t.Name = "Sketch_M4_Mount_Holes"
    ih.sketch_circle_xy(sk_m4t, tg, cfg.PURGE_MOUNT_X_LOCAL, 0.0, cfg.M4_CLEAR_DIA)
    ih.sketch_circle_xy(sk_m4t, tg, cfg.PURGE_MOUNT_X_RIGHT, 0.0, cfg.M4_CLEAR_DIA)
    ih.extrude_sketch(cd, sk_m4t, 10.0, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_M4_Mount_Holes")

    sk_m4c = cd.Sketches.Add(wp_mtop)
    sk_m4c.Name = "Sketch_M4_Counterbores"
    ih.sketch_circle_xy(sk_m4c, tg, cfg.PURGE_MOUNT_X_LOCAL, 0.0, cfg.M4_HEAD_DIA)
    ih.sketch_circle_xy(sk_m4c, tg, cfg.PURGE_MOUNT_X_RIGHT, 0.0, cfg.M4_HEAD_DIA)
    ih.extrude_sketch(cd, sk_m4c, 3.0, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_M4_Counterbores")

    # E. Compression Spring Pocket (Ø8.5 mm x 2.5 mm deep) on Stepped Right Deck at X = +27.5 mm
    wp_sd = ih.get_offset_plane(cd, 3, cfg.PURGE_SPRING_DECK_Z + 1.0)
    sk_sp = cd.Sketches.Add(wp_sd)
    sk_sp.Name = "Sketch_Compression_Spring_Pocket"
    ih.sketch_circle_xy(sk_sp, tg, cfg.SEESAW_SPRING_X, 0.0, cfg.SEESAW_SPRING_DIA)
    ih.extrude_sketch(cd, sk_sp, 3.5, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_Compression_Spring_Pocket")

    # F. M3 Fulcrum Pin Holes through Front & Rear Clevis Ears (along Y)
    wp_py = ih.get_offset_plane(cd, 2, -16.0)
    sk_pin = cd.Sketches.Add(wp_py)
    sk_pin.Name = "Sketch_M3_Fulcrum_Holes"
    ih.sketch_circle_xz(sk_pin, tg, cfg.SEESAW_FULCRUM_X, cfg.SEESAW_FULCRUM_Z, cfg.M3_PIN_CLEAR_DIA)
    ih.extrude_sketch(cd, sk_pin, 32.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_M3_Fulcrum_Pin_Holes")

    ih.set_part_color(inv, doc, "PETG_TealCyan", 26, 184, 209)
    out = str(INV_OUT_DIR / "03A_Seesaw_Valve_Base.ipt")
    ih.save_and_close(doc, out)
    return out


def build_03b_seesaw_purge_lever(inv) -> str:
    """Ergonomic Push-Down Seesaw Thumb Rocker (Flat top Z = 30.5 mm for bed-flat printing!)."""
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "FLAPPER_RECESS_W":   (f"{cfg.FLAPPER_RECESS_W} mm", ih.kMillimeterLengthUnits, "Foam pad recess width"),
        "FLAPPER_RECESS_D":   (f"{cfg.FLAPPER_RECESS_D} mm", ih.kMillimeterLengthUnits, "Foam pad recess depth"),
        "SEESAW_FULCRUM_X":   (f"{cfg.SEESAW_FULCRUM_X} mm", ih.kMillimeterLengthUnits, "M3 fulcrum X"),
        "SEESAW_THUMB_X_MAX": (f"{cfg.SEESAW_THUMB_X_MAX} mm", ih.kMillimeterLengthUnits, "Right thumb paddle edge"),
    })

    z_top = cfg.SEESAW_PAD_TOP_Z     # 30.5 mm
    z_pad_bot = cfg.SEESAW_PAD_BOT_Z  # 22.0 mm
    z_arm_bot = cfg.SEESAW_ARM_BOT_Z  # 25.0 mm
    hub_w_y = cfg.SEESAW_CLEVIS_GAP_Y - 0.6  # 14.4 mm

    # 1. Left Sealing Head (30 x 30 mm, Z = 22.0..30.5 mm)
    wp_pbot = ih.get_offset_plane(cd, 3, z_pad_bot)
    sk_head = cd.Sketches.Add(wp_pbot)
    sk_head.Name = "Sketch_Sealing_Head"
    ih.sketch_rounded_rect_xy(sk_head, tg, 0.0, 0.0, 30.0, 30.0, 2.5)
    ih.extrude_sketch(cd, sk_head, z_top - z_pad_bot, ih.kPositiveExtentDirection, ih.kJoinOperation, "Seesaw_Sealing_Head")

    # 2. Central Rocker Spine through Clevis Gap (X = 12..28 mm, Y = -7.2..+7.2 mm, Z = 25.0..30.5 mm)
    wp_abot = ih.get_offset_plane(cd, 3, z_arm_bot)
    sk_sp = cd.Sketches.Add(wp_abot)
    sk_sp.Name = "Sketch_Rocker_Spine"
    ih.sketch_rect_xy(sk_sp, tg, 20.0, 0.0, 16.0, hub_w_y)
    ih.extrude_sketch(cd, sk_sp, z_top - z_arm_bot, ih.kPositiveExtentDirection, ih.kJoinOperation, "Seesaw_Rocker_Spine")

    # 3. Fulcrum Hub Cylinder around M3 Pivot Pin + Flat Top Trim
    wp_hub = ih.get_offset_plane(cd, 2, -hub_w_y / 2.0)
    sk_hub = cd.Sketches.Add(wp_hub)
    sk_hub.Name = "Sketch_Fulcrum_Hub"
    ih.sketch_circle_xz(sk_hub, tg, cfg.SEESAW_FULCRUM_X, cfg.SEESAW_FULCRUM_Z, 2.0 * 3.8)
    ih.extrude_sketch(cd, sk_hub, hub_w_y, ih.kPositiveExtentDirection, ih.kJoinOperation, "Seesaw_Fulcrum_Hub")

    # 4. Wide Ergonomic Thumb Press Paddle (X = +24.5..+41.5 mm, Y = -11..+11 mm, Z = 25.0..30.5 mm)
    sk_pad = cd.Sketches.Add(wp_abot)
    sk_pad.Name = "Sketch_Thumb_Press_Paddle"
    pad_x0 = 24.5
    pad_len = cfg.SEESAW_THUMB_X_MAX - pad_x0
    ih.sketch_rounded_rect_xy(sk_pad, tg, pad_x0 + pad_len / 2.0, 0.0, pad_len, 22.0, 4.0)
    ih.extrude_sketch(cd, sk_pad, z_top - z_arm_bot, ih.kPositiveExtentDirection, ih.kJoinOperation, "Thumb_Press_Paddle")

    # 5. Downward Compression-Spring Locator Boss under Thumb Paddle
    sk_sb = cd.Sketches.Add(wp_abot)
    sk_sb.Name = "Sketch_Spring_Locator_Boss"
    ih.sketch_circle_xy(sk_sb, tg, cfg.SEESAW_SPRING_X, 0.0, 5.5)
    ih.extrude_sketch(cd, sk_sb, 2.5, ih.kNegativeExtentDirection, ih.kJoinOperation, "Spring_Locator_Boss")

    # ---------------- SUBTRACTIVE CUTS ----------------

    # Trim top of fulcrum hub flush with Z = 30.5 mm (100% flat top for bed-flat inverted printing!)
    wp_top = ih.get_offset_plane(cd, 3, z_top)
    sk_trim = cd.Sketches.Add(wp_top)
    sk_trim.Name = "Sketch_Flat_Top_Trim"
    ih.sketch_rect_xy(sk_trim, tg, cfg.SEESAW_FULCRUM_X, 0.0, 20.0, 20.0)
    ih.extrude_sketch(cd, sk_trim, 5.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Trim_Fulcrum_Top_Flush")

    # Bottom 25 x 25 x 2.0 mm Foam Pad Recess
    wp_rec = ih.get_offset_plane(cd, 3, z_pad_bot - 0.5)
    sk_rec = cd.Sketches.Add(wp_rec)
    sk_rec.Name = "Sketch_Foam_Pad_Recess_25x25"
    ih.sketch_rect_xy(sk_rec, tg, 0.0, 0.0, cfg.FLAPPER_RECESS_W, cfg.FLAPPER_RECESS_W)
    ih.extrude_sketch(cd, sk_rec, cfg.FLAPPER_RECESS_D + 0.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Foam_Pad_Recess")

    # M3 Free-Pivot Hole through Fulcrum Hub (Ø3.35 mm along Y)
    wp_pc = ih.get_offset_plane(cd, 2, -(hub_w_y / 2.0 + 2.0))
    sk_ph = cd.Sketches.Add(wp_pc)
    sk_ph.Name = "Sketch_M3_Pivot_Hole"
    ih.sketch_circle_xz(sk_ph, tg, cfg.SEESAW_FULCRUM_X, cfg.SEESAW_FULCRUM_Z, cfg.M3_HINGE_FREE_DIA)
    ih.extrude_sketch(cd, sk_ph, hub_w_y + 4.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_M3_Fulcrum_Pivot_Hole")

    ih.set_part_color(inv, doc, "PETG_SignalRed", 228, 50, 50)
    out = str(INV_OUT_DIR / "03B_Seesaw_Purge_Lever.ipt")
    ih.save_and_close(doc, out)
    return out


def build_04_handle(inv, side: str) -> str:
    """Sleek, lightweight Ergonomic Operator Handle (LH or RH, Rev 2.0)."""
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry
    out_sign = -1.0 if side == "LH" else +1.0

    ih.add_user_params(doc, {
        "TUBE_OD":            (f"{cfg.TUBE_OD} mm", ih.kMillimeterLengthUnits, "Square tube OD"),
        "PRINT_CLEARANCE":    (f"{cfg.PRINT_CLEARANCE} mm", ih.kMillimeterLengthUnits, "PETG/ABS fit clearance"),
        "HANDLE_GRIP_DIA":    (f"{cfg.HANDLE_GRIP_DIA} mm", ih.kMillimeterLengthUnits, "Nominal ergonomic grip OD"),
        "HANDLE_GRIP_HEIGHT": (f"{cfg.HANDLE_GRIP_HEIGHT} mm", ih.kMillimeterLengthUnits, "Vertical grip height"),
    })

    saddle_w_y = 2.0 * cfg.SADDLE_OUTER_Y
    saddle_len_x = cfg.HANDLE_CLAMP_LEN_X
    saddle_top_z = cfg.HANDLE_SADDLE_TOP_Z
    tube_bot_z = -cfg.TUBE_HALF
    pinch_bot_z = -24.5

    wp_tb = ih.get_offset_plane(cd, 3, tube_bot_z)
    sk_sad = cd.Sketches.Add(wp_tb)
    sk_sad.Name = "Sketch_Saddle_Clamp"
    ih.sketch_rect_xy(sk_sad, tg, 0.0, 0.0, saddle_len_x, saddle_w_y)
    ih.extrude_sketch(cd, sk_sad, saddle_top_z - tube_bot_z, ih.kPositiveExtentDirection, ih.kJoinOperation, "Saddle_Clamp_Body")

    jaw_len_x = 18.5
    jaw_cx = out_sign * (saddle_len_x / 2.0 - jaw_len_x / 2.0)
    wp_pb = ih.get_offset_plane(cd, 3, pinch_bot_z)
    sk_jaw = cd.Sketches.Add(wp_pb)
    sk_jaw.Name = "Sketch_Lower_Pinch_Jaw"
    ih.sketch_rect_xy(sk_jaw, tg, jaw_cx, 0.0, jaw_len_x, saddle_w_y)
    ih.extrude_sketch(cd, sk_jaw, tube_bot_z - pinch_bot_z + 1.0, ih.kPositiveExtentDirection, ih.kJoinOperation, "Lower_Split_Pinch_Jaw")

    sk_grip = cd.Sketches.Add(cd.WorkPlanes.Item(2))
    sk_grip.Name = "Sketch_Ergonomic_Grip_Contour"
    grip_pts = [
        (0.0,   saddle_top_z - 1.0),
        (12.75, saddle_top_z - 1.0),
        (12.75, 18.0),
        (13.8,  34.0),
        (14.6,  56.0),
        (cfg.HANDLE_GRIP_DIA / 2.0, 75.0),
        (13.25, 100.0),
        (15.5,  118.0),
        (14.5,  128.0),
        (0.0,   128.0),
    ]
    ih.sketch_closed_poly_xz(sk_grip, tg, grip_pts)
    ih.revolve_sketch_z(cd, sk_grip, tg, ih.kJoinOperation, "Revolve_Ergonomic_Vertical_Grip")

    # Subtractive Cuts
    wp_bx = ih.get_offset_plane(cd, 1, -(saddle_len_x / 2.0 + 2.0))
    sk_bore = cd.Sketches.Add(wp_bx)
    sk_bore.Name = "Sketch_Tube_Clearance_Bore"
    bore_w = cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE
    ih.sketch_rect_yz(sk_bore, tg, 0.0, 0.0, bore_w, bore_w)
    ih.extrude_sketch(cd, sk_bore, saddle_len_x + 4.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Tube_Clearance_Bore")

    wp_sp = ih.get_offset_plane(cd, 3, pinch_bot_z - 1.0)
    sk_sp = cd.Sketches.Add(wp_sp)
    sk_sp.Name = "Sketch_Split_Clamp_Slot"
    ih.sketch_rect_xy(sk_sp, tg, jaw_cx, 0.0, jaw_len_x + 4.0, 2.0)
    ih.extrude_sketch(cd, sk_sp, tube_bot_z - pinch_bot_z + 2.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Split_Clamp_Slot")

    bolt_z = -19.0
    bx_list = [out_sign * 6.0, out_sign * 15.2]
    wp_front = ih.get_offset_plane(cd, 2, -(cfg.SADDLE_OUTER_Y + 1.0))
    sk_m4t = cd.Sketches.Add(wp_front)
    sk_m4t.Name = "Sketch_M4_Clamp_Bolts"
    for bx in bx_list:
        ih.sketch_circle_xz(sk_m4t, tg, bx, bolt_z, cfg.M4_CLEAR_DIA)
    ih.extrude_sketch(cd, sk_m4t, saddle_w_y + 2.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_M4_Clamp_Thru_Holes")

    sk_m4c = cd.Sketches.Add(wp_front)
    sk_m4c.Name = "Sketch_M4_Head_Counterbores"
    for bx in bx_list:
        ih.sketch_circle_xz(sk_m4c, tg, bx, bolt_z, cfg.M4_HEAD_DIA)
    ih.extrude_sketch(cd, sk_m4c, 5.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_M4_Head_Counterbores")

    wp_rear = ih.get_offset_plane(cd, 2, cfg.SADDLE_OUTER_Y + 1.0)
    sk_nut = cd.Sketches.Add(wp_rear)
    sk_nut.Name = "Sketch_M4_Hex_Nut_Traps"
    for bx in bx_list:
        ih.sketch_hex_xz(sk_nut, tg, bx, bolt_z, cfg.M4_NUT_AF)
    ih.extrude_sketch(cd, sk_nut, cfg.M4_NUT_THK + 1.0, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_M4_Captive_Hex_Nut_Traps")

    ih.set_part_color(inv, doc, "PETG_ForestGreen", 46, 166, 97)
    out = str(INV_OUT_DIR / f"04_Operator_Handle_{side}.ipt")
    ih.save_and_close(doc, out)
    return out


def build_05_tube_end_cap(inv) -> str:
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "TUBE_OD":            (f"{cfg.TUBE_OD} mm", ih.kMillimeterLengthUnits, "Outer flange size"),
        "TUBE_INNER_BORE":    (f"{cfg.TUBE_INNER_BORE} mm", ih.kMillimeterLengthUnits, "19.05 mm bore"),
        "END_CAP_FLANGE_THK": (f"{cfg.END_CAP_FLANGE_THK} mm", ih.kMillimeterLengthUnits, "Outer cap thickness"),
        "END_CAP_PLUG_LEN":   (f"{cfg.END_CAP_PLUG_LEN} mm", ih.kMillimeterLengthUnits, "Plug insertion depth"),
        "END_CAP_RIB_HEIGHT": (f"{cfg.END_CAP_RIB_HEIGHT} mm", ih.kMillimeterLengthUnits, "0.4 mm sealing rib height"),
    })

    flange_h = cfg.END_CAP_FLANGE_THK
    plug_len = cfg.END_CAP_PLUG_LEN
    z_top = flange_h + plug_len
    rib_peak_w = cfg.TUBE_INNER_BORE + 2.0 * cfg.END_CAP_RIB_INTERFERENCE
    core_w = rib_peak_w - 2.0 * cfg.END_CAP_RIB_HEIGHT
    tip_w = core_w - 2.0 * cfg.END_CAP_CHAMFER

    sk_fl = cd.Sketches.Add(cd.WorkPlanes.Item(3))
    sk_fl.Name = "Sketch_Outer_Flange"
    ih.sketch_rounded_rect_xy(sk_fl, tg, 0.0, 0.0, cfg.TUBE_OD, cfg.TUBE_OD, cfg.TUBE_OUTER_RADIUS)
    ih.extrude_sketch(cd, sk_fl, "END_CAP_FLANGE_THK", ih.kPositiveExtentDirection, ih.kJoinOperation, "Outer_Flange_Cap")

    wp_p0 = ih.get_offset_plane(cd, 3, flange_h)
    sk_p0 = cd.Sketches.Add(wp_p0)
    sk_p0.Name = "Sketch_Plug_Core"
    ih.sketch_rounded_rect_xy(sk_p0, tg, 0.0, 0.0, core_w, core_w, 2.0)
    ih.extrude_sketch(cd, sk_p0, plug_len - cfg.END_CAP_CHAMFER, ih.kPositiveExtentDirection, ih.kJoinOperation, "Plug_Core_Stem")

    wp_ch0 = ih.get_offset_plane(cd, 3, z_top - cfg.END_CAP_CHAMFER)
    sk_ch0 = cd.Sketches.Add(wp_ch0)
    sk_ch0.Name = "Sketch_Tip_Chamfer_Base"
    ih.sketch_rounded_rect_xy(sk_ch0, tg, 0.0, 0.0, core_w, core_w, 2.0)

    wp_ch1 = ih.get_offset_plane(cd, 3, z_top)
    sk_ch1 = cd.Sketches.Add(wp_ch1)
    sk_ch1.Name = "Sketch_Tip_Chamfer_Top"
    ih.sketch_rounded_rect_xy(sk_ch1, tg, 0.0, 0.0, tip_w, tip_w, 1.5)

    oc = inv.TransientObjects.CreateObjectCollection()
    oc.Add(sk_ch0.Profiles.AddForSolid())
    oc.Add(sk_ch1.Profiles.AddForSolid())
    ldef = cd.Features.LoftFeatures.CreateLoftDefinition(oc, ih.kJoinOperation)
    cd.Features.LoftFeatures.Add(ldef).Name = "Loft_Tip_LeadIn_Chamfer"

    for rib_idx, z_start in enumerate([7.5, 13.5], start=1):
        rib_sec = [
            (z_start,       core_w,     2.0),
            (z_start + 0.8, rib_peak_w, 2.4),
            (z_start + 1.6, rib_peak_w, 2.4),
            (z_start + 2.4, core_w,     2.0),
        ]
        rib_sketches = []
        for s_i, (zs, ws, rs) in enumerate(rib_sec):
            wp_r = ih.get_offset_plane(cd, 3, zs)
            sk_r = cd.Sketches.Add(wp_r)
            sk_r.Name = f"Sketch_Rib{rib_idx}_Sec{s_i}"
            ih.sketch_rounded_rect_xy(sk_r, tg, 0.0, 0.0, ws, ws, rs)
            rib_sketches.append(sk_r)

        for seg_i in range(3):
            seg_oc = inv.TransientObjects.CreateObjectCollection()
            seg_oc.Add(rib_sketches[seg_i].Profiles.AddForSolid())
            seg_oc.Add(rib_sketches[seg_i + 1].Profiles.AddForSolid())
            rdef = cd.Features.LoftFeatures.CreateLoftDefinition(seg_oc, ih.kJoinOperation)
            cd.Features.LoftFeatures.Add(rdef).Name = f"Sealing_Rib_{rib_idx}_Seg{seg_i + 1}"

    wp_ptop = ih.get_offset_plane(cd, 3, z_top + 0.5)
    sk_pk = cd.Sketches.Add(wp_ptop)
    sk_pk.Name = "Sketch_TPU_Flex_Pocket"
    ih.sketch_rounded_rect_xy(sk_pk, tg, 0.0, 0.0, 11.0, 11.0, 2.0)
    ih.extrude_sketch(cd, sk_pk, z_top - 8.0 + 0.5, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_TPU_Flex_Pocket")

    ih.set_part_color(inv, doc, "TPU95A_SafetyOrange", 242, 122, 26)
    out = str(INV_OUT_DIR / "05_Tube_End_Cap.ipt")
    ih.save_and_close(doc, out)
    return out


def build_06a_pump_gasket(inv) -> str:
    """06A_TPU_Pump_Manifold_Gasket (TPU 85A/95A, Prusa XL printable — replaces cut EPDM!)."""
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "GASKET_THK": (f"2.20 mm", ih.kMillimeterLengthUnits, "Compresses ~0.25 mm on tighten"),
    })

    z_bot = cfg.TUBE_HALF + 0.025
    wp_g = ih.get_offset_plane(cd, 3, z_bot)
    sk = cd.Sketches.Add(wp_g)
    sk.Name = "Sketch_Pump_Manifold_Gasket"
    ih.sketch_rounded_rect_xy(sk, tg, 0.0, 0.0, cfg.MANIFOLD_GASKET_X - 0.5, cfg.MANIFOLD_GASKET_Y - 0.5, 3.8)
    ih.sketch_slot_xy(sk, tg, 0.0, 0.0, cfg.TOP_SLOT_LEN_X + 0.2, cfg.TOP_SLOT_WID_Y + 0.2)
    ih.extrude_sketch(cd, sk, "GASKET_THK", ih.kPositiveExtentDirection, ih.kJoinOperation, "Extrude_Pump_Gasket")

    ih.set_part_color(inv, doc, "TPU85A_SoftYellow", 242, 204, 36)
    out = str(INV_OUT_DIR / "06A_TPU_Pump_Manifold_Gasket.ipt")
    ih.save_and_close(doc, out)
    return out


def build_06b_seesaw_gasket(inv) -> str:
    """06B_TPU_Seesaw_Base_Gasket (TPU 85A/95A, Prusa XL printable — replaces cut EPDM!)."""
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "GASKET_THK": (f"2.20 mm", ih.kMillimeterLengthUnits, "Compresses ~0.25 mm on tighten"),
    })

    z_bot = cfg.TUBE_HALF + 0.025
    wp_g = ih.get_offset_plane(cd, 3, z_bot)
    sk = cd.Sketches.Add(wp_g)
    sk.Name = "Sketch_Seesaw_Base_Gasket"
    ih.sketch_rounded_rect_xy(sk, tg, 0.0, 0.0, 27.5, cfg.MANIFOLD_GASKET_Y - 0.5, 3.8)
    ih.sketch_rounded_rect_xy(sk, tg, 0.0, 0.0, cfg.PURGE_TUBE_PORT_X + 0.2, cfg.PURGE_TUBE_PORT_Y + 0.2, 4.0)
    ih.extrude_sketch(cd, sk, "GASKET_THK", ih.kPositiveExtentDirection, ih.kJoinOperation, "Extrude_Seesaw_Gasket")

    ih.set_part_color(inv, doc, "TPU85A_SoftYellow", 242, 204, 36)
    out = str(INV_OUT_DIR / "06B_TPU_Seesaw_Base_Gasket.ipt")
    ih.save_and_close(doc, out)
    return out


def build_06c_seesaw_seal_pad(inv) -> str:
    """06C_TPU_Seesaw_Seal_Pad (Soft TPU 85A/95A cushion inside 03B Seesaw Lever recess)."""
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "SEAL_PAD_W":   (f"{cfg.FLAPPER_RECESS_W - 0.4} mm", ih.kMillimeterLengthUnits, "Fits inside 25x25 recess"),
        "SEAL_PAD_THK": ("2.95 mm", ih.kMillimeterLengthUnits, "Protrudes ~1.0 mm for lip seal"),
    })

    z_bot = cfg.PURGE_BASE_TOP_Z + cfg.PURGE_LIP_HEIGHT + 0.025  # 21.025 mm
    wp_b = ih.get_offset_plane(cd, 3, z_bot)
    sk_p = cd.Sketches.Add(wp_b)
    sk_p.Name = "Sketch_Seal_Pad_Body"
    ih.sketch_rounded_rect_xy(sk_p, tg, 0.0, 0.0, cfg.FLAPPER_RECESS_W - 0.4, cfg.FLAPPER_RECESS_W - 0.4, 1.0)
    ih.extrude_sketch(cd, sk_p, "SEAL_PAD_THK", ih.kPositiveExtentDirection, ih.kJoinOperation, "Extrude_Seal_Pad")

    # Shallow center compliance relief on bottom face (16 x 16 x 0.8 mm)
    wp_r = ih.get_offset_plane(cd, 3, z_bot - 0.2)
    sk_r = cd.Sketches.Add(wp_r)
    sk_r.Name = "Sketch_Compliance_Relief"
    ih.sketch_rounded_rect_xy(sk_r, tg, 0.0, 0.0, 16.0, 16.0, 2.0)
    ih.extrude_sketch(cd, sk_r, 1.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Center_Compliance_Relief")

    ih.set_part_color(inv, doc, "TPU85A_SoftYellow", 242, 204, 36)
    out = str(INV_OUT_DIR / "06C_TPU_Seesaw_Seal_Pad.ipt")
    ih.save_and_close(doc, out)
    return out


def build_07_return_bellows_spring(inv) -> str:
    """07_TPU_Return_Bellows_Spring (TPU 95A 2-convolution compliant return spring — replaces metal coil!)."""
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "SPRING_BASE_OD": ("8.2 mm", ih.kMillimeterLengthUnits, "Fits inside Ø8.5 mm base pocket"),
        "SPRING_ID":      ("6.0 mm", ih.kMillimeterLengthUnits, "Clears Ø5.5 mm upper locator boss"),
    })

    z0 = cfg.PURGE_SPRING_DECK_Z - 2.5 + 0.05  # 14.05 mm
    z_top = cfg.SEESAW_ARM_BOT_Z - 0.05        # 24.95 mm
    w = 0.85

    pts = [
        (3.0,  z0),
        (4.1,  z0),
        (4.1,  16.6),
        (4.7,  17.9),
        (3.85, 19.5),
        (4.7,  21.1),
        (4.1,  22.4),
        (4.1,  z_top),
        (3.0,  z_top),
        (3.0,  22.4),
        (4.7 - w, 21.1),
        (3.85 - w, 19.5),
        (4.7 - w, 17.9),
        (3.0,  16.6),
    ]
    sk_rev = cd.Sketches.Add(cd.WorkPlanes.Item(2))  # XZ Plane (centered at local X=0; placed at X=731.0 in asm!)
    sk_rev.Name = "Sketch_Bellows_Spring_Profile"
    ih.sketch_closed_poly_xz(sk_rev, tg, pts)
    ih.revolve_sketch_z(cd, sk_rev, tg, ih.kJoinOperation, "Revolve_TPU_Bellows_Spring")

    ih.set_part_color(inv, doc, "TPU95A_SpringPurple", 209, 92, 230)
    out = str(INV_OUT_DIR / "07_TPU_Return_Bellows_Spring.ipt")
    ih.save_and_close(doc, out)
    return out


def build_all_ipts(inv) -> dict:
    os.makedirs(INV_OUT_DIR, exist_ok=True)
    old_ipt = INV_OUT_DIR / "03_Purge_Flapper_Door.ipt"
    if old_ipt.exists():
        old_ipt.unlink()

    builders = [
        ("tube",    build_ref_aluminum_tube),
        ("cup",     build_ref_suction_cup),
        ("pump",    build_ref_pump),
        ("p01",     build_01_center_manifold),
        ("p02",     build_02_tpu_docking_sleeve),
        ("p03a",    build_03a_seesaw_valve_base),
        ("p03b",    build_03b_seesaw_purge_lever),
        ("p04_lh",  lambda i: build_04_handle(i, "LH")),
        ("p04_rh",  lambda i: build_04_handle(i, "RH")),
        ("p05",     build_05_tube_end_cap),
        ("p06a",    build_06a_pump_gasket),
        ("p06b",    build_06b_seesaw_gasket),
        ("p06c",    build_06c_seesaw_seal_pad),
        ("p07",     build_07_return_bellows_spring),
    ]
    paths = {}
    for idx, (key, fn) in enumerate(builders, start=1):
        print(f"[{idx}/{len(builders)}] Generating native Inventor .ipt: {key} ...")
        paths[key] = fn(inv)
        print(f"       -> Saved {Path(paths[key]).name}")
    return paths


if __name__ == "__main__":
    inv, created = ih.get_inventor(visible=False)
    try:
        build_all_ipts(inv)
    finally:
        if created:
            inv.Quit()
