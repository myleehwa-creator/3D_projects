"""
Part 02: TPU Docking Sleeve (Material: TPU 95A)

Features:
  - Press-fit elastic sleeve inserting into the Ø24.5 mm x 16.0 mm top socket of 01_Center_Manifold_Body.
  - Top Ø31.0 x 3.0 mm flange resting on manifold top (Z = 72..75 mm) with tapered lead-in funnel.
  - 3 circumferential airtight internal crush ribs with 0.35 mm radial interference against
    PUMP_NOZZLE_OD (17.5 mm) for tool-less, airtight vertical plug-in & hot-swap of ETENWOLF AIR 3.
  - Internal bottom stop shoulder maintaining unrestricted Ø15.0 mm airflow into plenum.
"""

import cadquery as cq
import config as cfg


def build_tpu_docking_sleeve() -> cq.Workplane:
    """
    Builds 02_TPU_Docking_Sleeve in assembly coordinates:
      Bottom sits at Z = MANIFOLD_TOP_Z - MANIFOLD_SOCKET_DEPTH (56.0 mm).
      Top flange sits at Z = 72.0..75.0 mm (PUMP_BASE_Z = 75.0 mm).
    """
    z_bot = cfg.MANIFOLD_TOP_Z - cfg.MANIFOLD_SOCKET_DEPTH  # 56.0 mm
    h_barrel = cfg.MANIFOLD_SOCKET_DEPTH                    # 16.0 mm
    h_flange = cfg.SLEEVE_FLANGE_THK                        # 3.0 mm
    h_total = h_barrel + h_flange                           # 19.0 mm

    r_barrel = cfg.SLEEVE_BARREL_OD / 2.0                   # 12.25 mm
    r_flange = cfg.SLEEVE_FLANGE_OD / 2.0                   # 15.50 mm

    # Internal nozzle bore geometry
    r_nozzle = cfg.PUMP_NOZZLE_OD / 2.0                     # 8.75 mm
    r_bore_nom = r_nozzle + 0.25                            # 9.00 mm (relaxed clearance between ribs)
    r_rib_peak = r_nozzle - cfg.TPU_NOZZLE_INTERFERENCE     # 8.40 mm (0.35 mm radial interference!)
    r_flow_min = max(cfg.PUMP_NOZZLE_ID / 2.0 + 0.5, 7.25)  # 7.25 mm (Ø14.5 mm unobstructed air passage)

    # Bottom stop shelf height in local Z (nozzle inserts 14.0 mm from top Z_local=19.0 -> down to Z_local=5.0)
    z_shelf = h_total - cfg.PUMP_NOZZLE_LEN - 0.5           # 4.5 mm

    # Three circumferential sealing crush ribs distributed along nozzle engagement zone (Z_local = 6.5, 10.5, 14.5)
    rib_z_centers = [6.5, 10.5, 14.5]
    rib_half_base = 1.0   # 2.0 mm base height -> ~31° gentle ramp angle (support-free in TPU)
    rib_half_crest = 0.3  # 0.6 mm flat contact land

    # Construct single closed revolution profile in XZ plane (X = radius, Y = local Z height)
    pts = [
        # Outer wall from bottom to top flange
        (r_flow_min, 0.0),
        (r_barrel - 1.0, 0.0),        # 1.0 mm bottom insertion chamfer
        (r_barrel, 1.0),
        (r_barrel, h_barrel),
        (r_flange, h_barrel),
        (r_flange, h_total - 0.8),
        (r_flange - 0.8, h_total),    # top outer chamfer
        # Top inner lead-in funnel for blind pump insertion
        (r_bore_nom + 1.5, h_total),
        (r_bore_nom, h_total - 1.8),
    ]

    # Walk downward along inner wall adding 3 crush ribs (top to bottom)
    for rz in reversed(rib_z_centers):
        pts.extend([
            (r_bore_nom, rz + rib_half_base),
            (r_rib_peak, rz + rib_half_crest),
            (r_rib_peak, rz - rib_half_crest),
            (r_bore_nom, rz - rib_half_base),
        ])

    # Transition to bottom stop shoulder and close back to (r_flow_min, 0.0)
    pts.extend([
        (r_bore_nom, z_shelf),
        (r_flow_min, z_shelf - 1.0),  # 45° flow transition
    ])

    wp = cq.Workplane("XZ").moveTo(pts[0][0], pts[0][1])
    for r_val, z_val in pts[1:]:
        wp = wp.lineTo(r_val, z_val)
    sleeve_local = wp.close().revolve(360.0, (0, 0, 0), (0, 1, 0))

    # Position at assembly Z height (Z = 56.0..75.0 mm)
    return sleeve_local.translate((0.0, 0.0, z_bot))


def orient_for_print(part: cq.Workplane) -> cq.Workplane:
    """
    Orients 02_TPU_Docking_Sleeve upside-down with the Ø31.0 mm top flange flat on Z = 0.
    100% support-free in TPU 95A!
    """
    flipped = part.rotate((0, 0, 0), (1, 0, 0), 180.0)
    # Exact geometric top of flange before flip was MANIFOLD_TOP_Z + SLEEVE_FLANGE_THK (75.0 mm)
    z_top_orig = cfg.MANIFOLD_TOP_Z + cfg.SLEEVE_FLANGE_THK
    return flipped.translate((0.0, 0.0, z_top_orig))
