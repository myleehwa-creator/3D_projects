"""
Part 01: Center Manifold Body (Material: PETG / ABS)

Features:
  - Saddle housing clamping over the 25.4 x 25.4 mm tube (L = 80 mm) with PRINT_CLEARANCE (0.25 mm).
  - 2.0 mm deep bottom EPDM sealing gasket pocket around the 19 x 30 mm air slot.
  - Two M4 mounting flanges at X = ±25.0 mm (counterbored for M4 SHCS into tube top wall).
  - Internal Ø22.0 mm vertical plenum bore connecting tube slot to top pump docking socket.
  - Permanent Ø2.2 mm motor-cooling bleed hole drilled horizontally through rear upper neck wall.
  - Front-facing 22.0 x 22.0 mm (484 mm²) rectangular purge window with 1.5 mm raised sealing lip.
  - Integrated clevis ears (Ø3.2 mm M3 pivot pin holes) above the purge window + spring-anchor lug.
  - Flat rear face (Y = +17.45 mm) for support-free bed-flat 3D printing orientation.
"""

import cadquery as cq
import config as cfg


def build_center_manifold() -> cq.Workplane:
    """Builds 01_Center_Manifold_Body in assembly orientation centered at local X=0, Y=0, Z=tube_axis."""
    saddle_y_total = 2.0 * cfg.SADDLE_OUTER_Y  # 34.9 mm
    saddle_top_z = 19.0
    saddle_h = saddle_top_z - cfg.MANIFOLD_SADDLE_Z_BOT  # 27.0 mm

    # 1. Saddle Housing Block (L = 80 mm along X, Y = -17.45..+17.45, Z = -8.0..19.0)
    saddle = (
        cq.Workplane("XY")
        .workplane(offset=cfg.MANIFOLD_SADDLE_Z_BOT)
        .rect(cfg.MANIFOLD_LENGTH_X, saddle_y_total)
        .extrude(saddle_h)
    )

    # 2. Central Plenum Tower (X = -16.5..+16.5, Y = -17.45..+17.45, Z = 12.95..55.0)
    tower_base_z = cfg.TUBE_HALF + cfg.PRINT_CLEARANCE  # 12.95 mm
    tower_mid_z = 55.0
    tower = (
        cq.Workplane("XY")
        .workplane(offset=tower_base_z)
        .rect(cfg.MANIFOLD_TOWER_W_X, saddle_y_total)
        .extrude(tower_mid_z - tower_base_z)
    )

    # 3. Upper Cylindrical Docking Neck (Z = 52.0..72.0, OD = 33.0 mm) + Flat Rear Spine (Y = +17.45)
    #    The flat rear spine keeps the entire +Y back face coplanar for flat print-bed placement.
    neck_start_z = 52.0
    neck_h = cfg.MANIFOLD_TOP_Z - neck_start_z  # 20.0 mm
    upper_neck = (
        cq.Workplane("XY")
        .workplane(offset=neck_start_z)
        .circle(cfg.MANIFOLD_TOWER_W_X / 2.0)
        .extrude(neck_h)
    )
    rear_spine = (
        cq.Workplane("XY")
        .workplane(offset=neck_start_z)
        .center(0.0, cfg.SADDLE_OUTER_Y / 2.0)
        .rect(24.0, cfg.SADDLE_OUTER_Y)
        .extrude(neck_h)
    )

    # 4. Raised 1.5 mm Purge Window Sealing Lip on Front Face (-Y)
    #    Outer 24.0 x 24.0 mm, inner 22.0 x 22.0 mm (seats cleanly inside flapper's 25 x 25 mm foam pad)
    lip_outer_w = cfg.PURGE_OPENING + 2.0 * cfg.PURGE_LIP_WALL  # 24.0 mm
    sealing_lip = (
        cq.Workplane("XZ")
        .workplane(offset=cfg.SADDLE_OUTER_Y)  # XZ normal is -Y -> positive offset moves in -Y!
        .center(0.0, cfg.PURGE_CENTER_Z)
        .rect(lip_outer_w, lip_outer_w)
        .extrude(cfg.PURGE_LIP_HEIGHT)
    )

    # 5. Integrated Clevis Ears above Purge Window (M3 pivot at Y = -22.5, Z = 54.5)
    ear_x_centers = [
        -(cfg.CLEVIS_GAP_X / 2.0 + cfg.CLEVIS_EAR_THK / 2.0),
        +(cfg.CLEVIS_GAP_X / 2.0 + cfg.CLEVIS_EAR_THK / 2.0),
    ]
    ear_r = cfg.CLEVIS_EAR_RADIUS  # 4.0 mm
    ear_back_y = -14.0  # embedded solidly into tower wall
    ears = None
    for ex in ear_x_centers:
        # Rounded nose at (Y = CLEVIS_PIVOT_Y, Z = CLEVIS_PIVOT_Z) + rectangular arm back to tower
        ear_cyl = (
            cq.Workplane("YZ")
            .workplane(offset=ex - cfg.CLEVIS_EAR_THK / 2.0)
            .center(cfg.CLEVIS_PIVOT_Y, cfg.CLEVIS_PIVOT_Z)
            .circle(ear_r)
            .extrude(cfg.CLEVIS_EAR_THK)
        )
        arm_len_y = ear_back_y - cfg.CLEVIS_PIVOT_Y  # 8.5 mm
        ear_arm = (
            cq.Workplane("YZ")
            .workplane(offset=ex - cfg.CLEVIS_EAR_THK / 2.0)
            .center(cfg.CLEVIS_PIVOT_Y + arm_len_y / 2.0, cfg.CLEVIS_PIVOT_Z)
            .rect(arm_len_y, 2.0 * ear_r)
            .extrude(cfg.CLEVIS_EAR_THK)
        )
        ear_one = ear_cyl.union(ear_arm)
        ears = ear_one if ears is None else ears.union(ear_one)

    # 6. Return-Spring Anchor Lug above Clevis (X = 0, Z = 63.0, protruding in -Y)
    spring_lug = (
        cq.Workplane("YZ")
        .workplane(offset=-3.0)
        .center(-18.5, 63.0)
        .rect(9.0, 6.0)
        .extrude(6.0)
    )

    # Union all exterior solids cleanly before cutting internal passages
    body = (
        saddle
        .union(tower)
        .union(upper_neck)
        .union(rear_spine)
        .union(sealing_lip)
        .union(ears)
        .union(spring_lug)
    )

    # --------------------------------------------------------------------------
    # SUBTRACTIVE FEATURES (Clearances, Gasket Pocket, Air Plenum, Ports, Holes)
    # --------------------------------------------------------------------------

    # A. Tube Saddle Channel Cutout (25.4 + 2*0.25 = 25.90 mm wide, ceiling at Z = 12.95 mm)
    tube_cut_w = cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE
    tube_cut_top_z = cfg.TUBE_HALF + cfg.PRINT_CLEARANCE  # 12.95 mm
    tube_cut_bot_z = cfg.MANIFOLD_SADDLE_Z_BOT - 2.0
    tube_channel = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_bot_z)
        .rect(cfg.MANIFOLD_LENGTH_X + 4.0, tube_cut_w)
        .extrude(tube_cut_top_z - tube_cut_bot_z)
    )
    body = body.cut(tube_channel)

    # B. Bottom EPDM Sealing Gasket Pocket (2.0 mm deep into saddle ceiling, 36 x 23 mm rounded)
    gasket_pocket = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_top_z - 0.5)
        .rect(cfg.MANIFOLD_GASKET_X, cfg.MANIFOLD_GASKET_Y)
        .extrude(cfg.MANIFOLD_GASKET_POCKET_D + 0.5)
        .edges("|Z")
        .fillet(4.0)
    )
    body = body.cut(gasket_pocket)

    # C. Lower Plenum Slot Transition (matches tube 30 x 19 mm slot cleanly up into Ø22 mm bore)
    slot_transition = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_top_z - 0.5)
        .slot2D(cfg.TOP_SLOT_LEN_X, cfg.TOP_SLOT_WID_Y, angle=0.0)
        .extrude(8.0)
    )
    body = body.cut(slot_transition)

    # D. Internal Vertical Plenum Bore (Ø22.0 mm from saddle ceiling through top)
    plenum_bore = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_top_z - 0.5)
        .circle(cfg.MANIFOLD_PLENUM_ID / 2.0)
        .extrude(cfg.MANIFOLD_TOP_Z - tube_cut_top_z + 2.0)
    )
    body = body.cut(plenum_bore)

    # E. Top TPU Docking Socket Bore (Ø24.5 mm, depth 16.0 mm: Z = 56.0..72.0 mm)
    socket_bot_z = cfg.MANIFOLD_TOP_Z - cfg.MANIFOLD_SOCKET_DEPTH  # 56.0 mm
    socket_bore = (
        cq.Workplane("XY")
        .workplane(offset=socket_bot_z)
        .circle(cfg.MANIFOLD_SOCKET_ID / 2.0)
        .extrude(cfg.MANIFOLD_SOCKET_DEPTH + 2.0)
    )
    body = body.cut(socket_bore)

    # F. Front-Facing 22.0 x 22.0 mm (484 mm²) Rectangular Purge Window into Plenum
    purge_cut = (
        cq.Workplane("XZ")
        .workplane(offset=0.0)  # Starts at Y = 0 (plenum center) and cuts in -Y through lip
        .center(0.0, cfg.PURGE_CENTER_Z)
        .rect(cfg.PURGE_OPENING, cfg.PURGE_OPENING)
        .extrude(cfg.SADDLE_OUTER_Y + cfg.PURGE_LIP_HEIGHT + 3.0)
    )
    body = body.cut(purge_cut)

    # G. Permanent Ø2.2 mm Motor-Cooling Bleed Hole (Rear +Y upper neck at Z = 52.5 mm)
    #    Drilled horizontally from Y = 0 out through rear face (+Y) so it cannot be blocked.
    bleed_hole = (
        cq.Workplane("XZ")
        .workplane(offset=0.0)
        .center(0.0, cfg.MANIFOLD_BLEED_Z)
        .circle(cfg.MANIFOLD_BLEED_DIA / 2.0)
        .extrude(-(cfg.SADDLE_OUTER_Y + 3.0))  # negative XZ normal = +Y direction
    )
    body = body.cut(bleed_hole)

    # H. Two M4 Mounting Holes + Counterbores on Flanges at X = ±25.0 mm, Y = 0
    m4_pts = [(-cfg.MANIFOLD_MOUNT_OFFSET_X, 0.0), (+cfg.MANIFOLD_MOUNT_OFFSET_X, 0.0)]
    m4_thru = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_top_z - 0.5)
        .pushPoints(m4_pts)
        .circle(cfg.M4_CLEAR_DIA / 2.0)
        .extrude(saddle_top_z - tube_cut_top_z + 2.0)
    )
    m4_cbore = (
        cq.Workplane("XY")
        .workplane(offset=saddle_top_z - 2.0)
        .pushPoints(m4_pts)
        .circle(cfg.M4_HEAD_DIA / 2.0)
        .extrude(4.0)
    )
    body = body.cut(m4_thru).cut(m4_cbore)

    # I. Clevis Pivot Pin Holes (Ø3.2 mm for M3 pin along X at Y = -22.5, Z = 54.5)
    clevis_pin_hole = (
        cq.Workplane("YZ")
        .workplane(offset=-20.0)
        .center(cfg.CLEVIS_PIVOT_Y, cfg.CLEVIS_PIVOT_Z)
        .circle(cfg.M3_PIN_CLEAR_DIA / 2.0)
        .extrude(40.0)
    )
    body = body.cut(clevis_pin_hole)

    # J. Spring-Anchor Lug Hole (Ø2.5 mm along X at Y = -20.0, Z = 63.0)
    spring_hole = (
        cq.Workplane("YZ")
        .workplane(offset=-5.0)
        .center(-20.0, 63.0)
        .circle(1.25)
        .extrude(10.0)
    )
    body = body.cut(spring_hole)

    return body


def orient_for_print(part: cq.Workplane) -> cq.Workplane:
    """
    Orients 01_Center_Manifold_Body flat on its coplanar +Y rear face (Z = 0 on print bed).
    Result: Front purge sealing lip & clevis ears point straight UP (+Z) with zero overhangs!
    """
    rotated = part.rotate((0, 0, 0), (1, 0, 0), -90.0)
    bb = rotated.val().BoundingBox()
    return rotated.translate((0.0, 0.0, -bb.zmin))
