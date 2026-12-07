"""
Autodesk Inventor 2026 COM API Helper Library.
Handles mm -> cm unit conversion, WorkPlanes, UserParameters (fx), Sketches,
Extrude, Revolve, Loft, Fillet, Appearances, and clean named Browser Features.

Inventor WorkPlane 2D->3D Axis Mapping (Verified on Inventor 2026.2):
  - Plane 1 (YZ Plane): +u = +Y, +v = +Z, Normal = +X
  - Plane 2 (XZ Plane): +u = -X, +v = +Z, Normal = +Y
  - Plane 3 (XY Plane): +u = +X, +v = +Y, Normal = +Z
"""

import math
import os
import win32com.client

# Official Autodesk Inventor COM Enum Constants
kPartDocumentObject = 12290
kAssemblyDocumentObject = 12291

kMillimeterLengthUnits = 11269
kDegreeAngleUnits = 11279
kUnitlessUnits = 11265

kJoinOperation = 20481
kCutOperation = 20482
kIntersectOperation = 20483
kNewBodyOperation = 20485

kPositiveExtentDirection = 20993
kNegativeExtentDirection = 20994
kSymmetricExtentDirection = 20995

kRegularSection = 49153

TPL_IPT_MM = r"C:\Users\Public\Documents\Autodesk\Inventor 2026\Templates\en-US\Metric\Standard (mm).ipt"
TPL_IAM_MM = r"C:\Users\Public\Documents\Autodesk\Inventor 2026\Templates\en-US\Metric\Standard (mm).iam"


def mm(val_mm: float) -> float:
    """Convert millimeters to Inventor internal centimeters."""
    return float(val_mm) * 0.1


def get_inventor(visible: bool = False):
    """Connects to an active Inventor instance or launches a fresh one."""
    try:
        inv = win32com.client.GetActiveObject("Inventor.Application")
        created = False
    except Exception:
        inv = win32com.client.Dispatch("Inventor.Application")
        created = True
    inv.Visible = visible
    inv.SilentOperation = True
    return inv, created


def new_part_doc(inv):
    """Creates a new Metric (mm) PartDocument."""
    doc = inv.Documents.Add(kPartDocumentObject, TPL_IPT_MM, False)
    return doc


def new_asm_doc(inv):
    """Creates a new Metric (mm) AssemblyDocument."""
    doc = inv.Documents.Add(kAssemblyDocumentObject, TPL_IAM_MM, False)
    return doc


def add_user_params(doc, params: dict):
    """
    Adds named UserParameters (fx) to a Part/Assembly document.
    params: {name: (expression_str, unit_const, comment_str)}
    """
    up = doc.ComponentDefinition.Parameters.UserParameters
    for name, spec in params.items():
        expr, unit, comment = spec
        try:
            p = up.AddByExpression(name, expr, unit)
            if comment:
                p.Comment = comment
        except Exception:
            # Update if already exists
            p = up.Item(name)
            p.Expression = expr


def set_part_color(inv, doc, name: str, r: int, g: int, b: int):
    """Creates/applies a clean shaded appearance asset to the PartDocument."""
    try:
        assets = doc.Assets
        try:
            app_asset = assets.Item(name)
        except Exception:
            # Duplicate Generic appearance from Autodesk Appearance Library or local
            lib = inv.AssetLibraries.Item("Autodesk Appearance Library")
            base = lib.AppearanceAssets.Item("Generic")
            app_asset = base.CopyTo(doc)
            app_asset.DisplayName = name
        color_val = app_asset.Item("generic_diffuse")
        color_val.Value = inv.TransientObjects.CreateColor(r, g, b)
        doc.ActiveAppearance = app_asset
    except Exception:
        pass


def get_offset_plane(cd, base_idx: int, offset_expr_or_mm, visible: bool = False):
    """
    Returns an offset WorkPlane from Origin planes:
      base_idx: 1=YZ (offset along +X), 2=XZ (offset along +Y), 3=XY (offset along +Z)
      offset_expr_or_mm: float (in mm) OR parameter expression string (e.g. 'MANIFOLD_TOP_Z')
    """
    base_wp = cd.WorkPlanes.Item(base_idx)
    if isinstance(offset_expr_or_mm, (int, float)) and abs(offset_expr_or_mm) < 1e-7:
        return base_wp
    offset_arg = offset_expr_or_mm if isinstance(offset_expr_or_mm, str) else mm(offset_expr_or_mm)
    wp = cd.WorkPlanes.AddByPlaneAndOffset(base_wp, offset_arg)
    wp.Visible = visible
    return wp


def pt2d(tg, u_mm: float, v_mm: float):
    return tg.CreatePoint2d(mm(u_mm), mm(v_mm))


# ==============================================================================
# COORDINATE-AWARE 2D SKETCH GEOMETRY HELPERS (Input ALWAYS in 3D mm!)
# ==============================================================================

