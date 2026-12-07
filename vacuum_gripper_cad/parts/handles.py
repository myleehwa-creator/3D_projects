"""
Part 04: Ergonomic Operator Handles LH & RH (Material: PETG / ABS) — Rev 2.0

Now ultra-clean, sleek, and lightweight since the dedicated Seesaw Push-to-Open Purge Valve
sits independently right beside the RH grip (zero external guide brackets needed!):
  - Positioned at X = 609.6 ± 150.0 mm (LH at 459.6 mm, RH at 759.6 mm).
  - Split-clamp saddle clamping over the 25.4 x 25.4 mm tube with PRINT_CLEARANCE (0.25 mm),
    tightened with two M4 bolts + captive M4 hex nut traps.
  - Lower pinch jaw is offset to the outward half of each saddle so it cleanly clears the adjacent
    Ø20 mm suction cups at X = 470.85 mm (LH) and X = 748.35 mm (RH) with >2.7 mm radial margin.
  - Contoured ergonomic vertical grip: nominal Ø28.0 mm, height 110.0 mm (Z = 18..128 mm) with
    palm swell and flat top pommel for 100% support-free inverted 3D printing!
"""

import cadquery as cq
import config as cfg


def _build_base_handle(side: str) -> cq.Workplane:
    if side not in ("LH", "RH"):
        raise ValueError("side must be 'LH' or 'RH'")

    out_sign = -1.0 if side == "LH" else +1.0
    saddle_w_y = 2.0 * cfg.SADDLE_OUTER_Y  # 34.9 mm
    saddle_len_x = cfg.HANDLE_CLAMP_LEN_X  # 40.0 mm
    saddle_top_z = cfg.HANDLE_SADDLE_TOP_Z  # 18.0 mm
    tube_bot_z = -cfg.TUBE_HALF            # -12.7 mm
    pinch_bot_z = -24.5

    # 1. Main Upper/Side Saddle Block
    saddle = (
        cq.Workplane("XY")
        .workplane(offset=tube_bot_z)
        .rect(saddle_len_x, saddle_w_y)
        .extrude(saddle_top_z - tube_bot_z)
    )

    # 2. Outward-Offset Lower Split-Clamp Pinch Jaw (clears adjacent Ø20 mm suction cup!)
    jaw_len_x = 18.5
    jaw_center_x = out_sign * (saddle_len_x / 2.0 - jaw_len_x / 2.0)
    pinch_jaw = (
        cq.Workplane("XY")
        .workplane(offset=pinch_bot_z)
        .center(jaw_center_x, 0.0)
        .rect(jaw_len_x, saddle_w_y)
        .extrude(tube_bot_z - pinch_bot_z + 1.0)
    )

    # 3. Contoured Ergonomic Vertical Grip (Revolved profile -> exact flat top at Z = 128.0 mm!)
    grip_top_z = saddle_top_z + cfg.HANDLE_GRIP_HEIGHT  # 128.0 mm
    pts = [
        (0.0,   saddle_top_z - 1.0),
        (12.75, saddle_top_z - 1.0),
        (12.75, 18.0),
        (13.8,  34.0),
        (14.6,  56.0),
        (cfg.HANDLE_GRIP_DIA / 2.0, 75.0),
        (13.25, 100.0),
        (15.5,  118.0),
        (14.5,  grip_top_z),
        (0.0,   grip_top_z),
    ]
    wp = cq.Workplane("XZ").moveTo(*pts[0])
    for rx, rz in pts[1:]:
        wp = wp.lineTo(rx, rz)
    grip = wp.close().revolve(360.0, (0, 0, 0), (0, 1, 0))

    handle = saddle.union(pinch_jaw).union(grip)

    # ---------------- SUBTRACTIVE CUTS ----------------

    # A. Tube Saddle Bore Cutout (25.90 x 25.90 mm -> 0.25 mm clearance all 4 sides)
    bore_w = cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE
    tube_bore = (
        cq.Workplane("YZ")
        .workplane(offset=-(saddle_len_x / 2.0 + 2.0))
        .rect(bore_w, bore_w)
        .extrude(saddle_len_x + 4.0)
    )
    handle = handle.cut(tube_bore)

    # B. Lower Flex-Split Clamping Slot (2.0 mm wide along Y = -1..+1)
    split_slot = (
        cq.Workplane("XY")
        .workplane(offset=pinch_bot_z - 1.0)
        .center(jaw_center_x, 0.0)
        .rect(jaw_len_x + 4.0, 2.0)
        .extrude(tube_bot_z - pinch_bot_z + 2.5)
    )
    handle = handle.cut(split_slot)

    # C. Two Horizontal M4 Clamping Bolts + Counterbores (-Y) + Captive Hex Nut Pockets (+Y)
    bolt_z = -19.0
    bolt_pts = [(out_sign * 6.0, bolt_z), (out_sign * 15.2, bolt_z)]

    m4_thru = (
        cq.Workplane("XZ")
        .workplane(offset=-(cfg.SADDLE_OUTER_Y + 2.0))
        .pushPoints(bolt_pts)
        .circle(cfg.M4_CLEAR_DIA / 2.0)
        .extrude(saddle_w_y + 4.0)
    )
    m4_cbore = (
        cq.Workplane("XZ")
        .workplane(offset=cfg.SADDLE_OUTER_Y - 4.0)
        .pushPoints(bolt_pts)
        .circle(cfg.M4_HEAD_DIA / 2.0)
        .extrude(6.0)
    )
    hex_circum_dia = cfg.M4_NUT_AF / 0.8660254
    m4_nuts = (
        cq.Workplane("XZ")
        .workplane(offset=-(cfg.SADDLE_OUTER_Y + 2.0))
        .pushPoints(bolt_pts)
        .polygon(6, hex_circum_dia)
        .extrude(cfg.M4_NUT_THK + 2.0)
    )

    handle = handle.cut(m4_thru).cut(m4_cbore).cut(m4_nuts)
    return handle


def build_handle_lh() -> cq.Workplane:
    return _build_base_handle("LH")


def build_handle_rh() -> cq.Workplane:
    return _build_base_handle("RH")


def orient_for_print(part: cq.Workplane) -> cq.Workplane:
    """Orients handles UPSIDE-DOWN with flat Ø29 mm top pommel on Z = 0 (100% support-free!)."""
    flipped = part.rotate((0, 0, 0), (1, 0, 0), 180.0)
    return flipped.translate((0.0, 0.0, cfg.HANDLE_SADDLE_TOP_Z + cfg.HANDLE_GRIP_HEIGHT))
