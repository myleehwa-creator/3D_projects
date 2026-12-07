"""
Part 01: Direct-Fit Cordless Pump TPU Grommet (Material: TPU 95A) — Rev 3.0

Replaces 3 parts (Manifold + Gasket + Sleeve) + 2 M4 bolts + slot milling with ONE single
3D-printed TPU 95A part (~7.5 g) that plugs directly into a Ø19.0 mm (3/4") drilled hole
in the 1" aluminum square tube!

Features:
  - Lower plug barrel (OD 18.90 mm) press-fits snugly into the Ø19.0 mm tube top hole.
  - Integrated side stabilizer saddle wraps 5.7 mm down the outer ±Y faces of the 1" tube
    so the ~100 g cordless pump never rocks or tilts laterally.
  - Ultra-low-profile docking collar (Z = 12.75..28.0 mm, OD 25.4 mm flush with tube width).
  - 3 circumferential airtight internal crush ribs (0.35 mm radial interference against
    PUMP_NOZZLE_OD = 17.5 mm) for tool-less vertical cordless pump plug-in & hot-swap.
  - Built-in Ø1.8 mm rear (+Y) motor-cooling bleed pinhole (zero extra holes in tube!).
  - Prints UPSIDE-DOWN on its flat Ø25.4 mm top rim with 100% support-free 45° transitions!
"""

import cadquery as cq
import config as cfg


