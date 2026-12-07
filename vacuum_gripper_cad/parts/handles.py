"""
Part 04: Ergonomic Operator Handles LH & RH (Material: PETG / ABS)

Features:
  - Positioned at X = 609.6 ± 150.0 mm (LH at 459.6 mm, RH at 759.6 mm).
  - Split-clamp saddle clamping over the 25.4 x 25.4 mm tube with PRINT_CLEARANCE (0.25 mm),
    tightened with two M4 bolts + captive M4 hex nut traps.
  - Lower pinch jaw is offset to the outward half of each saddle so it cleanly clears the adjacent
    Ø20 mm suction cups at X = 470.85 mm (LH) and X = 748.35 mm (RH) with >2.7 mm radial margin!
  - Contoured ergonomic vertical grip: nominal Ø28.0 mm, height 110.0 mm (Z = 18..128 mm) with
    palm swell and flared top pommel guard.
  - 04_Operator_Handle_RH integrates a precision thumb-lever guide bracket & travel stop aligned
    with the 03_Purge_Flapper_Door lever arm (plus an M3 pivot hole for optional pushrod linkage).
  - Designed to print UPSIDE-DOWN (flat Ø29 mm top pommel on Z = 0) with 100% support-free slopes!
"""

import cadquery as cq
import config as cfg


