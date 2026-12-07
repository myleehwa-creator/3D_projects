"""
Reference Non-Printed Hardware Geometry for Assembly Verification (STEP & Collision Check):
  1. 1" x 1" x 4 ft 6061 Aluminum Square Tube (McMaster 6546K158) with top air slot,
     M4 mounting holes, and 12 bottom cup ports.
  2. 12x Simplified Ø20 mm Bellows Suction Cup placeholders.
  3. ETENWOLF AIR 3 Pump Dummy docked vertically at center (X = 609.6 mm).
"""

import cadquery as cq
import config as cfg


def build_aluminum_tube() -> cq.Workplane:
    """
    Builds the 25.4 x 25.4 x 1219.2 mm 6061 Aluminum square tube in global assembly coordinates:
      X: 0.0 to 1219.2 mm
      Y: -12.7 to +12.7 mm
      Z: -12.7 to +12.7 mm
    """
    # Extrude hollow rounded-square cross section along +X
    outer = (
        cq.Workplane("YZ")
        .rect(cfg.TUBE_OD, cfg.TUBE_OD)
        .extrude(cfg.TUBE_LENGTH)
        .edges("|X")
        .fillet(cfg.TUBE_OUTER_RADIUS)
    )
    inner = (
        cq.Workplane("YZ")
        .rect(cfg.TUBE_INNER_BORE, cfg.TUBE_INNER_BORE)
        .extrude(cfg.TUBE_LENGTH)
        .edges("|X")
        .fillet(cfg.TUBE_INNER_RADIUS)
    )
    tube = outer.cut(inner)

    # Top face center (X = 609.6 mm): SINGLE Ø19.0 mm (3/4") circular step-drill hole for direct TPU pump grommet!
    # Zero slot milling & zero center M4 tap holes required!
    pump_hole_cut = (
        cq.Workplane("XY")
        .workplane(offset=cfg.TUBE_HALF + 1.0)
        .center(cfg.X_CENTER, 0.0)
        .circle(cfg.PUMP_TUBE_HOLE_DIA / 2.0)
        .extrude(-(cfg.TUBE_WALL + 2.0))
    )
    tube = tube.cut(pump_hole_cut)

    # Two M4 tapped mounting holes on top face ONLY for the Separated Seesaw Purge Valve Base
    m4_pts = [
        (cfg.PURGE_VALVE_X + cfg.PURGE_MOUNT_X_LOCAL, 0.0),
        (cfg.PURGE_VALVE_X + cfg.PURGE_MOUNT_X_RIGHT, 0.0),
    ]
    top_m4_cuts = (
        cq.Workplane("XY")
        .workplane(offset=cfg.TUBE_HALF + 1.0)
        .pushPoints(m4_pts)
        .circle(cfg.M4_TAP_DIA / 2.0)
        .extrude(-(cfg.TUBE_WALL + 2.0))
    )
    tube = tube.cut(top_m4_cuts)

    # Separated Top Purge/Bleed Port at X = PURGE_VALVE_X (702.0 mm, right beside RH Handle!)
    # 22.0 x 19.0 mm rounded opening directly into the aluminum plenum tube
    purge_port_cut = (
        cq.Workplane("XY")
        .workplane(offset=cfg.TUBE_HALF + 1.0)
        .center(cfg.PURGE_VALVE_X, 0.0)
        .rect(cfg.PURGE_TUBE_PORT_X, cfg.PURGE_TUBE_PORT_Y)
        .extrude(-(cfg.TUBE_WALL + 2.0))
        .edges("|Z")
        .fillet(4.0)
    )
    tube = tube.cut(purge_port_cut)

    # Bottom face: 12 tapped ports along centerline (G1/8 or M5 per CUP_THREAD)
    port_dia = cfg.CUP_THREAD_SPECS[cfg.CUP_THREAD]["tap_dia"]
    cup_pts = [(x, 0.0) for x in cfg.CUP_X_POSITIONS]
    bottom_port_cuts = (
        cq.Workplane("XY")
        .workplane(offset=-cfg.TUBE_HALF - 1.0)
        .pushPoints(cup_pts)
        .circle(port_dia / 2.0)
        .extrude(cfg.TUBE_WALL + 2.0)
    )
    tube = tube.cut(bottom_port_cuts)

    return tube


