"""
Parts 06A, 06B, 06C & 07: 3D-Printable TPU Seals, Gaskets & Compliant Return Spring (Prusa XL Ready!)

Eliminates ALL cut-to-fit EPDM sheets, silicone foam pads, and metal coil springs so that
EVERY non-fastener component aside from the aluminum square pipe, suction cups, and pump
is 100% 3D-printable on a Prusa XL:
  - 06A_TPU_Pump_Manifold_Gasket  (TPU 85A/95A): Custom seal under 01_Center_Manifold_Body
  - 06B_TPU_Seesaw_Base_Gasket    (TPU 85A/95A): Custom seal under 03A_Seesaw_Valve_Base
  - 06C_TPU_Seesaw_Seal_Pad       (TPU 85A/95A): Soft compliant seal pad inside 03B_Seesaw_Purge_Lever
  - 07_TPU_Return_Bellows_Spring  (TPU 95A):     2-convolution elastic bellows return spring
"""

import cadquery as cq
import config as cfg


def build_pump_manifold_gasket() -> cq.Workplane:
    """
    06A_TPU_Pump_Manifold_Gasket (local X=0, Y=0, assembled at X_CENTER = 609.6 mm).
    Fits inside 36 x 23 x 2.0 mm bottom pocket of 01_Center_Manifold_Body (Z = 12.725..14.925 mm).
    Compresses ~0.25 mm when M4 bolts tighten down the saddle onto the aluminum tube.
    """
    z_bot = cfg.TUBE_HALF + 0.025  # 12.725 mm (0.025 mm CAD clearance above tube top 12.70 mm)
    thk = 2.20                     # top at 14.925 mm (0.025 mm CAD clearance below pocket roof 14.95 mm)

    outer = (
        cq.Workplane("XY")
        .workplane(offset=z_bot)
        .rect(cfg.MANIFOLD_GASKET_X - 0.5, cfg.MANIFOLD_GASKET_Y - 0.5)
        .extrude(thk)
        .edges("|Z")
        .fillet(3.8)
    )
    inner_slot = (
        cq.Workplane("XY")
        .workplane(offset=z_bot - 0.5)
        .slot2D(cfg.TOP_SLOT_LEN_X + 0.2, cfg.TOP_SLOT_WID_Y + 0.2, angle=0.0)
        .extrude(thk + 1.0)
    )
    return outer.cut(inner_slot)


def build_seesaw_base_gasket() -> cq.Workplane:
    """
    06B_TPU_Seesaw_Base_Gasket (local X=0, Y=0, assembled at PURGE_VALVE_X = 702.0 mm).
    Fits inside 28 x 23 x 2.0 mm bottom pocket of 03A_Seesaw_Valve_Base (Z = 12.725..14.925 mm).
    """
    z_bot = cfg.TUBE_HALF + 0.025  # 12.725 mm
    thk = 2.20                     # top at 14.925 mm

    outer = (
        cq.Workplane("XY")
        .workplane(offset=z_bot)
        .rect(28.0 - 0.5, cfg.MANIFOLD_GASKET_Y - 0.5)
        .extrude(thk)
        .edges("|Z")
        .fillet(3.8)
    )
    inner_port = (
        cq.Workplane("XY")
        .workplane(offset=z_bot - 0.5)
        .rect(cfg.PURGE_TUBE_PORT_X + 0.2, cfg.PURGE_TUBE_PORT_Y + 0.2)
        .extrude(thk + 1.0)
        .edges("|Z")
        .fillet(4.0)
    )
    return outer.cut(inner_port)


