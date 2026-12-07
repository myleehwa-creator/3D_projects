"""
Parametric Configuration for M10 Half-Cut 12-Cell Solar PV String Manual Vacuum Gripper Bar.

Coordinate System (Global Assembly):
  X-axis : Along the 4 ft aluminum tube (0.0 to 1219.2 mm; center = 609.6 mm)
  Y-axis : Front-to-Back across tube (-Y faces operator & purge valve; +Y is rear)
  Z-axis : Vertical (+Z up toward pump & handles; -Z down toward suction cups & solar cells)
           Tube centerline sits at Y = 0.0, Z = 0.0.
"""

from pathlib import Path

# ==============================================================================
# 1. CRITICAL TOP-LEVEL PARAMETRIC DIMENSIONS (Adjust tolerances here)
# ==============================================================================

# 1" x 1" 6061 Aluminum Square Tube (McMaster-Carr 6546K158)
TUBE_OD = 25.4              # mm, outer width/height
TUBE_WALL = 3.175           # mm, 1/8" wall thickness (inner bore = 19.05 x 19.05 mm)
TUBE_LENGTH = 1219.2        # mm, 4 ft standard length
TUBE_OUTER_RADIUS = 1.5     # mm, outer corner fillet radius
TUBE_INNER_RADIUS = 1.0     # mm, extruded internal bore corner radius

# Suction Cup Array (12 cups centered on tube for M10 Half-Cut 12-cell string)
# Reference McMaster-Carr Part: 5427A642 (https://www.mcmaster.com/5427A642/)
# Drop McMaster's official 5427A642.STEP into the project folder to auto-load it in the assembly!
CUP_MCMASTER_PN = "5427A642"
CUP_COUNT = 12
CUP_PITCH = 92.5            # mm, centers run from X = 100.85 mm to 1118.35 mm
CUP_THREAD = "G1/8"         # Toggleable: "G1/8" or "M5" (updates bottom port & stem geometry)
CUP_BELLOWS_OD = 20.0       # mm, Ø20 mm bellows suction cup envelope (adjustable per 5427A642 spec)
CUP_TOTAL_HEIGHT = 23.5     # mm, overall height below aluminum tube bottom face

# ETENWOLF AIR 3 Blower/Pump Envelope
# *** UPDATE PUMP_NOZZLE_OD & PUMP_NOZZLE_LEN AFTER CALIPER MEASUREMENT ***
PUMP_BODY = (62.0, 48.0, 48.0)  # mm (X_width, Y_depth, Z_height)
PUMP_NOZZLE_OD = 17.5           # mm, Deflation suction port OD (UPDATE AFTER CALIPER CHECK)
PUMP_NOZZLE_LEN = 14.0          # mm, Deflation port insertion depth (UPDATE AFTER CALIPER CHECK)
PUMP_NOZZLE_ID = 13.5           # mm, nominal internal air passage of pump nozzle

# 3D Printing & Fit Tolerances (PETG / ABS / TPU 95A)
PRINT_CLEARANCE = 0.25      # mm, radial/surface clearance for rigid PETG/ABS fits
TPU_NOZZLE_INTERFERENCE = 0.35  # mm, radial interference of TPU sleeve crush ribs onto PUMP_NOZZLE_OD

# Fast Vacuum-Break Purge Valve (360 L/min blower -> <0.1 kPa in <0.1 s while ON)
PURGE_OPENING = 22.0        # mm, 22 x 22 mm = 484 mm² rectangular purge window

# ==============================================================================
# 2. DERIVED GEOMETRY & SUB-ASSEMBLY CONSTANTS
# ==============================================================================

TUBE_HALF = TUBE_OD / 2.0                          # 12.70 mm
TUBE_INNER_BORE = TUBE_OD - 2.0 * TUBE_WALL        # 19.05 mm
X_CENTER = TUBE_LENGTH / 2.0                       # 609.60 mm

# Cup X positions: 100.85 mm to 1118.35 mm
CUP_FIRST_X = (TUBE_LENGTH - (CUP_COUNT - 1) * CUP_PITCH) / 2.0
CUP_X_POSITIONS = [round(CUP_FIRST_X + i * CUP_PITCH, 4) for i in range(CUP_COUNT)]

