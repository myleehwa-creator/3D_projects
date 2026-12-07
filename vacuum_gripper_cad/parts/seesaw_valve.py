"""
Part 03A & 03B: Separated Seesaw Push-to-Open Purge Valve (Material: PETG / ABS) — Rev 2.0

Mounted independently from the pump at X = PURGE_VALVE_X (702.0 mm, right next to RH Handle!).
  - 03A_Seesaw_Valve_Base:
      * Low-profile saddle clamping over tube (X_local = -24..+33 mm -> global 678..735 mm).
      * 2.0 mm bottom EPDM gasket pocket around the 22 x 19 mm tube top purge port.
      * 22.0 x 22.0 mm (484 mm²) top purge opening surrounded by a 1.5 mm raised sealing lip (Z = 21.0 mm).
      * Twin M3 fulcrum clevis ears at X_local = +18.0 mm, Z = 27.5 mm (axis along Y).
      * Stepped right spring deck (Z = 16.5 mm) with Ø8.5 mm compression spring pocket at X_local = +27.5 mm.
      * Two M4 counterbored mount holes at X_local = -18.5 mm & +18.0 mm.
  - 03B_Seesaw_Purge_Lever:
      * Inline Y = 0 ergonomic seesaw rocker (zero twisting torque on M3 fulcrum pin!).
      * Left sealing pad (30 x 30 mm) with 25 x 25 x 2.0 mm bottom recess for a 3.0 mm silicone/EPDM foam pad.
      * Right wide thumb-press pad (X_local = +24..+41.5 mm, global 726..743.5 mm, right beside RH grip!)
        with downward Ø5.5 mm spring-locator boss.
      * Press DOWN (-Z) with right thumb by ~7.5 mm -> rocks >22° around M3 fulcrum -> pops sealing pad
        straight UP (+Z) by >7 mm to dump vacuum in <0.1 s! Release thumb -> compression spring snaps shut.
      * Continuous dead-flat top surface (Z = 30.5 mm) -> prints upside-down 100% support-free!
"""

import cadquery as cq
import config as cfg