def build_direct_pump_grommet() -> cq.Workplane:
    """
    Builds 01_TPU_Direct_Pump_Grommet in assembly coordinates (X=0 maps to X_CENTER = 609.6 mm):
      - Plug barrel inserts into tube wall: Z = 9.55 .. 12.75 mm (OD = 18.90 mm inside Ø19.0 mm hole).
      - Side stabilizer skirt hugs tube sides: Z = 7.0 .. 12.75 mm (Y = ±12.95..±15.95 mm).
      - Docking socket rises from Z = 12.75 .. 28.0 mm (pump rests at Z = 28.0 mm!).
    """
    z_plug_bot = cfg.TUBE_HALF - cfg.TUBE_WALL + 0.025  # 9.55 mm (flush with tube inner ceiling)
    z_tube_top = cfg.TUBE_HALF + 0.05                   # 12.75 mm (0.05 mm CAD clearance above 12.70)
    z_top = cfg.GROMMET_TOP_Z                           # 28.0 mm

    r_plug = (cfg.PUMP_TUBE_HOLE_DIA - 0.10) / 2.0      # 9.45 mm (OD 18.90 mm)
    r_outer = cfg.GROMMET_OD / 2.0                      # 12.70 mm (OD 25.4 mm flush with 1" tube!)
    r_nozzle = cfg.PUMP_NOZZLE_OD / 2.0                 # 8.75 mm
    r_bore_nom = r_nozzle + 0.25                        # 9.00 mm (ID 18.0 mm between ribs)
    r_rib_peak = r_nozzle - cfg.TPU_NOZZLE_INTERFERENCE  # 8.40 mm (0.35 mm radial interference!)
    r_flow_min = max(cfg.PUMP_NOZZLE_ID / 2.0 + 0.5, 7.25)  # 7.25 mm (Ø14.5 mm unobstructed air path)

    # Bottom stop shelf for 14.0 mm pump nozzle (nozzle tip reaches Z = 28.0 - 14.0 = 14.0 mm)
    z_shelf = z_top - cfg.PUMP_NOZZLE_LEN - 0.5         # 13.5 mm

    # 1. Revolved Airtight Core (Plug + Outer Docking Collar + 3 Circumferential Crush Ribs)
    rib_z_centers = [16.5, 20.5, 24.5]
    pts = [
        # Bottom inner edge -> lower plug -> step out to docking collar -> top rim
        (r_flow_min, z_plug_bot),
        (r_plug - 0.6, z_plug_bot),   # lead-in chamfer into Ø19 mm drilled hole
        (r_plug, z_plug_bot + 0.6),
        (r_plug, z_tube_top),
        (r_outer, z_tube_top),
        (r_outer, z_top - 0.6),
        (r_outer - 0.6, z_top),       # flat top print landing rim (Z = 28.0 mm)
        # Top inner lead-in funnel for one-handed cordless pump insertion
        (r_bore_nom + 1.5, z_top),
        (r_bore_nom, z_top - 1.8),
    ]
    for rz in reversed(rib_z_centers):
        pts.extend([
            (r_bore_nom, rz + 1.0),
            (r_rib_peak, rz + 0.3),
            (r_rib_peak, rz - 0.3),
            (r_bore_nom, rz - 1.0),
        ])
    pts.extend([
        (r_bore_nom, z_shelf),
        (r_flow_min, z_shelf - 1.2),
    ])

    wp = cq.Workplane("XZ").moveTo(*pts[0])
    for rv, zv in pts[1:]:
        wp = wp.lineTo(rv, zv)
    core = wp.close().revolve(360.0, (0, 0, 0), (0, 1, 0))

    # 2. Integrated Anti-Rocking Saddle Stabilizer (hugs ±Y sides of 1" tube cleanly!)
    #    45° upper transition (Z = 16.5 -> 20.5 mm) makes upside-down printing 100% support-free!
    stab_y_total = cfg.TUBE_OD + 2.0 * (cfg.PRINT_CLEARANCE + cfg.GROMMET_WALL_Y)  # 31.90 mm
    stab_h = 16.5 - cfg.GROMMET_SKIRT_Z_BOT  # 9.5 mm
    stabilizer = (
        cq.Workplane("XY")
        .workplane(offset=cfg.GROMMET_SKIRT_Z_BOT)
        .rect(cfg.GROMMET_LEN_X, stab_y_total)
        .extrude(stab_h)
        .edges("|Z")
        .fillet(2.5)
    )
    # 45° self-supporting tapered roof from Z = 16.5 (32 x 31.9 mm) up to Z = 20.5 (24 x 24 mm inside OD 25.4)
    roof = (
        cq.Workplane("XY")
        .workplane(offset=16.5)
        .rect(cfg.GROMMET_LEN_X, stab_y_total)
        .workplane(offset=4.0)
        .rect(22.0, 22.0)
        .loft(ruled=True)
    )

    grommet = core.union(stabilizer).union(roof)

    # ---------------- SUBTRACTIVE CUTS ----------------

    # A. Tube Outer Saddle Clearance Cutout (25.90 mm wide, ceiling at Z = 12.75 mm -> 0.000 mm³ interference!)
    #    Keep central Ø18.90 mm plug intact by cutting outside the plug radius? Even simpler:
    #    Cut the tube saddle channel ONLY from stabilizer+roof BEFORE unioning with core, OR re-union plug!
    tube_cut = (
        cq.Workplane("XY")
        .workplane(offset=cfg.GROMMET_SKIRT_Z_BOT - 1.0)
        .rect(cfg.GROMMET_LEN_X + 4.0, cfg.TUBE_OD + 2.0 * cfg.PRINT_CLEARANCE)
        .extrude(z_tube_top - (cfg.GROMMET_SKIRT_Z_BOT - 1.0))
    )
    # Subtract tube channel from stabilizer+roof FIRST, then union cleanly with revolved core!
    stab_clean = stabilizer.union(roof).cut(tube_cut)
    # Also ensure stabilizer+roof never encroaches into the inner nozzle/air bore!
    bore_clear = (
        cq.Workplane("XY")
        .workplane(offset=z_tube_top - 0.5)
        .circle(r_bore_nom)
        .extrude(z_top - z_tube_top + 2.0)
    )
    stab_clean = stab_clean.cut(bore_clear)
    grommet = core.union(stab_clean)

    # B. Built-in Ø1.8 mm Rear (+Y) Motor-Cooling Bleed Pinhole at Z = 14.5 mm
    bleed_hole = (
        cq.Workplane("XZ")
        .workplane(offset=0.0)
        .center(0.0, cfg.MANIFOLD_BLEED_Z)
        .circle(cfg.MANIFOLD_BLEED_DIA / 2.0)
        .extrude(-(stab_y_total / 2.0 + 3.0))
    )
    grommet = grommet.cut(bleed_hole)

    return grommet


def orient_for_print(part: cq.Workplane) -> cq.Workplane:
    """Orients 01_TPU_Direct_Pump_Grommet UPSIDE-DOWN on its flat Z = 28.0 mm top rim (100% support-free!)."""
    flipped = part.rotate((0, 0, 0), (1, 0, 0), 180.0)
    return flipped.translate((0.0, 0.0, cfg.GROMMET_TOP_Z))