# Port tap drill diameters based on CUP_THREAD selection
CUP_THREAD_SPECS = {
    "G1/8": {"tap_dia": 8.8, "stem_od": 12.0, "hex_af": 14.0},
    "M5":   {"tap_dia": 4.2, "stem_od": 8.0,  "hex_af": 8.0},
}
if CUP_THREAD not in CUP_THREAD_SPECS:
    raise ValueError(f"Unsupported CUP_THREAD='{CUP_THREAD}'. Use 'G1/8' or 'M5'.")

# Tube Top Air Slot & Mounting Holes
TOP_SLOT_LEN_X = 30.0       # mm, along X
TOP_SLOT_WID_Y = 19.0       # mm, along Y (rounded ends R = 9.5 mm)
MANIFOLD_MOUNT_OFFSET_X = 25.0  # mm, M4 holes at X = 609.6 ± 25.0 mm
M4_TAP_DIA = 3.3            # mm, M4x0.7 tap drill in aluminum tube
M4_CLEAR_DIA = 4.4          # mm, M4 clearance hole in printed parts
M4_HEAD_DIA = 7.8           # mm, M4 SHCS counterbore clearance
M4_NUT_AF = 7.2             # mm, M4 hex nut trap across flats (+0.2 mm print clearance)
M4_NUT_THK = 3.4            # mm, M4 hex nut trap depth
M3_PIN_CLEAR_DIA = 3.2      # mm, M3 pivot pin hole in clevis ears
M3_HINGE_FREE_DIA = 3.35    # mm, free-pivoting M3 hole in flapper knuckle

# Center Manifold Dimensions
MANIFOLD_LENGTH_X = 80.0    # mm, saddle length along tube (X_local = -40..+40)
MANIFOLD_WALL_Y = 4.5       # mm, side saddle wall thickness
MANIFOLD_SADDLE_Z_BOT = -8.0    # mm, side skirt bottom Z (hugs tube sides securely)
MANIFOLD_GASKET_POCKET_D = 2.0  # mm, bottom EPDM gasket recess depth
MANIFOLD_GASKET_X = 36.0    # mm, EPDM pocket length along X
MANIFOLD_GASKET_Y = 23.0    # mm, EPDM pocket width along Y
MANIFOLD_PLENUM_ID = 22.0   # mm, vertical plenum bore diameter
MANIFOLD_TOWER_W_X = 33.0   # mm, central plenum tower X width (clears M4 bolts at ±25 mm)
MANIFOLD_TOP_Z = 72.0       # mm, top face of manifold docking socket
MANIFOLD_SOCKET_ID = 24.5   # mm, top socket ID for TPU docking sleeve
MANIFOLD_SOCKET_DEPTH = 16.0    # mm, Z = 56.0..72.0 mm
MANIFOLD_BLEED_DIA = 2.2    # mm, permanent motor-cooling bleed hole
MANIFOLD_BLEED_Z = 52.5     # mm, upper neck height below sleeve & above purge window

# Purge Window, Clevis & Flapper Kinematics
PURGE_CENTER_Z = 35.0       # mm, center height of 22 x 22 mm purge window (Z = 24..46)
PURGE_LIP_HEIGHT = 1.5      # mm, raised sealing lip protruding in -Y
PURGE_LIP_WALL = 1.0        # mm, lip wall width (outer 24 x 24 mm seats inside 25 x 25 mm foam)
SADDLE_OUTER_Y = TUBE_HALF + PRINT_CLEARANCE + MANIFOLD_WALL_Y  # 17.45 mm
PURGE_LIP_FACE_Y = -(SADDLE_OUTER_Y + PURGE_LIP_HEIGHT)         # -18.95 mm

CLEVIS_PIVOT_Y = -22.5      # mm, M3 pivot centerline Y
CLEVIS_PIVOT_Z = 54.5       # mm, M3 pivot centerline Z (above door top Z=50.0 -> 0.5 mm ear clearance)
CLEVIS_EAR_RADIUS = 4.0     # mm, clevis ear outer radius (bottom at Z=50.5 mm)
CLEVIS_GAP_X = 19.0         # mm, inner gap between clevis ears
CLEVIS_EAR_THK = 4.0        # mm, thickness of each clevis ear