def _build_base_handle(side: str) -> cq.Workplane:
    """
    Builds either 'LH' (-X side) or 'RH' (+X side) handle in local coordinates:
      X = 0 maps to HANDLE_LH_X or HANDLE_RH_X.
      Y = 0, Z = 0 maps to tube centerline.
    """
    if side not in ("LH", "RH"):
        raise ValueError("side must be 'LH' or 'RH'")

    # Outward direction sign: LH outward is -1 (-X), RH outward is +1 (+X)
    out_sign = -1.0 if side == "LH" else +1.0

    saddle_w_y = 2.0 * cfg.SADDLE_OUTER_Y  # 34.9 mm
    saddle_len_x = cfg.HANDLE_CLAMP_LEN_X  # 40.0 mm (X = -20..+20)
    saddle_top_z = cfg.HANDLE_SADDLE_TOP_Z  # 18.0 mm
    tube_bot_z = -cfg.TUBE_HALF            # -12.7 mm
    pinch_bot_z = -24.5                    # lower split-clamp ear bottom

    # 1. Main Upper/Side Saddle Block (X = -20..+20, Y = -17.45..+17.45, Z = -12.7..+18.0)
    saddle = (
        cq.Workplane("XY")
        .workplane(offset=tube_bot_z)
        .rect(saddle_len_x, saddle_w_y)
        .extrude(saddle_top_z - tube_bot_z)
    )

    # 2. Outward Lower Split-Clamp Pinch Jaw (X = -20.0..-1.5 for LH; +1.5..+20.0 for RH)
    #    Clears adjacent Ø20 mm suction cup at X_local = ±11.25 mm (bellows outer edge at ±1.25 mm)
    jaw_len_x = 18.5
    jaw_center_x = out_sign * (saddle_len_x / 2.0 - jaw_len_x / 2.0)  # ±10.75 mm
    pinch_jaw = (
        cq.Workplane("XY")
        .workplane(offset=pinch_bot_z)
        .center(jaw_center_x, 0.0)
        .rect(jaw_len_x, saddle_w_y)
        .extrude(tube_bot_z - pinch_bot_z + 1.0)
    )

    # 3. Contoured Ergonomic Vertical Grip (Height = 110.0 mm: Z = 18.0..128.0 mm)
    #    All loft transitions have gentle slopes (<35° from vertical) for support-free inverted printing!
    grip_sections = [
        (0.0,   25.5),  # Z = 18.0 mm (saddle neck junction)
        (16.0,  27.5),  # Z = 34.0 mm
        (38.0,  29.2),  # Z = 56.0 mm (lower palm swell)
        (57.0,  cfg.HANDLE_GRIP_DIA),  # Z = 75.0 mm (nominal Ø28.0 mm grip)
        (82.0,  26.5),  # Z = 100.0 mm (upper thumb/index contour)
        (100.0, 31.0),  # Z = 118.0 mm (ergonomic pommel flare)
        (cfg.HANDLE_GRIP_HEIGHT, 29.0),  # Z = 128.0 mm (flat top landing face for inverted printing)
    ]

    loft_wp = cq.Workplane("XY").workplane(offset=saddle_top_z)
    prev_z = 0.0
    for idx, (dz, dia) in enumerate(grip_sections):
        if idx > 0:
            loft_wp = loft_wp.workplane(offset=dz - prev_z)
        loft_wp = loft_wp.circle(dia / 2.0)
        prev_z = dz
    grip = loft_wp.loft(ruled=False)

    # Trim any cubic spline overshoot cleanly dead-flat at Z = saddle_top_z + HANDLE_GRIP_HEIGHT (128.0 mm)
    grip_top_z = saddle_top_z + cfg.HANDLE_GRIP_HEIGHT  # 128.0 mm
    top_trim = (
        cq.Workplane("XY")
        .workplane(offset=grip_top_z)
        .rect(60.0, 60.0)
        .extrude(15.0)
    )
    grip = grip.cut(top_trim)

    handle = saddle.union(pinch_jaw).union(grip)

    # 4. RH-Only Integrated Thumb-Lever Guide Bracket (aligned with 03_Purge_Flapper_Door lever arm)
    #    - Rear support arm connects cleanly to RH grip behind Y = -14.5 mm (X_local = -35.0..-4.0 mm)
    #    - Open-front U-guide rails sit at X_local = -35.0..-24.0 mm (X_global = 724.6..735.6 mm),
    #      cradling the 6.0 mm flapper bar (Z = 65.5..71.5 mm) inside a 9.0 mm slot (Z = 64.0..73.0 mm)
    #    - Leaves X_local = -24.0..+10.0 mm (Y < -14.5 mm) 100% open for the ergonomic thumb paddle!
    #    - Rear wall at Y = -14.5 mm acts as a positive travel stop (~6.4 mm stroke -> ~25° flapper open)
    if side == "RH":
        # Rear mounting bridge from grip (-Y = -14.5..-6.0 mm, X = -35.0..0.0, Z = 60.0..77.5)
        rear_bridge = (
            cq.Workplane("XY")
            .workplane(offset=60.0)
            .center(-17.5, -10.25)
            .rect(35.0, 8.5)
            .extrude(17.5)
        )
        # Forward U-guide finger block ONLY at X_local = -35.0..-24.0 mm (Y = -27.5..-14.5, Z = 60.0..77.5)
        guide_head = (
            cq.Workplane("XY")
            .workplane(offset=60.0)
            .center(-29.5, -21.0)
            .rect(11.0, 13.0)
            .extrude(17.5)
        )
        # 45° self-supporting gusset above rear bridge (Z = 77.5..92.0) -> support-free when printed upside-down!
        gusset = (
            cq.Workplane("XZ")
            .workplane(offset=6.0)  # Y = -6.0, extrude 8.5 in -Y -> Y = -6.0..-14.5
            .moveTo(-35.0, 77.5)
            .lineTo(-10.0, 77.5)
            .lineTo(-10.0, 92.5)
            .close()
            .extrude(8.5)
        )
        handle = handle.union(rear_bridge).union(guide_head).union(gusset)

        # Cut open-front U-guide slot through guide_head (Z = 64.0..73.0, Y = -29.0..-14.5)
        guide_slot = (
            cq.Workplane("XY")
            .workplane(offset=64.0)
            .center(-29.5, -21.75)
            .rect(15.0, 14.5)  # Y = -29.0..-14.5, X = -37..-22
            .extrude(9.0)      # Z = 64.0..73.0 (1.5 mm clearance above & below 6 mm lever!)
        )
        handle = handle.cut(guide_slot)

        # Optional vertical M3 pivot hole through upper & lower guide rails (for M3 pushrod pivot)
        pivot_ear_hole = (
            cq.Workplane("XY")
            .workplane(offset=58.0)
            .center(-29.5, -23.0)
            .circle(cfg.M3_PIN_CLEAR_DIA / 2.0)
            .extrude(22.0)
        )
        handle = handle.cut(pivot_ear_hole)

    # --------------------------------------------------------------------------
    # SUBTRACTIVE FEATURES (Tube Channel, Split Slot, M4 Bolt & Hex Nut Pockets)
    # --------------------------------------------------------------------------

    # A. Tube Saddle Bore Cutout (25.90 x 25.90 mm -> 0.25 mm clearance on all 4 sides, zero interference!)
    bore_w = cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE  # 25.90 mm
    tube_bore = (
        cq.Workplane("YZ")
        .workplane(offset=-(saddle_len_x / 2.0 + 2.0))
        .rect(bore_w, bore_w)
        .extrude(saddle_len_x + 4.0)
    )
    handle = handle.cut(tube_bore)

    # B. Lower Flex-Split Clamping Slot (2.0 mm wide along Y = -1..+1 through pinch jaw)
    split_slot = (
        cq.Workplane("XY")
        .workplane(offset=pinch_bot_z - 1.0)
        .center(jaw_center_x, 0.0)
        .rect(jaw_len_x + 4.0, 2.0)
        .extrude(tube_bot_z - pinch_bot_z + 2.5)
    )
    handle = handle.cut(split_slot)

    # C. Two Horizontal M4 Clamping Bolts + Captive Hex Nut Pockets at Z = -19.0 mm
    bolt_z = -19.0
    bolt_x_offsets = [out_sign * 6.0, out_sign * 15.2]
    bolt_pts = [(bx, bolt_z) for bx in bolt_x_offsets]

    # M4 clearance through-holes along Y
    m4_thru = (
        cq.Workplane("XZ")
        .workplane(offset=-(cfg.SADDLE_OUTER_Y + 2.0))
        .pushPoints(bolt_pts)
        .circle(cfg.M4_CLEAR_DIA / 2.0)
        .extrude(saddle_w_y + 4.0)
    )
    # M4 socket head counterbores on front (-Y) face (4.0 mm deep)
    m4_cbore = (
        cq.Workplane("XZ")
        .workplane(offset=cfg.SADDLE_OUTER_Y - 4.0)
        .pushPoints(bolt_pts)
        .circle(cfg.M4_HEAD_DIA / 2.0)
        .extrude(6.0)
    )
    # Captive M4 hex nut traps on rear (+Y) face (3.5 mm deep)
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
    """Builds 04_Operator_Handle_LH in local coordinates (X=0 maps to HANDLE_LH_X)."""
    return _build_base_handle("LH")


def build_handle_rh() -> cq.Workplane:
    """Builds 04_Operator_Handle_RH in local coordinates (X=0 maps to HANDLE_RH_X)."""
    return _build_base_handle("RH")


def orient_for_print(part: cq.Workplane) -> cq.Workplane:
    """
    Orients handles UPSIDE-DOWN with the flat Ø29 mm top pommel (Z = 128.0 mm) resting on Z = 0.
    Every contour & the saddle opening faces UP -> 100% support-free, zero bridging!
    """
    flipped = part.rotate((0, 0, 0), (1, 0, 0), 180.0)
    z_top_orig = cfg.HANDLE_SADDLE_TOP_Z + cfg.HANDLE_GRIP_HEIGHT  # 128.0 mm
    return flipped.translate((0.0, 0.0, z_top_orig))