def build_single_suction_cup() -> cq.Workplane:
    """
    McMaster-Carr 5427A642 Suction Cup (https://www.mcmaster.com/5427A642/).
    If the user downloads '5427A642.STEP' from McMaster-Carr into the project folder,
    it is imported automatically. Otherwise, builds a clean parametric Ø20 mm 2-convolution
    bellows suction cup placeholder with G1/8 or M5 fitting stem.
    Local origin sits at the tube bottom face (Z = 0), extending downward to Z = -CUP_TOTAL_HEIGHT.
    """
    step_candidates = [
        cfg.PROJECT_DIR / f"{cfg.CUP_MCMASTER_PN}.STEP",
        cfg.PROJECT_DIR / f"{cfg.CUP_MCMASTER_PN}.step",
    ]
    for step_path in step_candidates:
        if step_path.exists():
            imported = cq.importers.importStep(str(step_path))
            bb = imported.val().BoundingBox()
            # Align top of cup fitting flush with Z = 0, centered on X = 0, Y = 0
            cx = (bb.xmin + bb.xmax) / 2.0
            cy = (bb.ymin + bb.ymax) / 2.0
            return imported.translate((-cx, -cy, -bb.zmax))

    spec = cfg.CUP_THREAD_SPECS[cfg.CUP_THREAD]
    stem_r = spec["stem_od"] / 2.0
    hex_r = spec["hex_af"] / 2.0 / 0.8660254  # circumradius of hex nut
    h_tot = cfg.CUP_TOTAL_HEIGHT

    # Fitting hex flange + cylindrical neck (Z = 0 down to -7.5 mm)
    hex_nut = (
        cq.Workplane("XY")
        .polygon(6, 2.0 * hex_r)
        .extrude(-4.0)
    )
    stem = (
        cq.Workplane("XY")
        .workplane(offset=-4.0)
        .circle(stem_r * 0.85)
        .extrude(-3.5)
    )

    # 2-convolution Ø20 mm bellows profile revolved around Z-axis (Z = -7.5 to -h_tot)
    r_neck = 5.0
    r_peak1 = 8.5
    r_valley = 6.2
    r_lip = cfg.CUP_BELLOWS_OD / 2.0  # 10.0 mm
    r_in = 3.2

    bellows = (
        cq.Workplane("XZ")
        .moveTo(r_in, -7.5)
        .lineTo(r_neck, -7.5)
        .lineTo(r_peak1, -11.0)
        .lineTo(r_valley, -14.5)
        .lineTo(r_peak1 + 0.8, -18.0)
        .lineTo(r_lip, -h_tot)
        .lineTo(r_lip - 1.6, -h_tot)
        .lineTo(r_valley - 1.2, -17.5)
        .lineTo(r_in, -11.0)
        .close()
        .revolve(360, (0, 0, 0), (0, 1, 0))
    )

    cup = hex_nut.union(stem).union(bellows)
    return cup


def build_suction_cup_array() -> cq.Compound:
    """Places 12 simplified Ø20 mm suction cups along the tube bottom face."""
    base_cup = build_single_suction_cup().val()
    cups = [
        base_cup.moved(cq.Location(cq.Vector(x, 0.0, -cfg.TUBE_HALF)))
        for x in cfg.CUP_X_POSITIONS
    ]
    return cq.Compound.makeCompound(cups)


def build_pump_dummy() -> cq.Workplane:
    """
    ETENWOLF AIR 3 Pump Dummy in local coordinates:
      Bottom of main housing sits at Z = 0, body extends Z = 0..48.0 mm (62 x 48 x 48 mm).
      Bottom Deflation suction nozzle extends downward Z = 0..-14.0 mm (OD = 17.5 mm).
      Top Inflation exhaust port extends upward Z = 48.0..58.0 mm (pointing away from solar cells).
    """
    bx, by, bz = cfg.PUMP_BODY

    body = (
        cq.Workplane("XY")
        .rect(bx, by)
        .extrude(bz)
        .edges("|Z")
        .fillet(4.0)
    )

    # Bottom deflation suction nozzle (docked into TPU sleeve)
    deflation_nozzle = (
        cq.Workplane("XY")
        .circle(cfg.PUMP_NOZZLE_OD / 2.0)
        .extrude(-cfg.PUMP_NOZZLE_LEN)
    )

    # Top inflation exhaust port pointing straight up (+Z) away from solar cells
    inflation_port = (
        cq.Workplane("XY")
        .workplane(offset=bz)
        .circle(cfg.PUMP_NOZZLE_OD / 2.0)
        .extrude(10.0)
    )

    pump = body.union(deflation_nozzle).union(inflation_port)

    # Hollow out the nozzle air passages slightly for visual realism
    bore_bot = (
        cq.Workplane("XY")
        .workplane(offset=-cfg.PUMP_NOZZLE_LEN - 0.5)
        .circle(cfg.PUMP_NOZZLE_ID / 2.0)
        .extrude(cfg.PUMP_NOZZLE_LEN + 2.0)
    )
    bore_top = (
        cq.Workplane("XY")
        .workplane(offset=bz - 2.0)
        .circle(cfg.PUMP_NOZZLE_ID / 2.0)
        .extrude(12.5)
    )
    # Physical tactile power button boss on front (-Y) face (facing operator)
    btn = (
        cq.Workplane("XZ")
        .workplane(offset=by / 2.0)
        .center(0.0, bz * 0.5)
        .circle(5.5)
        .extrude(2.5)
    )
    pump = pump.union(btn)
    return pump