FLAPPER_PLATE_W = 30.0      # mm, X = -15..+15 (2.5 mm rim around 25 mm foam recess)
FLAPPER_PLATE_H = 30.0      # mm, Z = 20..50 (clears clevis ears at Z = 50.5)
FLAPPER_RECESS_W = 25.0     # mm, 25 x 25 x 2.0 mm inner recess for 3.0 mm silicone/EPDM foam pad
FLAPPER_RECESS_D = 2.0      # mm, foam recess depth
FLAPPER_FOAM_PROUD = 1.0    # mm, uncompressed 3.0 mm foam stands 1.0 mm proud of recess
FLAPPER_INNER_FACE_Y = PURGE_LIP_FACE_Y - FLAPPER_FOAM_PROUD    # -19.95 mm
FLAPPER_BACK_THK = 3.5      # mm, solid PETG backing behind foam recess
FLAPPER_OUTER_FACE_Y = FLAPPER_INNER_FACE_Y - FLAPPER_RECESS_D - FLAPPER_BACK_THK  # -25.45 mm
FLAPPER_LEVER_Z = 68.5      # mm, lever centerline Z (14.0 mm above pivot -> push +Y opens flapper -Y)
FLAPPER_LEVER_REACH_X = 148.0   # mm, thumb paddle centered right in front of RH handle (+150 mm)

# TPU Docking Sleeve
SLEEVE_FLANGE_OD = 31.0     # mm
SLEEVE_FLANGE_THK = 3.0     # mm (sits Z = 72.0..75.0 mm; pump rests at Z = 75.0 mm)
SLEEVE_BARREL_OD = MANIFOLD_SOCKET_ID  # 24.5 mm snug TPU press-fit into manifold socket
SLEEVE_RIB_COUNT = 3        # circumferential airtight sealing crush ribs
PUMP_BASE_Z = MANIFOLD_TOP_Z + SLEEVE_FLANGE_THK  # 75.0 mm

# Operator Handles (LH & RH at X = 609.6 ± 150.0 mm)
HANDLE_OFFSET_X = 150.0     # mm
HANDLE_LH_X = X_CENTER - HANDLE_OFFSET_X  # 459.6 mm
HANDLE_RH_X = X_CENTER + HANDLE_OFFSET_X  # 759.6 mm
HANDLE_CLAMP_LEN_X = 40.0   # mm, saddle clamp length along tube (X_local = -20..+20)
HANDLE_GRIP_DIA = 28.0      # mm, nominal ergonomic grip diameter
HANDLE_GRIP_HEIGHT = 110.0  # mm, vertical grip height above saddle top (Z = 18..128 mm)
HANDLE_SADDLE_TOP_Z = 18.0  # mm

# Tube End Cap (TPU 95A, x2)
END_CAP_FLANGE_THK = 4.0    # mm, 25.4 x 25.4 x 4.0 mm outer cap
END_CAP_PLUG_LEN = 18.0     # mm, insertion depth into 19.05 x 19.05 mm bore
END_CAP_CHAMFER = 2.0       # mm, lead-in chamfer at tip
END_CAP_RIB_HEIGHT = 0.4    # mm, two 0.4 mm perimeter sealing ribs
# Rib peak spans 19.00 mm (core 18.20 + 2*0.40 = 19.00 mm -> 0.025 mm CAD clearance inside 19.05 mm bore,
# ensuring zero Boolean interference in CAD check while TPU extrusion swell seals airtight;
# adjust END_CAP_RIB_INTERFERENCE to +0.15 if extra hard crush is desired on your printer).
END_CAP_RIB_INTERFERENCE = -0.025  # mm per side relative to 19.05 mm inner bore

# Material Densities (g/cm³) for filament weight estimation (at 100% solid & ~40% effective infill)
DENSITY_PETG = 1.27         # g/cm³
DENSITY_TPU = 1.21          # g/cm³
ESTIMATED_FILL_FACTOR = 0.55  # typical 4 perimeters + 25% gyroid infill effective mass ratio

# Output paths
PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