def build_seesaw_seal_pad() -> cq.Workplane:
    """
    06C_TPU_Seesaw_Seal_Pad (local X=0, Y=0, assembled at PURGE_VALVE_X = 702.0 mm).
    Soft compliant TPU 85A/95A cushion (24.6 x 24.6 x 2.95 mm) seated inside the 25 x 25 x 2.0 mm
    recess of 03B_Seesaw_Purge_Lever (Z = 21.025..23.975 mm), standing proud to seal against the
    1.5 mm raised sealing lip (Z = 21.0 mm) on 03A_Seesaw_Valve_Base.
    Tip for Prusa XL Slicer: Print with 15% Gyroid infill & 1 perimeter for foam-like softness!
    """
    z_bot = cfg.PURGE_BASE_TOP_Z + cfg.PURGE_LIP_HEIGHT + 0.025  # 21.025 mm
    thk = 2.95                                                   # top at 23.975 mm (recess roof 24.0 mm)
    w = cfg.FLAPPER_RECESS_W - 0.4                               # 24.6 mm

    pad = (
        cq.Workplane("XY")
        .workplane(offset=z_bot)
        .rect(w, w)
        .extrude(thk)
        .edges("|Z")
        .fillet(1.0)
    )
    # Center compliance recess on bottom face (16 x 16 x 0.8 mm, inside 22 x 22 window)
    # so the perimeter sealing ring conforms gently to the raised lip.
    relief = (
        cq.Workplane("XY")
        .workplane(offset=z_bot - 0.2)
        .rect(16.0, 16.0)
        .extrude(1.0)
        .edges("|Z")
        .fillet(2.0)
    )
    return pad.cut(relief)


def build_return_bellows_spring() -> cq.Workplane:
    """
    07_TPU_Return_Bellows_Spring (local X = SEESAW_SPRING_X = 29.0 mm, Y = 0, assembled at PURGE_VALVE_X).
    2-convolution hollow TPU 95A compliant bellows compression spring:
      - Bottom ring (OD 8.2 mm, ID 6.0 mm) sits in 03A's Ø8.5 mm pocket (Z = 14.05..16.3 mm).
      - Top ring (OD 8.2 mm, ID 6.0 mm) slides over 03B's Ø5.5 mm boss (Z = 22.7..24.95 mm).
      - Middle 2-convolution bellows (OD 9.4 / 7.4 mm, 0.85 mm wall) flexes smoothly over 7.5 mm stroke!
    """
    z0 = cfg.PURGE_SPRING_DECK_Z - 2.5 + 0.05  # 14.05 mm
    z_top = cfg.SEESAW_ARM_BOT_Z - 0.05        # 24.95 mm
    # Wall thickness ~0.85 mm (2 perimeters on 0.4 mm Prusa XL nozzle)
    w = 0.85

    # Closed revolution profile in XZ plane (R >= 3.0 mm -> ID >= 6.0 mm, clears Ø5.5 mm boss!)
    pts = [
        # Outer profile (bottom to top)
        (3.0,  z0),
        (4.1,  z0),        # OD 8.2 mm base ring inside Ø8.5 mm pocket
        (4.1,  16.6),
        (4.7,  17.9),      # Bellows peak 1 (OD 9.4 mm, above 16.5 mm deck)
        (3.85, 19.5),      # Bellows valley (OD 7.7 mm)
        (4.7,  21.1),      # Bellows peak 2 (OD 9.4 mm)
        (4.1,  22.4),
        (4.1,  z_top),     # OD 8.2 mm top ring around Ø5.5 mm boss
        (3.0,  z_top),
        # Inner profile (top to bottom)
        (3.0,  22.4),
        (4.7 - w, 21.1),
        (3.85 - w, 19.5),
        (4.7 - w, 17.9),
        (3.0,  16.6),
    ]
    wp = cq.Workplane("XZ").moveTo(*pts[0])
    for r_val, z_val in pts[1:]:
        wp = wp.lineTo(r_val, z_val)
    spring = wp.close().revolve(360.0, (0, 0, 0), (0, 1, 0))
    return spring.translate((cfg.SEESAW_SPRING_X, 0.0, 0.0))


def orient_flat_on_z0(part: cq.Workplane) -> cq.Workplane:
    """Translates part cleanly onto Z = 0, centered at X = 0, Y = 0 for Prusa XL print bed."""
    verts, _ = part.val().tessellate(0.08, 0.12)
    cx = (min(v.x for v in verts) + max(v.x for v in verts)) / 2.0
    cy = (min(v.y for v in verts) + max(v.y for v in verts)) / 2.0
    zmin = min(v.z for v in verts)
    return part.translate((-cx, -cy, -zmin))


def orient_seal_pad_for_print(part: cq.Workplane) -> cq.Workplane:
    """Flips 06C_TPU_Seesaw_Seal_Pad upside-down so flat back rests on Z = 0 and relief pocket faces UP."""
    flipped = part.rotate((0, 0, 0), (1, 0, 0), 180.0)
    return orient_flat_on_z0(flipped)
