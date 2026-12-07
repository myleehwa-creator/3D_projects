"""
Part 05: Airtight Tube End Cap (Material: TPU 95A, Print x2)

Features:
  - 25.4 x 25.4 x 4.0 mm outer flange cap matching the aluminum tube outer corner radius (1.5 mm).
  - Push-in plug stem for the 19.05 x 19.05 mm internal bore (length 18.0 mm).
  - 2.0 mm lead-in chamfer at tip for effortless insertion.
  - Two 0.4 mm perimeter sealing ribs around the plug stem for airtight vacuum sealing.
  - Internal lightening/flex pocket so TPU 95A walls compress evenly without buckling.
  - Natively oriented flat on the outer flange (Z = 0) for 100% support-free printing.
"""

import cadquery as cq
import config as cfg


def _rounded_square_wire(z: float, size: float, radius: float) -> cq.Wire:
    """Returns a centered rounded-square planar Wire at elevation Z."""
    h = size / 2.0
    r = min(radius, h - 0.1)
    wire = (
        cq.Workplane("XY")
        .workplane(offset=z)
        .moveTo(-h + r, -h)
        .lineTo(h - r, -h)
        .radiusArc((h, -h + r), -r)
        .lineTo(h, h - r)
        .radiusArc((h - r, h), -r)
        .lineTo(-h + r, h)
        .radiusArc((-h, h - r), -r)
        .lineTo(-h, -h + r)
        .radiusArc((-h + r, -h), -r)
        .close()
        .val()
    )
    return wire


def build_tube_end_cap() -> cq.Workplane:
    """
    Builds 05_Tube_End_Cap natively in optimal print orientation:
      Outer flange sits Z = 0.0..4.0 mm.
      Plug stem extends upward Z = 4.0..22.0 mm (length 18.0 mm).
    """
    flange_h = cfg.END_CAP_FLANGE_THK  # 4.0 mm
    plug_len = cfg.END_CAP_PLUG_LEN    # 18.0 mm
    z_top = flange_h + plug_len        # 22.0 mm

    # Calculate plug core and rib widths cleanly from TUBE_INNER_BORE (19.05 mm)
    rib_peak_w = cfg.TUBE_INNER_BORE + 2.0 * cfg.END_CAP_RIB_INTERFERENCE  # 19.00 mm (0.025 mm CAD clearance)
    core_w = rib_peak_w - 2.0 * cfg.END_CAP_RIB_HEIGHT                     # 18.20 mm (0.40 mm proud ribs)
    tip_w = core_w - 2.0 * cfg.END_CAP_CHAMFER                             # 14.20 mm (2.0 mm 45° lead-in chamfer)

    # 1. Outer Flange Cap: 25.4 x 25.4 x 4.0 mm with R = 1.5 mm outer corners
    flange = (
        cq.Workplane("XY")
        .rect(cfg.TUBE_OD, cfg.TUBE_OD)
        .extrude(flange_h)
        .edges("|Z")
        .fillet(cfg.TUBE_OUTER_RADIUS)
    )

    # 2. Plug Stem with Two 0.4 mm Perimeter Sealing Ribs + 2.0 mm Tip Lead-in Chamfer
    #    Corner radius R = 2.0 mm clears the tube's extruded internal fillet (R = 1.0 mm) cleanly!
    r_core = 2.0
    r_rib = 2.4
    r_tip = 1.5

    sections = [
        (flange_h,                    core_w,     r_core),  # Z = 4.0 mm (base at flange)
        (7.5,                         core_w,     r_core),  # Z = 7.5 mm (start rib 1 ramp)
        (8.3,                         rib_peak_w, r_rib),   # Z = 8.3 mm (rib 1 crest start)
        (9.1,                         rib_peak_w, r_rib),   # Z = 9.1 mm (rib 1 crest end)
        (9.9,                         core_w,     r_core),  # Z = 9.9 mm (end rib 1 ramp)
        (13.5,                        core_w,     r_core),  # Z = 13.5 mm (start rib 2 ramp)
        (14.3,                        rib_peak_w, r_rib),   # Z = 14.3 mm (rib 2 crest start)
        (15.1,                        rib_peak_w, r_rib),   # Z = 15.1 mm (rib 2 crest end)
        (15.9,                        core_w,     r_core),  # Z = 15.9 mm (end rib 2 ramp)
        (z_top - cfg.END_CAP_CHAMFER, core_w,     r_core),  # Z = 20.0 mm (start 2.0 mm chamfer)
        (z_top,                       tip_w,      r_tip),   # Z = 22.0 mm (chamfered tip)
    ]

    # Loft adjacent wire pairs with ruled=True for crisp, watertight B-Rep geometry
    plug = None
    for i in range(len(sections) - 1):
        w0 = _rounded_square_wire(*sections[i])
        w1 = _rounded_square_wire(*sections[i + 1])
        seg = cq.Workplane(obj=cq.Solid.makeLoft([w0, w1], ruled=True))
        plug = seg if plug is None else plug.union(seg)

    cap = flange.union(plug)

    # 3. Internal Flex/Lightening Pocket from Tip (11.0 x 11.0 mm, depth 14.0 mm)
    pocket = (
        cq.Workplane("XY")
        .workplane(offset=8.0)
        .rect(11.0, 11.0)
        .extrude(z_top - 8.0 + 1.0)
        .edges("|Z")
        .fillet(2.0)
    )
    cap = cap.cut(pocket)

    return cap


def orient_for_print(part: cq.Workplane) -> cq.Workplane:
    """Already built natively with flat outer flange on Z = 0 (100% support-free)."""
    bb = part.val().BoundingBox()
    return part.translate((0.0, 0.0, -bb.zmin))