def build_seesaw_valve_base() -> cq.Workplane:
    """Builds 03A_Seesaw_Valve_Base in local coordinates (X=0 maps to PURGE_VALVE_X = 702.0 mm)."""
    saddle_y_total = 2.0 * cfg.SADDLE_OUTER_Y  # 34.9 mm
    x_min = cfg.PURGE_BASE_X_MIN               # -24.0 mm
    x_max = cfg.PURGE_BASE_X_MAX               # +34.0 mm
    x_step = 24.0                              # stepped down right deck for thumb travel
    tube_cut_top_z = cfg.TUBE_HALF + cfg.PRINT_CLEARANCE  # 12.95 mm

    # 1. Main Left/Center Saddle Block (X = -24..+22 mm, Z = -8.0..19.5 mm)
    left_len = x_step - x_min
    base_left = (
        cq.Workplane("XY")
        .workplane(offset=cfg.MANIFOLD_SADDLE_Z_BOT)
        .center(x_min + left_len / 2.0, 0.0)
        .rect(left_len, saddle_y_total)
        .extrude(cfg.PURGE_BASE_TOP_Z - cfg.MANIFOLD_SADDLE_Z_BOT)
    )

    # 2. Stepped Right Spring Deck Saddle (X = +22..+33 mm, Z = -8.0..16.5 mm -> gives 8.5 mm thumb stroke!)
    right_len = x_max - x_step
    base_right = (
        cq.Workplane("XY")
        .workplane(offset=cfg.MANIFOLD_SADDLE_Z_BOT)
        .center(x_step + right_len / 2.0, 0.0)
        .rect(right_len, saddle_y_total)
        .extrude(cfg.PURGE_SPRING_DECK_Z - cfg.MANIFOLD_SADDLE_Z_BOT)
    )

    # 3. Raised 1.5 mm Top Sealing Lip around 22 x 22 mm Purge Opening (Z = 19.5..21.0 mm)
    lip_outer = cfg.PURGE_OPENING + 2.0 * cfg.PURGE_LIP_WALL  # 24.0 mm
    sealing_lip = (
        cq.Workplane("XY")
        .workplane(offset=cfg.PURGE_BASE_TOP_Z)
        .rect(lip_outer, lip_outer)
        .extrude(cfg.PURGE_LIP_HEIGHT)
    )

    # 4. Twin Fulcrum Clevis Ears at X = SEESAW_FULCRUM_X (+18.0 mm), Z = 27.5 mm (Pin along Y!)
    #    Positioned at Y = -11.5..-7.5 and Y = +7.5..+11.5 (inner gap 15.0 mm)
    ear_r = 4.0
    ear_y_starts = [
        -(cfg.SEESAW_CLEVIS_GAP_Y / 2.0 + cfg.SEESAW_CLEVIS_EAR_Y),
        +(cfg.SEESAW_CLEVIS_GAP_Y / 2.0),
    ]
    ears = None
    for ys in ear_y_starts:
        # XZ normal is -Y -> offset = -ys places plane at Y = ys, extruding -ear_y moves in +Y!
        cyl = (
            cq.Workplane("XZ")
            .workplane(offset=-ys)
            .center(cfg.SEESAW_FULCRUM_X, cfg.SEESAW_FULCRUM_Z)
            .circle(ear_r)
            .extrude(-cfg.SEESAW_CLEVIS_EAR_Y)
        )
        post_h = cfg.SEESAW_FULCRUM_Z - (cfg.PURGE_BASE_TOP_Z - 1.0)
        post = (
            cq.Workplane("XZ")
            .workplane(offset=-ys)
            .center(cfg.SEESAW_FULCRUM_X, cfg.PURGE_BASE_TOP_Z - 1.0 + post_h / 2.0)
            .rect(2.0 * ear_r, post_h)
            .extrude(-cfg.SEESAW_CLEVIS_EAR_Y)
        )
        e_one = cyl.union(post)
        ears = e_one if ears is None else ears.union(e_one)

    body = base_left.union(base_right).union(sealing_lip).union(ears)

    # ---------------- SUBTRACTIVE CUTS ----------------

    # A. Tube Saddle Clearance Channel (25.90 mm wide, ceiling at Z = 12.95 mm)
    total_len = x_max - x_min
    tube_cut_bot_z = cfg.MANIFOLD_SADDLE_Z_BOT - 2.0
    tube_channel = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_bot_z)
        .center(x_min + total_len / 2.0, 0.0)
        .rect(total_len + 4.0, cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE)
        .extrude(tube_cut_top_z - tube_cut_bot_z)
    )
    body = body.cut(tube_channel)

    # B. Bottom 2.0 mm EPDM Sealing Gasket Pocket (28 x 23 mm rounded around 22 x 19 mm tube port)
    gasket_pocket = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_top_z - 0.5)
        .rect(28.0, cfg.MANIFOLD_GASKET_Y)
        .extrude(cfg.MANIFOLD_GASKET_POCKET_D + 0.5)
        .edges("|Z")
        .fillet(4.0)
    )
    body = body.cut(gasket_pocket)

    # C. Top 22.0 x 22.0 mm (484 mm²) Rectangular Purge Window through Lip & Deck into Tube
    purge_cut = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_top_z - 0.5)
        .rect(cfg.PURGE_OPENING, cfg.PURGE_OPENING)
        .extrude(cfg.PURGE_BASE_TOP_Z + cfg.PURGE_LIP_HEIGHT - tube_cut_top_z + 2.5)
    )
    body = body.cut(purge_cut)

    # D. Two M4 Mounting Holes + Counterbores at X_local = -18.5 & +18.0 mm (Y = 0)
    m4_pts = [(cfg.PURGE_MOUNT_X_LOCAL, 0.0), (cfg.PURGE_MOUNT_X_RIGHT, 0.0)]
    m4_thru = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_top_z - 0.5)
        .pushPoints(m4_pts)
        .circle(cfg.M4_CLEAR_DIA / 2.0)
        .extrude(cfg.PURGE_BASE_TOP_Z - tube_cut_top_z + 2.0)
    )
    m4_cbore = (
        cq.Workplane("XY")
        .workplane(offset=cfg.PURGE_BASE_TOP_Z - 2.0)
        .pushPoints(m4_pts)
        .circle(cfg.M4_HEAD_DIA / 2.0)
        .extrude(4.0)
    )
    body = body.cut(m4_thru).cut(m4_cbore)

    # E. Compression Spring Pocket (Ø8.5 mm x 2.5 mm deep) on Stepped Right Deck at X = +27.5 mm
    spring_pocket = (
        cq.Workplane("XY")
        .workplane(offset=cfg.PURGE_SPRING_DECK_Z - 2.5)
        .center(cfg.SEESAW_SPRING_X, 0.0)
        .circle(cfg.SEESAW_SPRING_DIA / 2.0)
        .extrude(4.0)
    )
    body = body.cut(spring_pocket)

    # F. Fulcrum M3 Pivot Pin Holes (Ø3.2 mm along Y through both clevis ears)
    pin_hole = (
        cq.Workplane("XZ")
        .workplane(offset=15.0)
        .center(cfg.SEESAW_FULCRUM_X, cfg.SEESAW_FULCRUM_Z)
        .circle(cfg.M3_PIN_CLEAR_DIA / 2.0)
        .extrude(-30.0)
    )
    body = body.cut(pin_hole)

    return body


