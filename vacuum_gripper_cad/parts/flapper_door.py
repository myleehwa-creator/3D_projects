"""
Part 03: Purge Flapper Door (Material: PETG / ABS)

Features:
  - Hinged flapper door rotating on the manifold's M3 pivot pin (Y = -22.5, Z = 54.5 mm).
  - 25.0 x 25.0 x 2.0 mm inner recess to glue a 3.0 mm soft silicone/EPDM foam pad sealing
    against the manifold's 22 x 22 mm raised lip.
  - Return-spring hook tab aligned with the manifold's upper spring-anchor lug.
  - Ergonomic lever arm rising above the pivot (+Z) and extending in +X toward 04_Operator_Handle_RH:
    Pushing the thumb paddle forward (+Y) by just ~5.5 mm swings the flapper door open >22° (-Y),
    cracking the 484 mm² purge window wide open to drop vacuum below 0.1 kPa in <0.1 s.
  - Completely flat outer face (Y = -25.45 mm) for support-free, maximum-strength bed-flat printing.
"""

import cadquery as cq
import config as cfg


def build_purge_flapper_door() -> cq.Workplane:
    """Builds 03_Purge_Flapper_Door in assembly coordinates (closed state at X_local = 0)."""
    y_outer = cfg.FLAPPER_OUTER_FACE_Y   # -25.45 mm (flat back face, print bed face!)
    y_inner = cfg.FLAPPER_INNER_FACE_Y   # -19.95 mm (inner sealing rim face)
    plate_thk = y_inner - y_outer        # 5.50 mm

    # 1. Main Flapper Plate (30 x 30 mm centered at X = 0, Z = PURGE_CENTER_Z = 35.0 mm)
    #    XZ plane normal is -Y -> offset = -y_inner places sketch at Y = y_inner, extruding +plate_thk in -Y!
    plate = (
        cq.Workplane("XZ")
        .workplane(offset=-y_inner)
        .center(0.0, cfg.PURGE_CENTER_Z)
        .rect(cfg.FLAPPER_PLATE_W, cfg.FLAPPER_PLATE_H)
        .extrude(plate_thk)
    )

    # 2. Hinge Knuckle centered at (Y = CLEVIS_PIVOT_Y = -22.5, Z = CLEVIS_PIVOT_Z = 54.5)
    #    Width = 18.4 mm (0.3 mm clearance per side inside 19.0 mm clevis gap)
    knuckle_w = cfg.CLEVIS_GAP_X - 0.6  # 18.4 mm
    knuckle_r = 3.8                     # clears manifold front wall (-17.45) by >1.2 mm!
    knuckle_cyl = (
        cq.Workplane("YZ")
        .workplane(offset=-knuckle_w / 2.0)
        .center(cfg.CLEVIS_PIVOT_Y, cfg.CLEVIS_PIVOT_Z)
        .circle(knuckle_r)
        .extrude(knuckle_w)
    )
    # Bridge connecting door top (Z = 48.0) up to hinge knuckle (Z = 54.5)
    bridge_h = cfg.CLEVIS_PIVOT_Z - 48.0
    knuckle_bridge = (
        cq.Workplane("XZ")
        .workplane(offset=-y_inner)
        .center(0.0, 48.0 + bridge_h / 2.0)
        .rect(knuckle_w, bridge_h)
        .extrude(plate_thk)
    )

    # 3. Ergonomic Lever Arm (all coplanar with flat outer face Y = y_outer for bed-flat printing!)
    #    Clears right clevis ear (ends at X = +13.5 mm) by rising at X = +15.0..+22.0 mm,
    #    then extends horizontally in +X at Z = FLAPPER_LEVER_Z (68.5 mm) to thumb paddle at X = 124 mm.
    arm_thk = 4.5  # Y = -25.45 to -20.95 mm (flush with y_outer)
    arm_y_start = y_outer + arm_thk  # -20.95 mm

    # Vertical riser from right side of flapper door (X = +15..+22, Z = 36..71.5)
    riser_pts = [
        (13.5, 36.0),
        (15.5, 36.0),
        (22.0, 44.0),
        (22.0, cfg.FLAPPER_LEVER_Z + 3.0),
        (15.5, cfg.FLAPPER_LEVER_Z + 3.0),
        (15.5, 48.0),
        (13.5, 48.0),
    ]
    wp_riser = cq.Workplane("XZ").workplane(offset=-arm_y_start).moveTo(*riser_pts[0])
    for px, pz in riser_pts[1:]:
        wp_riser = wp_riser.lineTo(px, pz)
    riser = wp_riser.close().extrude(arm_thk)

    # Horizontal reach bar from X = 18.0 to X = 144.0 at Z = FLAPPER_LEVER_Z (height 6.0 mm)
    # Passes cleanly through RH handle's U-guide slot at X_local = 115..126 mm (X_global = 724.6..735.6 mm)
    bar_len = cfg.FLAPPER_LEVER_REACH_X - 18.0
    reach_bar = (
        cq.Workplane("XZ")
        .workplane(offset=-arm_y_start)
        .center(18.0 + bar_len / 2.0, cfg.FLAPPER_LEVER_Z)
        .rect(bar_len, 6.0)
        .extrude(arm_thk)
    )

    # Ergonomic Thumb Paddle right in front of RH handle grip (X = 139..157 mm -> X_global = 748.6..766.6 mm)
    # Clears RH guide rails (ending at X_global = 735.6 mm) by >3 mm and sits 7 mm proud of the Ø28 mm grip!
    paddle = (
        cq.Workplane("XZ")
        .workplane(offset=-arm_y_start)
        .center(cfg.FLAPPER_LEVER_REACH_X, cfg.FLAPPER_LEVER_Z)
        .rect(18.0, 16.0)
        .extrude(arm_thk)
        .edges("|Y")
        .fillet(4.0)
    )

    # 4. Return-Spring Hook Tab on Door Plate (X = 0, Z = 43.0..49.0, flush on outer face or inner)
    #    Positioned on left side of door (X = -15.0..-21.0, Z = 43.0..49.0) coplanar with y_outer
    #    so outer face stays 100% flat on the print bed!
    spring_tab = (
        cq.Workplane("XZ")
        .workplane(offset=-arm_y_start)
        .center(-17.5, 46.0)
        .rect(7.0, 6.0)
        .extrude(arm_thk)
    )

    door = (
        plate
        .union(knuckle_cyl)
        .union(knuckle_bridge)
        .union(riser)
        .union(reach_bar)
        .union(paddle)
        .union(spring_tab)
    )

    # --------------------------------------------------------------------------
    # SUBTRACTIVE FEATURES (Foam Pad Recess, M3 Pivot Hole, Linkage & Spring Holes)
    # --------------------------------------------------------------------------

    # A. 25.0 x 25.0 x 2.0 mm Inner Foam Recess on +Y face (for 3.0 mm soft silicone/EPDM pad)
    foam_recess = (
        cq.Workplane("XZ")
        .workplane(offset=-(y_inner + 0.5))
        .center(0.0, cfg.PURGE_CENTER_Z)
        .rect(cfg.FLAPPER_RECESS_W, cfg.FLAPPER_RECESS_W)
        .extrude(cfg.FLAPPER_RECESS_D + 0.5)
    )
    door = door.cut(foam_recess)

    # B. M3 Free-Pivot Hole through Hinge Knuckle (Ø3.35 mm along X)
    pivot_hole = (
        cq.Workplane("YZ")
        .workplane(offset=-(knuckle_w / 2.0 + 2.0))
        .center(cfg.CLEVIS_PIVOT_Y, cfg.CLEVIS_PIVOT_Z)
        .circle(cfg.M3_HINGE_FREE_DIA / 2.0)
        .extrude(knuckle_w + 4.0)
    )
    door = door.cut(pivot_hole)

    # C. Spring-Hook Hole (Ø2.5 mm along Y in left spring tab)
    spring_hole = (
        cq.Workplane("XZ")
        .workplane(offset=-(arm_y_start + 1.0))
        .center(-18.5, 46.0)
        .circle(1.25)
        .extrude(arm_thk + 2.0)
    )
    door = door.cut(spring_hole)

    # D. Optional M3 Pushrod Clevis Hole in Lever Arm (Ø3.2 mm along Y at X = +45.0, Z = 68.5)
    pushrod_hole = (
        cq.Workplane("XZ")
        .workplane(offset=-(arm_y_start + 1.0))
        .center(45.0, cfg.FLAPPER_LEVER_Z)
        .circle(cfg.M3_PIN_CLEAR_DIA / 2.0)
        .extrude(arm_thk + 2.0)
    )
    door = door.cut(pushrod_hole)

    return door


def orient_for_print(part: cq.Workplane) -> cq.Workplane:
    """
    Orients 03_Purge_Flapper_Door flat on its coplanar outer face (Y = -25.45 mm -> Z = 0).
    Result: Foam recess faces UP, lever arm prints flat along X for max bending strength, zero supports!
    """
    rotated = part.rotate((0, 0, 0), (1, 0, 0), 90.0)
    bb = rotated.val().BoundingBox()
    return rotated.translate((0.0, 0.0, -bb.zmin))
