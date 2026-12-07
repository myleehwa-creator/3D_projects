"""
Part 01: Dedicated Center Pump Docking Manifold (Material: PETG / ABS) — Rev 2.0

Simplified, compact, low-profile pump mount separated from the purge valve:
  - Saddle clamping over the 25.4 x 25.4 mm tube (L = 72 mm) with PRINT_CLEARANCE (0.25 mm).
  - 2.0 mm deep bottom EPDM sealing gasket pocket around the 19 x 30 mm air slot.
  - Two M4 counterbored mounting flanges at X = ±25.0 mm.
  - Low-profile vertical docking neck (Z = 19..44 mm, 28 mm lower center of gravity!).
  - Internal Ø22.0 mm plenum bore + Ø24.5 x 16.0 mm top socket for 02_TPU_Docking_Sleeve.
  - Permanent Ø1.8 mm rear motor-cooling bleed pinhole (tuned for 4.5 kPa lightweight blowers).
  - Flat rear face (Y = +17.45 mm) for 100% support-free print bed placement.
"""

import cadquery as cq
import config as cfg


def build_center_manifold() -> cq.Workplane:
    """Builds simplified 01_Center_Manifold_Body centered at local X=0, Y=0, Z=tube_axis."""
    saddle_y_total = 2.0 * cfg.SADDLE_OUTER_Y  # 34.9 mm
    saddle_top_z = 19.0
    tube_cut_top_z = cfg.TUBE_HALF + cfg.PRINT_CLEARANCE  # 12.95 mm

    # 1. Compact Saddle Housing Block (L = 72 mm, Y = -17.45..+17.45, Z = -8.0..19.0)
    saddle = (
        cq.Workplane("XY")
        .workplane(offset=cfg.MANIFOLD_SADDLE_Z_BOT)
        .rect(cfg.MANIFOLD_LENGTH_X, saddle_y_total)
        .extrude(saddle_top_z - cfg.MANIFOLD_SADDLE_Z_BOT)
    )

    # 2. Low-Profile Circular Pump Docking Neck (Z = 18.0..44.0 mm, OD = 32.0 mm)
    #    + Flat Rear Spine (Y = +17.45) so the entire rear face prints flat on bed!
    neck = (
        cq.Workplane("XY")
        .workplane(offset=18.0)
        .circle(cfg.MANIFOLD_NECK_OD / 2.0)
        .extrude(cfg.MANIFOLD_TOP_Z - 18.0)
    )
    rear_spine = (
        cq.Workplane("XY")
        .workplane(offset=18.0)
        .center(0.0, cfg.SADDLE_OUTER_Y / 2.0)
        .rect(24.0, cfg.SADDLE_OUTER_Y)
        .extrude(cfg.MANIFOLD_TOP_Z - 18.0)
    )

    body = saddle.union(neck).union(rear_spine)

    # ---------------- SUBTRACTIVE CUTS ----------------

    # A. Tube Saddle Clearance Channel (25.90 mm wide, ceiling at Z = 12.95 mm)
    tube_cut_bot_z = cfg.MANIFOLD_SADDLE_Z_BOT - 2.0
    tube_channel = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_bot_z)
        .rect(cfg.MANIFOLD_LENGTH_X + 4.0, cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE)
        .extrude(tube_cut_top_z - tube_cut_bot_z)
    )
    body = body.cut(tube_channel)

    # B. Bottom 2.0 mm EPDM Sealing Gasket Pocket (36 x 23 mm rounded)
    gasket_pocket = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_top_z - 0.5)
        .rect(cfg.MANIFOLD_GASKET_X, cfg.MANIFOLD_GASKET_Y)
        .extrude(cfg.MANIFOLD_GASKET_POCKET_D + 0.5)
        .edges("|Z")
        .fillet(4.0)
    )
    body = body.cut(gasket_pocket)

    # C. Lower Slot Transition (30 x 19 mm rounded slot)
    slot_transition = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_top_z - 0.5)
        .slot2D(cfg.TOP_SLOT_LEN_X, cfg.TOP_SLOT_WID_Y, angle=0.0)
        .extrude(8.0)
    )
    body = body.cut(slot_transition)

    # D. Internal Vertical Plenum Bore (Ø22.0 mm)
    plenum_bore = (
        cq.Workplane("XY")
        .workplane(offset=tube_cut_top_z - 0.5)
        .circle(cfg.MANIFOLD_PLENUM_ID / 2.0)
        .extrude(cfg.MANIFOLD_TOP_Z - tube_cut_top_z + 2.0)
    )
    body = body.cut(plenum_bore)

    # E. Top TPU Docking Socket Bore (Ø24.5 mm, Z = 28.0..44.0 mm)
    socket_bot_z = cfg.MANIFOLD_TOP_Z - cfg.MANIFOLD_SOCKET_DEPTH
    socket_bore = (
        cq.Workplane("XY")
        .workplane(offset=socket_bot_z)
        .circle(cfg.MANIFOLD_SOCKET_ID / 2.0)
        .extrude(cfg.MANIFOLD_SOCKET_DEPTH + 2.0)
    )
    body = body.cut(socket_bore)

    # F. Permanent Ø1.8 mm Rear Motor-Cooling Bleed Pinhole (Rear +Y face at Z = 24.5 mm)
    bleed_hole = (
        cq.Workplane("XZ")
        .workplane(offset=0.0)
        .center(0.0, cfg.MANIFOLD_BLEED_Z)
        .circle(cfg.MANIFOLD_BLEED_DIA / 2.0)
        .extrude(-(cfg.SADDLE_OUTER_Y + 3.0))
    )
    body = body.cut(bleed_hole)

    # G. Two M4 Mounting Holes & Counterbores at X = ±25.0 mm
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

    return body


def orient_for_print(part: cq.Workplane) -> cq.Workplane:
    """Orients 01_Center_Manifold_Body flat on its coplanar +Y rear face (Z = 0, support-free)."""
    rotated = part.rotate((0, 0, 0), (1, 0, 0), -90.0)
    verts, _ = rotated.val().tessellate(0.1, 0.15)
    zmin = min(v.z for v in verts)
    return rotated.translate((0.0, 0.0, -zmin))
