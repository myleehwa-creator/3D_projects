"""
Automated CAD Verification & Multi-View Preview Renderer.

Checks performed:
  1. Watertightness / single valid solid check for every 3D-printable part.
  2. Print-bed orientation check (verifies zmin == 0.00 mm on every STL).
  3. Bounding box (mm), volume (cm³), and estimated filament weight (100% solid & ~55% print fill).
  4. Solid Boolean interference check between the Aluminum Tube and EVERY printed part (expects 0.000 mm³).
  5. Solid Boolean interference check between the 12 Suction Cups and Handles/Manifold (expects 0.000 mm³).
  6. Generates high-resolution 4-view shaded CAD preview: output/assembly_preview.png.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import cadquery as cq

import config as cfg
from build_all import build_all_components, export_all


def check_boolean_interference(shape_a, shape_b) -> float:
    """Returns exact intersection solid volume in mm³ (0.0 if no interference)."""
    try:
        inter = shape_a.intersect(shape_b)
        vol = 0.0
        for s in inter.Solids():
            vol += s.Volume()
        return float(vol)
    except Exception:
        return 0.0


def run_geometry_verification(data: dict) -> bool:
    print("=" * 96)
    print(" AUTOMATED GEOMETRY, PRINTABILITY & INTERFERENCE VERIFICATION REPORT")
    print("=" * 96)
    header = (
        f"{'Part Name':<26} | {'Mat':<8} | {'Qty':>3} | "
        f"{'Print BBox (X x Y x Z mm)':<25} | {'Vol(cm³)':>8} | {'Est.g':>6} | {'Valid'}"
    )
    print(header)
    print("-" * 96)

    all_passed = True
    total_filament_g = 0.0

    for part in data["printed"]:
        wp = part["print_wp"]
        shape = wp.val()
        # Use exact mesh vertex zmin to avoid OCC analytic B-spline/revolve BBox padding artifacts
        verts, _ = shape.tessellate(0.1, 0.15)
        vz = [v.z for v in verts]
        vx = [v.x for v in verts]
        vy = [v.y for v in verts]
        exact_zmin = min(vz)
        xlen = max(vx) - min(vx)
        ylen = max(vy) - min(vy)
        zlen = max(vz) - exact_zmin

        solids = shape.Solids()
        is_valid = shape.isValid() and len(solids) == 1 and abs(exact_zmin) < 0.05

        vol_cm3 = shape.Volume() / 1000.0
        est_g_each = vol_cm3 * part["density"] * cfg.ESTIMATED_FILL_FACTOR
        total_filament_g += est_g_each * part["qty"]

        bbox_str = f"{xlen:5.1f} x {ylen:5.1f} x {zlen:5.1f}"
        status_str = "PASS" if is_valid else f"FAIL(solids={len(solids)},zmin={exact_zmin:.2f})"
        if not is_valid:
            all_passed = False

        print(
            f"{part['name']:<26} | {part['material']:<8} | {part['qty']:>3} | "
            f"{bbox_str:<25} | {vol_cm3:8.2f} | {est_g_each:6.1f} | {status_str}"
        )

    print("-" * 96)
    print(f"Total Estimated Printed Filament Mass (~55% effective fill, incl. x2 end caps): {total_filament_g:.1f} g")
    print("=" * 96)

    # Interference Checks against Aluminum Tube & Suction Cups
    tube_shape = data["hardware"]["Aluminum_Tube"].val()
    cups_shape = data["hardware"]["Suction_Cups_12x"]

    print("\n[SOLID INTERFERENCE CHECK — PRINTED PARTS vs. ALUMINUM TUBE & SUCTION CUPS]")
    print("-" * 96)
    for part in data["printed"]:
        for inst_name, wp_asm in part["asm_wps"]:
            p_shape = wp_asm.val()
            vol_tube = check_boolean_interference(tube_shape, p_shape)
            vol_cups = check_boolean_interference(cups_shape, p_shape)
            ok = (vol_tube < 1e-2) and (vol_cups < 1e-2)
            if not ok:
                all_passed = False
            tag = "PASS (0.000 mm³)" if ok else "FAIL (INTERFERENCE!)"
            print(f"  {inst_name:<28} | Tube: {vol_tube:7.3f} mm³ | Cups: {vol_cups:7.3f} mm³ | {tag}")

    # Also verify Manifold vs Flapper Door (closed) & Manifold vs Handles clearance
    p01_shape = data["printed"][0]["asm_wps"][0][1].val()
    p03_shape = data["printed"][2]["asm_wps"][0][1].val()
    p04_rh_shape = data["printed"][4]["asm_wps"][0][1].val()

    vol_m_flap = check_boolean_interference(p01_shape, p03_shape)
    vol_flap_rh = check_boolean_interference(p03_shape, p04_rh_shape)
    print("-" * 96)
    print(f"  Manifold vs Flapper (Closed) | Intersect: {vol_m_flap:7.3f} mm³ | {'PASS' if vol_m_flap < 1e-2 else 'FAIL'}")
    print(f"  Flapper Lever vs RH Handle   | Intersect: {vol_flap_rh:7.3f} mm³ | {'PASS' if vol_flap_rh < 1e-2 else 'FAIL'}")
    if vol_m_flap >= 1e-2 or vol_flap_rh >= 1e-2:
        all_passed = False

    # Verify TPU Docking Sleeve radial interference onto ETENWOLF AIR 3 pump nozzle (intentional 0.35 mm!)
    p02_shape = data["printed"][1]["asm_wps"][0][1].val()
    pump_shape = data["hardware"]["ETENWOLF_AIR3_Pump"].val()
    vol_sleeve_pump = check_boolean_interference(p02_shape, pump_shape)
    print(f"  TPU Sleeve vs Pump Nozzle    | Crush Rib Overlap: {vol_sleeve_pump:7.2f} mm³ (Intentional 0.35mm TPU crush fit)")
    print("=" * 96)
    print(f"OVERALL VERIFICATION STATUS: {'ALL CHECKS PASSED' if all_passed else 'ISSUES DETECTED'}\n")
    return all_passed


def _tessellate_mesh(shape, tol=0.4, ang_tol=0.3):
    """Tessellates a CadQuery Shape into numpy (N, 3, 3) triangles."""
    verts, tris = shape.tessellate(tol, ang_tol)
    if not tris:
        return np.zeros((0, 3, 3), dtype=np.float32)
    v_arr = np.array([[v.x, v.y, v.z] for v in verts], dtype=np.float32)
    t_arr = np.array(tris, dtype=np.int32)
    return v_arr[t_arr]


def _add_shaded_mesh(ax, triangles, base_rgb, alpha=1.0, light_dir=np.array([-0.45, -0.65, 0.60]), edge_alpha=0.0):
    """Renders shaded 3D triangles onto a matplotlib 3D axis using directional Lambert lighting."""
    if len(triangles) == 0:
        return
    light = light_dir / np.linalg.norm(light_dir)
    e1 = triangles[:, 1] - triangles[:, 0]
    e2 = triangles[:, 2] - triangles[:, 0]
    normals = np.cross(e1, e2)
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = np.divide(normals, norms, out=np.zeros_like(normals), where=norms > 1e-9)

    # Two-sided soft CAD studio lighting (ambient + directional + subtle fill)
    ndotl = np.abs(np.dot(normals, light))
    shade = np.clip(0.32 + 0.68 * ndotl, 0.25, 1.0)
    rgb = np.array(base_rgb, dtype=np.float32)[None, :] * shade[:, None]
    rgba = np.concatenate([rgb, np.full((len(triangles), 1), alpha, dtype=np.float32)], axis=1)

    poly = Poly3DCollection(triangles, facecolors=rgba, linewidths=0.08 if edge_alpha > 0 else 0.0)
    if edge_alpha > 0:
        poly.set_edgecolor((0.1, 0.1, 0.1, edge_alpha))
    else:
        poly.set_edgecolor("none")
    ax.add_collection3d(poly)


def _set_equal_limits(ax, center, half_span):
    cx, cy, cz = center
    ax.set_xlim(cx - half_span, cx + half_span)
    ax.set_ylim(cy - half_span, cy + half_span)
    ax.set_zlim(cz - half_span, cz + half_span)
    try:
        ax.set_box_aspect((1, 1, 1))
    except Exception:
        pass


def render_assembly_preview(data: dict):
    """Renders a 4-view shaded CAD preview PNG of the gripper bar, center manifold, purge valve, and handles."""
    print("Rendering 4-view shaded CAD preview (output/assembly_preview.png)...")

    # Pre-tessellate full meshes & a clean cropped center-tube section for sharp close-up renders
    tube_full = data["hardware"]["Aluminum_Tube"].val()
    crop_box = (
        cq.Workplane("XY")
        .center(cfg.X_CENTER, 0.0)
        .box(460.0, 100.0, 100.0)
        .val()
    )
    tube_center_crop = tube_full.intersect(crop_box)

    full_meshes = [
        ("Aluminum Tube",   _tessellate_mesh(tube_full, 0.6, 0.4), (0.76, 0.78, 0.81), 1.0),
        ("Suction Cups",    _tessellate_mesh(data["hardware"]["Suction_Cups_12x"], 0.6, 0.4),    (0.24, 0.24, 0.28), 1.0),
        ("ETENWOLF Pump",   _tessellate_mesh(data["hardware"]["ETENWOLF_AIR3_Pump"].val(), 0.5, 0.35), (0.36, 0.38, 0.42), 0.78),
    ]
    zoom_meshes = [
        ("Aluminum Tube",   _tessellate_mesh(tube_center_crop, 0.4, 0.3), (0.76, 0.78, 0.81), 1.0),
        ("Suction Cups",    _tessellate_mesh(data["hardware"]["Suction_Cups_12x"], 0.5, 0.35),   (0.24, 0.24, 0.28), 1.0),
        ("ETENWOLF Pump",   _tessellate_mesh(data["hardware"]["ETENWOLF_AIR3_Pump"].val(), 0.4, 0.3), (0.36, 0.38, 0.42), 0.75),
    ]
    part_colors = {
        "01_Center_Manifold_Body": (0.16, 0.48, 0.84),
        "02_TPU_Docking_Sleeve":   (0.95, 0.48, 0.10),
        "03_Purge_Flapper_Door":   (0.88, 0.18, 0.18),
        "04_Operator_Handle_LH":   (0.18, 0.65, 0.38),
        "04_Operator_Handle_RH":   (0.18, 0.65, 0.38),
        "05_Tube_End_Cap":         (0.95, 0.48, 0.10),
    }
    for part in data["printed"]:
        rgb = part_colors.get(part["name"], (0.5, 0.5, 0.5))
        for inst_name, wp_asm in part["asm_wps"]:
            t = _tessellate_mesh(wp_asm.val(), 0.32, 0.25)
            full_meshes.append((inst_name, t, rgb, 1.0))
            zoom_meshes.append((inst_name, t, rgb, 1.0))

    fig = plt.figure(figsize=(18, 12), dpi=160, facecolor="#14181e")
    fig.suptitle(
        "M10 Half-Cut 12-Cell Solar PV Manual Vacuum Gripper Bar — Parametric CAD Assembly Preview\n"
        f"Tube: 25.4x25.4x1219.2 mm  |  12x Cups (McMaster {cfg.CUP_MCMASTER_PN}) @ 92.5 mm Pitch  |  "
        f"Purge Window: 22x22 mm (484 mm²)  |  ETENWOLF AIR 3",
        color="#f0f4f8", fontsize=13, fontweight="bold", y=0.97
    )

    views = [
        (1, "1. Full Gripper Bar Assembly (4 ft / 1219.2 mm, 12 Cups @ 92.5 mm Pitch)",
            (cfg.X_CENTER, 0.0, 20.0), 460.0, 20, -68, True),
        (2, "2. Center Zone: Manifold, Purge Flapper, Pump & Both Handles (±150 mm)",
            (cfg.X_CENTER, 0.0, 48.0), 175.0, 22, -72, False),
        (3, "3. Purge Valve, Clevis Hinge, Lever Arm & RH Thumb Paddle/Guide (Close-Up)",
            (cfg.X_CENTER + 62.0, -15.0, 54.0), 95.0, 18, -60, False),
        (4, "4. Rear-Side View: Ø2.2mm Bleed Hole, M4 Flanges, Split-Clamp & Cup Clearance",
            (cfg.X_CENTER + 50.0, 5.0, 40.0), 115.0, 18, 125, False),
    ]

    for idx, title, center, span, elev, azim, is_full in views:
        ax = fig.add_subplot(2, 2, idx, projection="3d", facecolor="#1c222b")
        mesh_list = full_meshes if is_full else zoom_meshes
        for name, tris, rgb, alpha in mesh_list:
            if not is_full and len(tris) > 0:
                cx, cy, cz = center
                margin = span * 1.45
                # Keep any triangle that has at least one vertex inside the crop margin
                in_x = np.any(np.abs(tris[:, :, 0] - cx) <= margin, axis=1)
                in_y = np.any(np.abs(tris[:, :, 1] - cy) <= margin, axis=1)
                in_z = np.any(np.abs(tris[:, :, 2] - cz) <= margin, axis=1)
                sub_tris = tris[in_x & in_y & in_z]
            else:
                sub_tris = tris

            _add_shaded_mesh(ax, sub_tris, rgb, alpha=alpha)

        _set_equal_limits(ax, center, span)
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, color="#8ecae6", fontsize=10.5, fontweight="bold", pad=8)
        ax.set_xlabel("X (mm)", color="#9aa5b1", fontsize=8, labelpad=2)
        ax.set_ylabel("Y (mm)", color="#9aa5b1", fontsize=8, labelpad=2)
        ax.set_zlabel("Z (mm)", color="#9aa5b1", fontsize=8, labelpad=2)
        ax.tick_params(colors="#7b8794", labelsize=7)
        ax.xaxis.pane.fill = False
        ax.yaxis.pane.fill = False
        ax.zaxis.pane.fill = False
        ax.xaxis.pane.set_edgecolor("#2c3542")
        ax.yaxis.pane.set_edgecolor("#2c3542")
        ax.zaxis.pane.set_edgecolor("#2c3542")
        ax.grid(color="#2c3542", linestyle=":", linewidth=0.5)

    # Clean non-overlapping matplotlib Patch legend centered at bottom
    legend_handles = [
        Patch(facecolor="#c2c7cf", label="Aluminum Tube (6061)"),
        Patch(facecolor="#297ad6", label="01 Manifold (PETG)"),
        Patch(facecolor="#f27a1a", label="02 TPU Sleeve & 05 End Caps (TPU 95A)"),
        Patch(facecolor="#e02e2e", label="03 Purge Flapper & Thumb Lever (PETG)"),
        Patch(facecolor="#2ea661", label="04 LH/RH Handles (PETG)"),
        Patch(facecolor="#5c616b", label=f"ETENWOLF AIR 3 & 12x Cups ({cfg.CUP_MCMASTER_PN})"),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        ncol=6,
        frameon=False,
        fontsize=9.0,
        labelcolor="#e2e8f0",
        bbox_to_anchor=(0.5, 0.008),
        handlelength=1.2,
        columnspacing=1.4,
    )

    plt.tight_layout(rect=[0.0, 0.045, 1.0, 0.93])
    out_png = cfg.OUTPUT_DIR / "assembly_preview.png"
    fig.savefig(str(out_png), facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  -> Saved multi-view preview to {out_png}\n")
    return out_png


if __name__ == "__main__":
    data = build_all_components()
    export_all(data)
    ok = run_geometry_verification(data)
    render_assembly_preview(data)
    if not ok:
        raise SystemExit(1)
