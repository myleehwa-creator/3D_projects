"""
Native Autodesk Inventor 2026 Parametric Part (.ipt) Generator.

Generates 9 genuine native Inventor .ipt parts with live UserParameters (fx)
and clean named feature trees (Sketches, Extrudes, Revolves, Lofts):
  Reference Hardware:
    - Ref_Aluminum_Square_Tube_6061.ipt
    - Ref_Suction_Cup_5427A642.ipt
    - Ref_ETENWOLF_AIR3_Pump.ipt
  3D-Printable Parts:
    - 01_Center_Manifold_Body.ipt
    - 02_TPU_Docking_Sleeve.ipt
    - 03_Purge_Flapper_Door.ipt
    - 04_Operator_Handle_LH.ipt
    - 04_Operator_Handle_RH.ipt
    - 05_Tube_End_Cap.ipt
"""

import os
import sys
from pathlib import Path

# Import top-level parametric config.py from parent project folder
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
        "TUBE_OD":          (f"{cfg.TUBE_OD} mm", ih.kMillimeterLengthUnits, "1x1 in 6061 Aluminum tube OD"),
        "TUBE_WALL":        (f"{cfg.TUBE_WALL} mm", ih.kMillimeterLengthUnits, "1/8 in wall thickness"),
        "TUBE_LENGTH":      (f"{cfg.TUBE_LENGTH} mm", ih.kMillimeterLengthUnits, "4 ft tube length"),
        "CUP_PITCH":        (f"{cfg.CUP_PITCH} mm", ih.kMillimeterLengthUnits, "12-cell M10 half-cut pitch"),
        "TOP_SLOT_LEN_X":   (f"{cfg.TOP_SLOT_LEN_X} mm", ih.kMillimeterLengthUnits, "Plenum top air slot X"),
        "TOP_SLOT_WID_Y":   (f"{cfg.TOP_SLOT_WID_Y} mm", ih.kMillimeterLengthUnits, "Plenum top air slot Y"),
    })

    # 1. Hollow Square Tube Profile on YZ Plane (extruded along +X: 0..1219.2 mm)
    sk_tube = cd.Sketches.Add(cd.WorkPlanes.Item(1))  # YZ Plane
    sk_tube.Name = "Sketch_Tube_Profile"
    ih.sketch_rounded_rect_yz(sk_tube, tg, 0.0, 0.0, cfg.TUBE_OD, cfg.TUBE_OD, cfg.TUBE_OUTER_RADIUS)
    ih.sketch_rounded_rect_yz(sk_tube, tg, 0.0, 0.0, cfg.TUBE_INNER_BORE, cfg.TUBE_INNER_BORE, cfg.TUBE_INNER_RADIUS)
    ih.extrude_sketch(cd, sk_tube, "TUBE_LENGTH", ih.kPositiveExtentDirection, ih.kJoinOperation, "Extrude_Square_Tube")

    # 2. Top Center Air Slot (30 x 19 mm rounded slot at X = 609.6 mm)
    wp_top = ih.get_offset_plane(cd, 3, cfg.TUBE_HALF + 0.5)
    sk_slot = cd.Sketches.Add(wp_top)
    sk_slot.Name = "Sketch_Top_Air_Slot"
    ih.sketch_slot_xy(sk_slot, tg, cfg.X_CENTER, 0.0, cfg.TOP_SLOT_LEN_X, cfg.TOP_SLOT_WID_Y)
    ih.extrude_sketch(cd, sk_slot, cfg.TUBE_WALL + 1.5, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_Top_Air_Slot")

    # 3. Two Top M4 Tapped Mounting Holes at X = 609.6 ± 25.0 mm
    sk_m4 = cd.Sketches.Add(wp_top)
    sk_m4.Name = "Sketch_Top_M4_Holes"
    ih.sketch_circle_xy(sk_m4, tg, cfg.X_CENTER - cfg.MANIFOLD_MOUNT_OFFSET_X, 0.0, cfg.M4_TAP_DIA)
    ih.sketch_circle_xy(sk_m4, tg, cfg.X_CENTER + cfg.MANIFOLD_MOUNT_OFFSET_X, 0.0, cfg.M4_TAP_DIA)
    ih.extrude_sketch(cd, sk_m4, cfg.TUBE_WALL + 1.5, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_Top_M4_Mount_Holes")

    # 4. 12 Bottom Suction Cup Ports (G1/8 or M5 per CUP_THREAD, X = 100.85..1118.35 mm @ 92.5 mm pitch)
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

    # 1. Fitting Hex Flange (Z = 0 down to -4.0 mm)
    sk_hex = cd.Sketches.Add(cd.WorkPlanes.Item(3))  # XY
    sk_hex.Name = "Sketch_Fitting_Hex"
    ih.sketch_hex_xy(sk_hex, tg, 0.0, 0.0, spec["hex_af"])
    ih.extrude_sketch(cd, sk_hex, 4.0, ih.kNegativeExtentDirection, ih.kJoinOperation, "Extrude_Fitting_Hex")

    # 2. Fitting Stem (Z = -4.0 down to -7.5 mm)
    wp_stem = ih.get_offset_plane(cd, 3, -4.0)
    sk_stem = cd.Sketches.Add(wp_stem)
    sk_stem.Name = "Sketch_Fitting_Stem"
    ih.sketch_circle_xy(sk_stem, tg, 0.0, 0.0, spec["stem_od"] * 0.85)
    ih.extrude_sketch(cd, sk_stem, 3.5, ih.kNegativeExtentDirection, ih.kJoinOperation, "Extrude_Fitting_Stem")

    # 3. 2-Convolution Bellows Profile revolved around Z axis on XZ Plane
    sk_rev = cd.Sketches.Add(cd.WorkPlanes.Item(2))  # XZ Plane
    sk_rev.Name = "Sketch_Bellows_Profile"
    r_in = 3.2
    r_lip = cfg.CUP_BELLOWS_OD / 2.0
    h_tot = cfg.CUP_TOTAL_HEIGHT
    bellows_pts = [
        (r_in, -7.5),
        (5.0, -7.5),
        (8.5, -11.0),
        (6.2, -14.5),
        (9.3, -18.0),
        (r_lip, -h_tot),
        (r_lip - 1.6, -h_tot),
        (5.0, -17.5),
        (r_in, -11.0),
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

    # 1. Main Housing (62 x 48 x 48 mm, rounded corners R = 4 mm, Z = 0..48 mm)
    sk_body = cd.Sketches.Add(cd.WorkPlanes.Item(3))
    sk_body.Name = "Sketch_Pump_Envelope"
    ih.sketch_rounded_rect_xy(sk_body, tg, 0.0, 0.0, bx, by, 4.0)
    ih.extrude_sketch(cd, sk_body, bz, ih.kPositiveExtentDirection, ih.kJoinOperation, "Extrude_Pump_Body")

    # 2. Bottom Deflation Suction Nozzle (Z = 0 down to -14 mm)
    sk_bot = cd.Sketches.Add(cd.WorkPlanes.Item(3))
    sk_bot.Name = "Sketch_Deflation_Nozzle"
    ih.sketch_circle_xy(sk_bot, tg, 0.0, 0.0, cfg.PUMP_NOZZLE_OD)
    ih.extrude_sketch(cd, sk_bot, "PUMP_NOZZLE_LEN", ih.kNegativeExtentDirection, ih.kJoinOperation, "Extrude_Deflation_Nozzle")

    # 3. Top Inflation Exhaust Port (Z = 48..58 mm pointing UP away from cells)
    wp_top = ih.get_offset_plane(cd, 3, bz)
    sk_top = cd.Sketches.Add(wp_top)
    sk_top.Name = "Sketch_Inflation_Exhaust"
    ih.sketch_circle_xy(sk_top, tg, 0.0, 0.0, cfg.PUMP_NOZZLE_OD)
    ih.extrude_sketch(cd, sk_top, 10.0, ih.kPositiveExtentDirection, ih.kJoinOperation, "Extrude_Inflation_Exhaust")

    # 4. Internal Nozzle Air Passages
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

    ih.set_part_color(inv, doc, "ETENWOLF_MatteCharcoal", 88, 92, 102)
    out = str(INV_OUT_DIR / "Ref_ETENWOLF_AIR3_Pump.ipt")
    ih.save_and_close(doc, out)
    return out


def build_01_center_manifold(inv) -> str:
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "TUBE_OD":            (f"{cfg.TUBE_OD} mm", ih.kMillimeterLengthUnits, "Square tube OD"),
        "PRINT_CLEARANCE":    (f"{cfg.PRINT_CLEARANCE} mm", ih.kMillimeterLengthUnits, "PETG/ABS fit clearance"),
        "MANIFOLD_LENGTH_X":  (f"{cfg.MANIFOLD_LENGTH_X} mm", ih.kMillimeterLengthUnits, "Saddle length along tube"),
        "PURGE_OPENING":      (f"{cfg.PURGE_OPENING} mm", ih.kMillimeterLengthUnits, "22x22mm=484mm2 purge window"),
        "MANIFOLD_PLENUM_ID": (f"{cfg.MANIFOLD_PLENUM_ID} mm", ih.kMillimeterLengthUnits, "Vertical plenum bore"),
        "MANIFOLD_SOCKET_ID": (f"{cfg.MANIFOLD_SOCKET_ID} mm", ih.kMillimeterLengthUnits, "TPU sleeve socket bore"),
        "MANIFOLD_BLEED_DIA": (f"{cfg.MANIFOLD_BLEED_DIA} mm", ih.kMillimeterLengthUnits, "Motor cooling bleed hole"),
    })

    saddle_y_total = 2.0 * cfg.SADDLE_OUTER_Y  # 34.9 mm
    saddle_top_z = 19.0
    tower_base_z = cfg.TUBE_HALF + cfg.PRINT_CLEARANCE  # 12.95 mm

    # 1. Saddle Housing Block (Z = -8.0..19.0 mm)
    wp_sbot = ih.get_offset_plane(cd, 3, cfg.MANIFOLD_SADDLE_Z_BOT)
    sk_sad = cd.Sketches.Add(wp_sbot)
    sk_sad.Name = "Sketch_Saddle_Base"
    ih.sketch_rect_xy(sk_sad, tg, 0.0, 0.0, cfg.MANIFOLD_LENGTH_X, saddle_y_total)
    ih.extrude_sketch(cd, sk_sad, saddle_top_z - cfg.MANIFOLD_SADDLE_Z_BOT, ih.kPositiveExtentDirection, ih.kJoinOperation, "Saddle_Housing")

    # 2. Central Plenum Tower (Z = 12.95..55.0 mm)
    wp_tbase = ih.get_offset_plane(cd, 3, tower_base_z)
    sk_tow = cd.Sketches.Add(wp_tbase)
    sk_tow.Name = "Sketch_Plenum_Tower"
    ih.sketch_rect_xy(sk_tow, tg, 0.0, 0.0, cfg.MANIFOLD_TOWER_W_X, saddle_y_total)
    ih.extrude_sketch(cd, sk_tow, 55.0 - tower_base_z, ih.kPositiveExtentDirection, ih.kJoinOperation, "Plenum_Tower")

    # 3. Upper Cylindrical Docking Neck + Flat Rear Spine (Z = 52.0..72.0 mm)
    wp_neck = ih.get_offset_plane(cd, 3, 52.0)
    sk_neck = cd.Sketches.Add(wp_neck)
    sk_neck.Name = "Sketch_Upper_Neck"
    ih.sketch_circle_xy(sk_neck, tg, 0.0, 0.0, cfg.MANIFOLD_TOWER_W_X)
    ih.extrude_sketch(cd, sk_neck, cfg.MANIFOLD_TOP_Z - 52.0, ih.kPositiveExtentDirection, ih.kJoinOperation, "Upper_Docking_Neck")

    sk_spine = cd.Sketches.Add(wp_neck)
    sk_spine.Name = "Sketch_Flat_Rear_Spine"
    ih.sketch_rect_xy(sk_spine, tg, 0.0, cfg.SADDLE_OUTER_Y / 2.0, 24.0, cfg.SADDLE_OUTER_Y)
    ih.extrude_sketch(cd, sk_spine, cfg.MANIFOLD_TOP_Z - 52.0, ih.kPositiveExtentDirection, ih.kJoinOperation, "Flat_Rear_Print_Spine")

    # 4. Raised 1.5 mm Front Purge Window Sealing Lip (Y = -17.45 to -18.95 mm)
    wp_front = ih.get_offset_plane(cd, 2, -cfg.SADDLE_OUTER_Y)
    sk_lip = cd.Sketches.Add(wp_front)
    sk_lip.Name = "Sketch_Purge_Sealing_Lip"
    lip_outer = cfg.PURGE_OPENING + 2.0 * cfg.PURGE_LIP_WALL
    ih.sketch_rect_xz(sk_lip, tg, 0.0, cfg.PURGE_CENTER_Z, lip_outer, lip_outer)
    ih.extrude_sketch(cd, sk_lip, cfg.PURGE_LIP_HEIGHT, ih.kNegativeExtentDirection, ih.kJoinOperation, "Purge_Sealing_Lip")

    # 5. Integrated Clevis Ears (X = -13.5..-9.5 & +9.5..+13.5, pivot at Y=-22.5, Z=54.5)
    ear_r = cfg.CLEVIS_EAR_RADIUS
    arm_len_y = -14.0 - cfg.CLEVIS_PIVOT_Y
    for side_lbl, x_start in [("LH", -(cfg.CLEVIS_GAP_X / 2.0 + cfg.CLEVIS_EAR_THK)), ("RH", cfg.CLEVIS_GAP_X / 2.0)]:
        wp_ear = ih.get_offset_plane(cd, 1, x_start)
        sk_ear = cd.Sketches.Add(wp_ear)
        sk_ear.Name = f"Sketch_Clevis_Ear_{side_lbl}"
        ih.sketch_circle_yz(sk_ear, tg, cfg.CLEVIS_PIVOT_Y, cfg.CLEVIS_PIVOT_Z, 2.0 * ear_r)
        ih.extrude_sketch(cd, sk_ear, cfg.CLEVIS_EAR_THK, ih.kPositiveExtentDirection, ih.kJoinOperation, f"Clevis_Boss_{side_lbl}")

        sk_arm = cd.Sketches.Add(wp_ear)
        sk_arm.Name = f"Sketch_Clevis_Arm_{side_lbl}"
        ih.sketch_rect_yz(sk_arm, tg, cfg.CLEVIS_PIVOT_Y + arm_len_y / 2.0, cfg.CLEVIS_PIVOT_Z, arm_len_y, 2.0 * ear_r)
        ih.extrude_sketch(cd, sk_arm, cfg.CLEVIS_EAR_THK, ih.kPositiveExtentDirection, ih.kJoinOperation, f"Clevis_Arm_{side_lbl}")

    # 6. Return-Spring Anchor Lug (X = -3..+3, Y = -23..-14, Z = 60..66)
    wp_lug = ih.get_offset_plane(cd, 1, -3.0)
    sk_lug = cd.Sketches.Add(wp_lug)
    sk_lug.Name = "Sketch_Spring_Anchor_Lug"
    ih.sketch_rect_yz(sk_lug, tg, -18.5, 63.0, 9.0, 6.0)
    ih.extrude_sketch(cd, sk_lug, 6.0, ih.kPositiveExtentDirection, ih.kJoinOperation, "Spring_Anchor_Lug")

    # ---------------- SUBTRACTIVE CUTS ----------------

    # A. Tube Saddle Clearance Cutout (25.90 mm wide, ceiling Z = 12.95 mm)
    wp_c1 = ih.get_offset_plane(cd, 3, cfg.MANIFOLD_SADDLE_Z_BOT - 1.0)
    sk_tc = cd.Sketches.Add(wp_c1)
    sk_tc.Name = "Sketch_Tube_Clearance_Cut"
    ih.sketch_rect_xy(sk_tc, tg, 0.0, 0.0, cfg.MANIFOLD_LENGTH_X + 4.0, cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE)
    ih.extrude_sketch(cd, sk_tc, tower_base_z - (cfg.MANIFOLD_SADDLE_Z_BOT - 1.0), ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Tube_Saddle_Channel")

    # B. Bottom 2.0 mm EPDM Sealing Gasket Pocket (36 x 23 mm rounded)
    wp_gask = ih.get_offset_plane(cd, 3, tower_base_z - 0.5)
    sk_gask = cd.Sketches.Add(wp_gask)
    sk_gask.Name = "Sketch_EPDM_Gasket_Pocket"
    ih.sketch_rounded_rect_xy(sk_gask, tg, 0.0, 0.0, cfg.MANIFOLD_GASKET_X, cfg.MANIFOLD_GASKET_Y, 4.0)
    ih.extrude_sketch(cd, sk_gask, cfg.MANIFOLD_GASKET_POCKET_D + 0.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_EPDM_Gasket_Pocket")

    # C. Lower Slot-to-Plenum Transition (30 x 19 mm rounded slot)
    sk_tr = cd.Sketches.Add(wp_gask)
    sk_tr.Name = "Sketch_Slot_Transition"
    ih.sketch_slot_xy(sk_tr, tg, 0.0, 0.0, cfg.TOP_SLOT_LEN_X, cfg.TOP_SLOT_WID_Y)
    ih.extrude_sketch(cd, sk_tr, 8.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Plenum_Slot_Transition")

    # D. Vertical Ø22.0 mm Plenum Bore
    sk_pl = cd.Sketches.Add(wp_gask)
    sk_pl.Name = "Sketch_Plenum_Bore"
    ih.sketch_circle_xy(sk_pl, tg, 0.0, 0.0, cfg.MANIFOLD_PLENUM_ID)
    ih.extrude_sketch(cd, sk_pl, cfg.MANIFOLD_TOP_Z - tower_base_z + 2.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Vertical_Plenum_Bore")

    # E. Top Ø24.5 mm TPU Docking Socket (depth 16.0 mm: Z = 56..72 mm)
    wp_top_m = ih.get_offset_plane(cd, 3, cfg.MANIFOLD_TOP_Z + 1.0)
    sk_sock = cd.Sketches.Add(wp_top_m)
    sk_sock.Name = "Sketch_TPU_Socket_Bore"
    ih.sketch_circle_xy(sk_sock, tg, 0.0, 0.0, cfg.MANIFOLD_SOCKET_ID)
    ih.extrude_sketch(cd, sk_sock, cfg.MANIFOLD_SOCKET_DEPTH + 1.0, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_TPU_Docking_Socket")

    # F. Front 22.0 x 22.0 mm (484 mm²) Purge Window
    sk_pw = cd.Sketches.Add(cd.WorkPlanes.Item(2))  # XZ Plane (Y = 0)
    sk_pw.Name = "Sketch_Purge_Window_22x22"
    ih.sketch_rect_xz(sk_pw, tg, 0.0, cfg.PURGE_CENTER_Z, cfg.PURGE_OPENING, cfg.PURGE_OPENING)
    ih.extrude_sketch(cd, sk_pw, cfg.SADDLE_OUTER_Y + cfg.PURGE_LIP_HEIGHT + 3.0, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_Purge_Window_22x22")

    # G. Permanent Ø2.2 mm Motor-Cooling Bleed Hole (Rear +Y face at Z = 52.5 mm)
    sk_bl = cd.Sketches.Add(cd.WorkPlanes.Item(2))
    sk_bl.Name = "Sketch_Motor_Cooling_Bleed_Hole"
    ih.sketch_circle_xz(sk_bl, tg, 0.0, cfg.MANIFOLD_BLEED_Z, cfg.MANIFOLD_BLEED_DIA)
    ih.extrude_sketch(cd, sk_bl, cfg.SADDLE_OUTER_Y + 3.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Motor_Bleed_Hole_2_2mm")

    # H. M4 Mounting Flange Through-Holes & Counterbores at X = ±25.0 mm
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

    # I. Clevis M3 Pivot Pin Holes (Ø3.2 mm along X)
    wp_pin = ih.get_offset_plane(cd, 1, -20.0)
    sk_pin = cd.Sketches.Add(wp_pin)
    sk_pin.Name = "Sketch_Clevis_M3_Pin_Holes"
    ih.sketch_circle_yz(sk_pin, tg, cfg.CLEVIS_PIVOT_Y, cfg.CLEVIS_PIVOT_Z, cfg.M3_PIN_CLEAR_DIA)
    ih.extrude_sketch(cd, sk_pin, 40.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Clevis_M3_Pivot_Holes")

    # J. Spring-Anchor Hole (Ø2.5 mm along X)
    sk_sh = cd.Sketches.Add(wp_lug)
    sk_sh.Name = "Sketch_Spring_Anchor_Hole"
    ih.sketch_circle_yz(sk_sh, tg, -20.0, 63.0, 2.5)
    ih.extrude_sketch(cd, sk_sh, 8.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Spring_Anchor_Hole")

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

    z_bot = cfg.MANIFOLD_TOP_Z - cfg.MANIFOLD_SOCKET_DEPTH  # 56.0 mm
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
    rib_half_base = 1.0
    rib_half_crest = 0.3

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
            (r_bore_nom, z_bot + rz + rib_half_base),
            (r_rib_peak, z_bot + rz + rib_half_crest),
            (r_rib_peak, z_bot + rz - rib_half_crest),
            (r_bore_nom, z_bot + rz - rib_half_base),
        ])
    pts_rz.extend([
        (r_bore_nom, z_bot + z_shelf),
        (r_flow_min, z_bot + z_shelf - 1.0),
    ])

    sk_rev = cd.Sketches.Add(cd.WorkPlanes.Item(2))  # XZ Plane
    sk_rev.Name = "Sketch_TPU_Sleeve_Profile"
    ih.sketch_closed_poly_xz(sk_rev, tg, pts_rz)
    ih.revolve_sketch_z(cd, sk_rev, tg, ih.kJoinOperation, "Revolve_TPU_Docking_Sleeve")

    ih.set_part_color(inv, doc, "TPU95A_SafetyOrange", 242, 122, 26)
    out = str(INV_OUT_DIR / "02_TPU_Docking_Sleeve.ipt")
    ih.save_and_close(doc, out)
    return out


def build_03_purge_flapper_door(inv) -> str:
    doc = ih.new_part_doc(inv)
    cd = doc.ComponentDefinition
    tg = inv.TransientGeometry

    ih.add_user_params(doc, {
        "FLAPPER_RECESS_W":      (f"{cfg.FLAPPER_RECESS_W} mm", ih.kMillimeterLengthUnits, "Foam pad recess width"),
        "FLAPPER_RECESS_D":      (f"{cfg.FLAPPER_RECESS_D} mm", ih.kMillimeterLengthUnits, "Foam pad recess depth"),
        "FLAPPER_LEVER_REACH_X": (f"{cfg.FLAPPER_LEVER_REACH_X} mm", ih.kMillimeterLengthUnits, "Thumb paddle X reach"),
    })

    y_outer = cfg.FLAPPER_OUTER_FACE_Y   # -25.45 mm
    y_inner = cfg.FLAPPER_INNER_FACE_Y   # -19.95 mm
    plate_thk = y_inner - y_outer        # 5.50 mm
    arm_thk = 4.5
    knuckle_w = cfg.CLEVIS_GAP_X - 0.6   # 18.4 mm
    knuckle_r = 3.8

    # WorkPlane on flat outer face Y = y_outer (-25.45 mm); extrude in +Y (kPositiveExtentDirection)
    wp_outer = ih.get_offset_plane(cd, 2, y_outer)

    # 1. Main Door Plate (30 x 30 mm)
    sk_plate = cd.Sketches.Add(wp_outer)
    sk_plate.Name = "Sketch_Flapper_Plate"
    ih.sketch_rect_xz(sk_plate, tg, 0.0, cfg.PURGE_CENTER_Z, cfg.FLAPPER_PLATE_W, cfg.FLAPPER_PLATE_H)
    ih.extrude_sketch(cd, sk_plate, plate_thk, ih.kPositiveExtentDirection, ih.kJoinOperation, "Flapper_Main_Plate")

    # 2. Hinge Knuckle Bridge & Cylinder
    sk_br = cd.Sketches.Add(wp_outer)
    sk_br.Name = "Sketch_Knuckle_Bridge"
    bridge_h = cfg.CLEVIS_PIVOT_Z - 48.0
    ih.sketch_rect_xz(sk_br, tg, 0.0, 48.0 + bridge_h / 2.0, knuckle_w, bridge_h)
    ih.extrude_sketch(cd, sk_br, plate_thk, ih.kPositiveExtentDirection, ih.kJoinOperation, "Hinge_Knuckle_Bridge")

    wp_kn = ih.get_offset_plane(cd, 1, -knuckle_w / 2.0)
    sk_kn = cd.Sketches.Add(wp_kn)
    sk_kn.Name = "Sketch_Hinge_Knuckle"
    ih.sketch_circle_yz(sk_kn, tg, cfg.CLEVIS_PIVOT_Y, cfg.CLEVIS_PIVOT_Z, 2.0 * knuckle_r)
    ih.extrude_sketch(cd, sk_kn, knuckle_w, ih.kPositiveExtentDirection, ih.kJoinOperation, "Hinge_Knuckle_Cylinder")

    # 3. Ergonomic Lever Riser, Horizontal Reach Bar & Thumb Paddle (flush with Y = y_outer)
    sk_riser = cd.Sketches.Add(wp_outer)
    sk_riser.Name = "Sketch_Lever_Riser"
    riser_pts = [
        (13.5, 36.0),
        (15.5, 36.0),
        (22.0, 44.0),
        (22.0, cfg.FLAPPER_LEVER_Z + 3.0),
        (15.5, cfg.FLAPPER_LEVER_Z + 3.0),
        (15.5, 48.0),
        (13.5, 48.0),
    ]
    ih.sketch_closed_poly_xz(sk_riser, tg, riser_pts)
    ih.extrude_sketch(cd, sk_riser, arm_thk, ih.kPositiveExtentDirection, ih.kJoinOperation, "Lever_Riser_Arm")

    sk_bar = cd.Sketches.Add(wp_outer)
    sk_bar.Name = "Sketch_Lever_Reach_Bar"
    bar_len = cfg.FLAPPER_LEVER_REACH_X - 18.0
    ih.sketch_rect_xz(sk_bar, tg, 18.0 + bar_len / 2.0, cfg.FLAPPER_LEVER_Z, bar_len, 6.0)
    ih.extrude_sketch(cd, sk_bar, arm_thk, ih.kPositiveExtentDirection, ih.kJoinOperation, "Lever_Reach_Bar")

    sk_pad = cd.Sketches.Add(wp_outer)
    sk_pad.Name = "Sketch_Ergonomic_Thumb_Paddle"
    ih.sketch_rounded_rect_xz(sk_pad, tg, cfg.FLAPPER_LEVER_REACH_X, cfg.FLAPPER_LEVER_Z, 18.0, 16.0, 4.0)
    ih.extrude_sketch(cd, sk_pad, arm_thk, ih.kPositiveExtentDirection, ih.kJoinOperation, "Ergonomic_Thumb_Paddle")

    # 4. Return-Spring Hook Tab (left side of door, coplanar with Y = y_outer)
    sk_sp = cd.Sketches.Add(wp_outer)
    sk_sp.Name = "Sketch_Spring_Hook_Tab"
    ih.sketch_rect_xz(sk_sp, tg, -17.5, 46.0, 7.0, 6.0)
    ih.extrude_sketch(cd, sk_sp, arm_thk, ih.kPositiveExtentDirection, ih.kJoinOperation, "Return_Spring_Hook_Tab")

    # ---------------- SUBTRACTIVE CUTS ----------------

    # A. 25 x 25 x 2.0 mm Inner Foam Recess on +Y face (Y = y_inner cutting in -Y)
    wp_inner = ih.get_offset_plane(cd, 2, y_inner + 0.5)
    sk_rec = cd.Sketches.Add(wp_inner)
    sk_rec.Name = "Sketch_Foam_Pad_Recess_25x25"
    ih.sketch_rect_xz(sk_rec, tg, 0.0, cfg.PURGE_CENTER_Z, cfg.FLAPPER_RECESS_W, cfg.FLAPPER_RECESS_W)
    ih.extrude_sketch(cd, sk_rec, cfg.FLAPPER_RECESS_D + 0.5, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_Foam_Pad_Recess")

    # B. M3 Free-Pivot Hole through Knuckle
    wp_kn_cut = ih.get_offset_plane(cd, 1, -(knuckle_w / 2.0 + 2.0))
    sk_ph = cd.Sketches.Add(wp_kn_cut)
    sk_ph.Name = "Sketch_M3_Pivot_Hole"
    ih.sketch_circle_yz(sk_ph, tg, cfg.CLEVIS_PIVOT_Y, cfg.CLEVIS_PIVOT_Z, cfg.M3_HINGE_FREE_DIA)
    ih.extrude_sketch(cd, sk_ph, knuckle_w + 4.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_M3_Pivot_Hole")

    # C. Spring-Hook Hole & Optional M3 Pushrod Hole
    wp_hcut = ih.get_offset_plane(cd, 2, y_outer - 1.0)
    sk_holes = cd.Sketches.Add(wp_hcut)
    sk_holes.Name = "Sketch_Spring_And_Linkage_Holes"
    ih.sketch_circle_xz(sk_holes, tg, -18.5, 46.0, 2.5)
    ih.sketch_circle_xz(sk_holes, tg, 45.0, cfg.FLAPPER_LEVER_Z, cfg.M3_PIN_CLEAR_DIA)
    ih.extrude_sketch(cd, sk_holes, arm_thk + 2.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Spring_And_Pushrod_Holes")

    ih.set_part_color(inv, doc, "PETG_SignalRed", 224, 46, 46)
    out = str(INV_OUT_DIR / "03_Purge_Flapper_Door.ipt")
    ih.save_and_close(doc, out)
    return out


def build_04_handle(inv, side: str) -> str:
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

    saddle_w_y = 2.0 * cfg.SADDLE_OUTER_Y  # 34.9 mm
    saddle_len_x = cfg.HANDLE_CLAMP_LEN_X  # 40.0 mm
    saddle_top_z = cfg.HANDLE_SADDLE_TOP_Z  # 18.0 mm
    tube_bot_z = -cfg.TUBE_HALF            # -12.7 mm
    pinch_bot_z = -24.5

    # 1. Upper/Side Saddle Clamp Block (Z = -12.7..+18.0 mm)
    wp_tb = ih.get_offset_plane(cd, 3, tube_bot_z)
    sk_sad = cd.Sketches.Add(wp_tb)
    sk_sad.Name = "Sketch_Saddle_Clamp"
    ih.sketch_rect_xy(sk_sad, tg, 0.0, 0.0, saddle_len_x, saddle_w_y)
    ih.extrude_sketch(cd, sk_sad, saddle_top_z - tube_bot_z, ih.kPositiveExtentDirection, ih.kJoinOperation, "Saddle_Clamp_Body")

    # 2. Outward-Offset Lower Pinch Jaw (clears adjacent Ø20mm suction cup by >2.7 mm!)
    jaw_len_x = 18.5
    jaw_cx = out_sign * (saddle_len_x / 2.0 - jaw_len_x / 2.0)
    wp_pb = ih.get_offset_plane(cd, 3, pinch_bot_z)
    sk_jaw = cd.Sketches.Add(wp_pb)
    sk_jaw.Name = "Sketch_Lower_Pinch_Jaw"
    ih.sketch_rect_xy(sk_jaw, tg, jaw_cx, 0.0, jaw_len_x, saddle_w_y)
    ih.extrude_sketch(cd, sk_jaw, tube_bot_z - pinch_bot_z + 1.0, ih.kPositiveExtentDirection, ih.kJoinOperation, "Lower_Split_Pinch_Jaw")

    # 3. Contoured Ergonomic Vertical Grip via Native Revolve Profile (exact flat top at Z=128 mm, zero spline bulge!)
    sk_grip = cd.Sketches.Add(cd.WorkPlanes.Item(2))  # XZ Plane
    sk_grip.Name = "Sketch_Ergonomic_Grip_Contour"
    grip_pts = [
        (0.0,   saddle_top_z - 1.0),
        (12.75, saddle_top_z - 1.0),
        (12.75, 18.0),
        (13.8,  34.0),
        (14.6,  56.0),                    # Lower palm swell (Ø29.2 mm)
        (cfg.HANDLE_GRIP_DIA / 2.0, 75.0),  # Nominal Ø28.0 mm grip
        (13.25, 100.0),                   # Index/thumb contour
        (15.5,  118.0),                   # Flared pommel guard
        (14.5,  128.0),                   # Flat top landing face (Z = 128.0 mm)
        (0.0,   128.0),
    ]
    ih.sketch_closed_poly_xz(sk_grip, tg, grip_pts)
    ih.revolve_sketch_z(cd, sk_grip, tg, ih.kJoinOperation, "Revolve_Ergonomic_Vertical_Grip")

    # 4. RH-Only Integrated Thumb-Lever Guide Bracket & Travel Stop
    if side == "RH":
        wp_g60 = ih.get_offset_plane(cd, 3, 60.0)
        sk_br = cd.Sketches.Add(wp_g60)
        sk_br.Name = "Sketch_Thumb_Guide_Bridge"
        ih.sketch_rect_xy(sk_br, tg, -17.5, -10.25, 35.0, 8.5)
        ih.extrude_sketch(cd, sk_br, 17.5, ih.kPositiveExtentDirection, ih.kJoinOperation, "Thumb_Guide_Rear_Bridge")

        sk_hd = cd.Sketches.Add(wp_g60)
        sk_hd.Name = "Sketch_Thumb_Guide_Head"
        ih.sketch_rect_xy(sk_hd, tg, -29.5, -21.0, 11.0, 13.0)
        ih.extrude_sketch(cd, sk_hd, 17.5, ih.kPositiveExtentDirection, ih.kJoinOperation, "Thumb_Guide_U_Head")

        wp_gus = ih.get_offset_plane(cd, 2, -6.0)
        sk_gus = cd.Sketches.Add(wp_gus)
        sk_gus.Name = "Sketch_SupportFree_Gusset"
        ih.sketch_closed_poly_xz(sk_gus, tg, [(-35.0, 77.5), (-10.0, 77.5), (-10.0, 92.5)])
        ih.extrude_sketch(cd, sk_gus, 8.5, ih.kNegativeExtentDirection, ih.kJoinOperation, "Thumb_Guide_Gusset")

        # Cut Open-Front U-Guide Slot (Z = 64..73 mm, rear stop at Y = -14.5 mm)
        wp_sl = ih.get_offset_plane(cd, 3, 64.0)
        sk_sl = cd.Sketches.Add(wp_sl)
        sk_sl.Name = "Sketch_Thumb_Guide_Slot"
        ih.sketch_rect_xy(sk_sl, tg, -29.5, -21.75, 15.0, 14.5)
        ih.extrude_sketch(cd, sk_sl, 9.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Thumb_Guide_U_Slot")

        # Optional Vertical M3 Pivot Hole through Guide Rails
        wp_piv = ih.get_offset_plane(cd, 3, 58.0)
        sk_piv = cd.Sketches.Add(wp_piv)
        sk_piv.Name = "Sketch_Optional_M3_Pivot"
        ih.sketch_circle_xy(sk_piv, tg, -29.5, -23.0, cfg.M3_PIN_CLEAR_DIA)
        ih.extrude_sketch(cd, sk_piv, 22.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Optional_M3_Pivot_Hole")

    # ---------------- SUBTRACTIVE CUTS ----------------

    # A. Tube Saddle Bore Cutout (25.90 x 25.90 mm -> 0.25 mm clearance all 4 sides)
    wp_bx = ih.get_offset_plane(cd, 1, -(saddle_len_x / 2.0 + 2.0))
    sk_bore = cd.Sketches.Add(wp_bx)
    sk_bore.Name = "Sketch_Tube_Clearance_Bore"
    bore_w = cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE
    ih.sketch_rect_yz(sk_bore, tg, 0.0, 0.0, bore_w, bore_w)
    ih.extrude_sketch(cd, sk_bore, saddle_len_x + 4.0, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Tube_Clearance_Bore")

    # B. Lower Flex-Split Clamping Slot (2.0 mm wide along Y = -1..+1)
    wp_sp = ih.get_offset_plane(cd, 3, pinch_bot_z - 1.0)
    sk_sp = cd.Sketches.Add(wp_sp)
    sk_sp.Name = "Sketch_Split_Clamp_Slot"
    ih.sketch_rect_xy(sk_sp, tg, jaw_cx, 0.0, jaw_len_x + 4.0, 2.0)
    ih.extrude_sketch(cd, sk_sp, tube_bot_z - pinch_bot_z + 2.5, ih.kPositiveExtentDirection, ih.kCutOperation, "Cut_Split_Clamp_Slot")

    # C. Two M4 Clamp Bolts + Counterbores (-Y) + Captive Hex Nut Traps (+Y) at Z = -19.0 mm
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

    flange_h = cfg.END_CAP_FLANGE_THK  # 4.0 mm
    plug_len = cfg.END_CAP_PLUG_LEN    # 18.0 mm
    z_top = flange_h + plug_len        # 22.0 mm

    rib_peak_w = cfg.TUBE_INNER_BORE + 2.0 * cfg.END_CAP_RIB_INTERFERENCE  # 19.00 mm
    core_w = rib_peak_w - 2.0 * cfg.END_CAP_RIB_HEIGHT                     # 18.20 mm
    tip_w = core_w - 2.0 * cfg.END_CAP_CHAMFER                             # 14.20 mm

    # 1. Outer Flange Cap (25.4 x 25.4 x 4.0 mm, R = 1.5 mm)
    sk_fl = cd.Sketches.Add(cd.WorkPlanes.Item(3))
    sk_fl.Name = "Sketch_Outer_Flange"
    ih.sketch_rounded_rect_xy(sk_fl, tg, 0.0, 0.0, cfg.TUBE_OD, cfg.TUBE_OD, cfg.TUBE_OUTER_RADIUS)
    ih.extrude_sketch(cd, sk_fl, "END_CAP_FLANGE_THK", ih.kPositiveExtentDirection, ih.kJoinOperation, "Outer_Flange_Cap")

    # 2. Main Plug Core (Z = 4.0..20.0 mm) + Tip 2.0 mm Chamfer Loft (Z = 20.0..22.0 mm)
    wp_p0 = ih.get_offset_plane(cd, 3, flange_h)
    sk_p0 = cd.Sketches.Add(wp_p0)
    sk_p0.Name = "Sketch_Plug_Core"
    ih.sketch_rounded_rect_xy(sk_p0, tg, 0.0, 0.0, core_w, core_w, 2.0)
    ih.extrude_sketch(cd, sk_p0, plug_len - cfg.END_CAP_CHAMFER, ih.kPositiveExtentDirection, ih.kJoinOperation, "Plug_Core_Stem")

    # Tip 2.0 mm Lead-In Chamfer via Native Loft (Z = 20.0 -> 22.0 mm)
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
    feat_ch = cd.Features.LoftFeatures.Add(ldef)
    feat_ch.Name = "Loft_Tip_LeadIn_Chamfer"

    # 3. Two 0.4 mm Perimeter Sealing Ribs (Z = 8.3..9.5 mm and Z = 14.3..15.5 mm)
    #    Each rib has tapered ramp -> crest -> ramp via native Inventor Lofts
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
            rf = cd.Features.LoftFeatures.Add(rdef)
            rf.Name = f"Sealing_Rib_{rib_idx}_Seg{seg_i + 1}"

    # 4. Internal Flex / Lightening Pocket from Tip (11 x 11 x 14 mm)
    wp_ptop = ih.get_offset_plane(cd, 3, z_top + 0.5)
    sk_pk = cd.Sketches.Add(wp_ptop)
    sk_pk.Name = "Sketch_TPU_Flex_Pocket"
    ih.sketch_rounded_rect_xy(sk_pk, tg, 0.0, 0.0, 11.0, 11.0, 2.0)
    ih.extrude_sketch(cd, sk_pk, z_top - 8.0 + 0.5, ih.kNegativeExtentDirection, ih.kCutOperation, "Cut_TPU_Flex_Pocket")

    ih.set_part_color(inv, doc, "TPU95A_SafetyOrange", 242, 122, 26)
    out = str(INV_OUT_DIR / "05_Tube_End_Cap.ipt")
    ih.save_and_close(doc, out)
    return out


def build_all_ipts(inv) -> dict:
    os.makedirs(INV_OUT_DIR, exist_ok=True)
    builders = [
        ("tube",    build_ref_aluminum_tube),
        ("cup",     build_ref_suction_cup),
        ("pump",    build_ref_pump),
        ("p01",     build_01_center_manifold),
        ("p02",     build_02_tpu_docking_sleeve),
        ("p03",     build_03_purge_flapper_door),
        ("p04_lh",  lambda i: build_04_handle(i, "LH")),
        ("p04_rh",  lambda i: build_04_handle(i, "RH")),
        ("p05",     build_05_tube_end_cap),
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