def build_seesaw_purge_lever() -> cq.Workplane:
    """
    Builds 03B_Seesaw_Purge_Lever in closed assembly position (X=0 maps to PURGE_VALVE_X = 702.0 mm).
    Flat continuous top face at Z = SEESAW_PAD_TOP_Z (30.5 mm) for 100% support-free inverted printing!
    """
    z_top = cfg.SEESAW_PAD_TOP_Z     # 30.5 mm (flat print-bed face when flipped upside-down!)
    z_pad_bot = cfg.SEESAW_PAD_BOT_Z  # 22.0 mm
    z_arm_bot = cfg.SEESAW_ARM_BOT_Z  # 25.0 mm

    # 1. Left Sealing Head (30 x 30 mm centered at X = 0, Y = 0, Z = 22.0..30.5 mm)
    sealing_head = (
        cq.Workplane("XY")
        .workplane(offset=z_pad_bot)
        .rect(30.0, 30.0)
        .extrude(z_top - z_pad_bot)
        .edges("|Z")
        .fillet(2.5)
    )

    # 2. Central Rocker Spine passing cleanly through Clevis Gap (Y = -7.2..+7.2 -> 14.4 mm wide!)
    #    Spans X = +12.0 to +28.0 mm, Z = 25.0..30.5 mm
    hub_w_y = cfg.SEESAW_CLEVIS_GAP_Y - 0.6  # 14.4 mm (0.3 mm clearance per side)
    spine = (
        cq.Workplane("XY")
        .workplane(offset=z_arm_bot)
        .center(20.0, 0.0)
        .rect(16.0, hub_w_y)
        .extrude(z_top - z_arm_bot)
    )

    # Cylindrical Fulcrum Boss around M3 Pin (X = 18.0, Z = 27.5, R = 3.8 mm, width 14.4 mm along Y)
    fulcrum_hub = (
        cq.Workplane("XZ")
        .workplane(offset=hub_w_y / 2.0)
        .center(cfg.SEESAW_FULCRUM_X, cfg.SEESAW_FULCRUM_Z)
        .circle(3.8)
        .extrude(-hub_w_y)
    )
    # Trim top of fulcrum hub flush with Z = z_top (30.5 mm) so top stays 100% coplanar for bed printing!
    top_trim = (
        cq.Workplane("XY")
        .workplane(offset=z_top)
        .center(cfg.SEESAW_FULCRUM_X, 0.0)
        .rect(20.0, 20.0)
        .extrude(5.0)
    )
    fulcrum_hub = fulcrum_hub.cut(top_trim)

    # 3. Ergonomic Wide Thumb-Press Paddle on Right End (X = +24.5..+41.5 mm, Y = -11..+11 mm, Z = 25.0..30.5)
    #    Clears fulcrum clevis ears (X_max = 23.5 mm) by 1.0 mm & RH grip (global 745.6 mm) by 2.1 mm!
    pad_x0 = 24.5
    pad_len = cfg.SEESAW_THUMB_X_MAX - pad_x0  # 17.0 mm
    thumb_pad = (
        cq.Workplane("XY")
        .workplane(offset=z_arm_bot)
        .center(pad_x0 + pad_len / 2.0, 0.0)
        .rect(pad_len, 22.0)
        .extrude(z_top - z_arm_bot)
        .edges("|Z")
        .fillet(4.0)
    )

    # 4. Downward Compression-Spring Locator Boss under Thumb Pad (X = +27.5, Y = 0, Z = 22.5..25.0 mm)
    spring_boss = (
        cq.Workplane("XY")
        .workplane(offset=z_arm_bot - 2.5)
        .center(cfg.SEESAW_SPRING_X, 0.0)
        .circle(5.5 / 2.0)
        .extrude(3.0)
    )

    lever = sealing_head.union(spine).union(fulcrum_hub).union(thumb_pad).union(spring_boss)

    # ---------------- SUBTRACTIVE CUTS ----------------

    # A. 25.0 x 25.0 x 2.0 mm Bottom Recess for 3.0 mm Soft Silicone/EPDM Foam Pad (Z = 22.0..24.0 mm)
    foam_recess = (
        cq.Workplane("XY")
        .workplane(offset=z_pad_bot - 0.5)
        .rect(cfg.FLAPPER_RECESS_W, cfg.FLAPPER_RECESS_W)
        .extrude(cfg.FLAPPER_RECESS_D + 0.5)
    )
    lever = lever.cut(foam_recess)

    # B. M3 Free-Pivot Hole through Fulcrum Hub (Ø3.35 mm along Y)
    pivot_hole = (
        cq.Workplane("XZ")
        .workplane(offset=hub_w_y / 2.0 + 2.0)
        .center(cfg.SEESAW_FULCRUM_X, cfg.SEESAW_FULCRUM_Z)
        .circle(cfg.M3_HINGE_FREE_DIA / 2.0)
        .extrude(-(hub_w_y + 4.0))
    )
    lever = lever.cut(pivot_hole)

    return lever


def orient_base_for_print(part: cq.Workplane) -> cq.Workplane:
    """Orients 03A_Seesaw_Valve_Base flat on its +Y rear face (Z = 0, support-free)."""
    rotated = part.rotate((0, 0, 0), (1, 0, 0), -90.0)
    verts, _ = rotated.val().tessellate(0.1, 0.15)
    zmin = min(v.z for v in verts)
    return rotated.translate((0.0, 0.0, -zmin))


def orient_lever_for_print(part: cq.Workplane) -> cq.Workplane:
    """
    Orients 03B_Seesaw_Purge_Lever UPSIDE-DOWN on its continuous flat top face (Z = 30.5 -> Z = 0).
    Foam recess & spring boss face straight UP -> 100% support-free!
    """
    flipped = part.rotate((0, 0, 0), (1, 0, 0), 180.0)
    return flipped.translate((0.0, 0.0, cfg.SEESAW_PAD_TOP_Z))