def sketch_rect_xy(sk, tg, cx_mm: float, cy_mm: float, w_x: float, h_y: float):
    p1 = pt2d(tg, cx_mm - w_x / 2.0, cy_mm - h_y / 2.0)
    p2 = pt2d(tg, cx_mm + w_x / 2.0, cy_mm + h_y / 2.0)
    return sk.SketchLines.AddAsTwoPointRectangle(p1, p2)


def sketch_rounded_rect_xy(sk, tg, cx_mm: float, cy_mm: float, w_x: float, h_y: float, r_mm: float):
    """Draws a centered rounded rectangle on an XY sketch using 4 lines + 4 tangent arcs."""
    hx = w_x / 2.0
    hy = h_y / 2.0
    r = min(r_mm, hx - 0.05, hy - 0.05)
    lines = sk.SketchLines
    arcs = sk.SketchArcs

    # 4 straight sides
    l_bot = lines.AddByTwoPoints(pt2d(tg, cx_mm - hx + r, cy_mm - hy), pt2d(tg, cx_mm + hx - r, cy_mm - hy))
    l_rgt = lines.AddByTwoPoints(pt2d(tg, cx_mm + hx, cy_mm - hy + r), pt2d(tg, cx_mm + hx, cy_mm + hy - r))
    l_top = lines.AddByTwoPoints(pt2d(tg, cx_mm + hx - r, cy_mm + hy), pt2d(tg, cx_mm - hx + r, cy_mm + hy))
    l_lft = lines.AddByTwoPoints(pt2d(tg, cx_mm - hx, cy_mm + hy - r), pt2d(tg, cx_mm - hx, cy_mm - hy + r))

    # 4 corner arcs (CCW) connecting exact endpoints
    arcs.AddByCenterStartEndPoint(pt2d(tg, cx_mm + hx - r, cy_mm - hy + r), l_bot.EndSketchPoint, l_rgt.StartSketchPoint)
    arcs.AddByCenterStartEndPoint(pt2d(tg, cx_mm + hx - r, cy_mm + hy - r), l_rgt.EndSketchPoint, l_top.StartSketchPoint)
    arcs.AddByCenterStartEndPoint(pt2d(tg, cx_mm - hx + r, cy_mm + hy - r), l_top.EndSketchPoint, l_lft.StartSketchPoint)
    arcs.AddByCenterStartEndPoint(pt2d(tg, cx_mm - hx + r, cy_mm - hy + r), l_lft.EndSketchPoint, l_bot.StartSketchPoint)


def sketch_rounded_rect_yz(sk, tg, cy_mm: float, cz_mm: float, w_y: float, h_z: float, r_mm: float):
    """Draws a centered rounded rectangle on a YZ sketch (+u=+Y, +v=+Z)."""
    sketch_rounded_rect_xy(sk, tg, cy_mm, cz_mm, w_y, h_z, r_mm)


def sketch_slot_xy(sk, tg, cx_mm: float, cy_mm: float, total_len_x: float, width_y: float):
    """Draws a rounded-end horizontal slot along X on an XY sketch."""
    r = width_y / 2.0
    straight_half = max(0.05, total_len_x / 2.0 - r)
    lines = sk.SketchLines
    arcs = sk.SketchArcs

    l_bot = lines.AddByTwoPoints(pt2d(tg, cx_mm - straight_half, cy_mm - r), pt2d(tg, cx_mm + straight_half, cy_mm - r))
    l_top = lines.AddByTwoPoints(pt2d(tg, cx_mm + straight_half, cy_mm + r), pt2d(tg, cx_mm - straight_half, cy_mm + r))
    arcs.AddByCenterStartEndPoint(pt2d(tg, cx_mm + straight_half, cy_mm), l_bot.EndSketchPoint, l_top.StartSketchPoint)
    arcs.AddByCenterStartEndPoint(pt2d(tg, cx_mm - straight_half, cy_mm), l_top.EndSketchPoint, l_bot.StartSketchPoint)


def sketch_circle_xy(sk, tg, cx_mm: float, cy_mm: float, dia_mm: float):
    return sk.SketchCircles.AddByCenterRadius(pt2d(tg, cx_mm, cy_mm), mm(dia_mm / 2.0))


def sketch_rect_yz(sk, tg, cy_mm: float, cz_mm: float, w_y: float, h_z: float):
    p1 = pt2d(tg, cy_mm - w_y / 2.0, cz_mm - h_z / 2.0)
    p2 = pt2d(tg, cy_mm + w_y / 2.0, cz_mm + h_z / 2.0)
    return sk.SketchLines.AddAsTwoPointRectangle(p1, p2)


def sketch_circle_yz(sk, tg, cy_mm: float, cz_mm: float, dia_mm: float):
    return sk.SketchCircles.AddByCenterRadius(pt2d(tg, cy_mm, cz_mm), mm(dia_mm / 2.0))


def sketch_rect_xz(sk, tg, cx_mm: float, cz_mm: float, w_x: float, h_z: float):
    """NOTE: On Inventor XZ Plane, u = -X, v = +Z."""
    u = -cx_mm
    p1 = pt2d(tg, u - w_x / 2.0, cz_mm - h_z / 2.0)
    p2 = pt2d(tg, u + w_x / 2.0, cz_mm + h_z / 2.0)
    return sk.SketchLines.AddAsTwoPointRectangle(p1, p2)


def sketch_rounded_rect_xz(sk, tg, cx_mm: float, cz_mm: float, w_x: float, h_z: float, r_mm: float):
    """NOTE: On Inventor XZ Plane, u = -X, v = +Z."""
    sketch_rounded_rect_xy(sk, tg, -cx_mm, cz_mm, w_x, h_z, r_mm)


def sketch_circle_xz(sk, tg, cx_mm: float, cz_mm: float, dia_mm: float):
    return sk.SketchCircles.AddByCenterRadius(pt2d(tg, -cx_mm, cz_mm), mm(dia_mm / 2.0))


def sketch_hex_xz(sk, tg, cx_mm: float, cz_mm: float, af_mm: float):
    """Draws a regular hexagon (for M4 captive nut trap) on XZ plane with across-flats = af_mm."""
    r_circ = (af_mm / 2.0) / math.cos(math.radians(30.0))
    u0 = -cx_mm
    pts = [
        (u0 + r_circ * math.cos(math.radians(60 * k + 30)),
         cz_mm + r_circ * math.sin(math.radians(60 * k + 30)))
        for k in range(6)
    ]
    sketch_closed_poly_uv(sk, tg, pts)


def sketch_hex_xy(sk, tg, cx_mm: float, cy_mm: float, af_mm: float):
    r_circ = (af_mm / 2.0) / math.cos(math.radians(30.0))
    pts = [
        (cx_mm + r_circ * math.cos(math.radians(60 * k)),
         cy_mm + r_circ * math.sin(math.radians(60 * k)))
        for k in range(6)
    ]
    sketch_closed_poly_uv(sk, tg, pts)


def sketch_closed_poly_uv(sk, tg, uv_pts_mm: list):
    """Draws a closed polyline connecting exact SketchPoint endpoints so Profiles.AddForSolid() always succeeds."""
    lines = sk.SketchLines
    first_line = lines.AddByTwoPoints(pt2d(tg, *uv_pts_mm[0]), pt2d(tg, *uv_pts_mm[1]))
    prev_line = first_line
    for pt in uv_pts_mm[2:]:
        prev_line = lines.AddByTwoPoints(prev_line.EndSketchPoint, pt2d(tg, *pt))
    lines.AddByTwoPoints(prev_line.EndSketchPoint, first_line.StartSketchPoint)


def sketch_closed_poly_xz(sk, tg, xz_pts_mm: list):
    """Draws a closed polyline on XZ plane using real 3D (x_mm, z_mm) coordinates."""
    uv_pts = [(-x, z) for (x, z) in xz_pts_mm]
    sketch_closed_poly_uv(sk, tg, uv_pts)


# ==============================================================================
# FEATURE BUILDERS (Extrude, Revolve, Loft, Save)
# ==============================================================================

def extrude_sketch(cd, sk, dist_expr_or_mm, direction=kPositiveExtentDirection, operation=kJoinOperation, name: str = None):
    """Extrudes all solid profiles in a sketch with optional UserParameter expression distance."""
    profile = sk.Profiles.AddForSolid()
    ef = cd.Features.ExtrudeFeatures
    edef = ef.CreateExtrudeDefinition(profile, operation)
    dist_arg = dist_expr_or_mm if isinstance(dist_expr_or_mm, str) else mm(dist_expr_or_mm)
    edef.SetDistanceExtent(dist_arg, direction)
    feat = ef.Add(edef)
    if name:
        feat.Name = name
    return feat


def revolve_sketch_z(cd, sk, tg, operation=kJoinOperation, name: str = None):
    """Revolves a closed profile on XZ plane (u = -X, v = +Z) full 360° around the Z axis (u = 0)."""
    profile = sk.Profiles.AddForSolid()
    axis_line = sk.SketchLines.AddByTwoPoints(pt2d(tg, 0.0, -50.0), pt2d(tg, 0.0, 50.0))
    axis_line.Construction = True
    rf = cd.Features.RevolveFeatures
    feat = rf.AddFull(profile, axis_line, operation)
    if name:
        feat.Name = name
    return feat


def save_and_close(doc, filepath: str):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    if os.path.exists(filepath):
        os.remove(filepath)
    doc.Update()
    doc.SaveAs(filepath, False)
    doc.Close(True)
