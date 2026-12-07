"""
Parametric Configuration for M10 Half-Cut 12-Cell Solar PV String Manual Vacuum Gripper Bar.
Rev 2.0: Separated Pump Docking Manifold (Center) + Dedicated Seesaw Push-to-Open Purge Valve (RH Zone).

Coordinate System (Global Assembly):
  X-axis : Along the 4 ft aluminum tube (0.0 to 1219.2 mm; center = 609.6 mm)
  Y-axis : Front-to-Back across tube (-Y faces operator; +Y is rear)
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
CUP_MCMASTER_PN = "5427A642"
CUP_COUNT = 12
CUP_PITCH = 92.5            # mm, 12 cups centered on tube: X = 100.85 mm to 1118.35 mm
CUP_THREAD = "G1/8"         # Toggleable: "G1/8" or "M5"
CUP_BELLOWS_OD = 20.0       # mm, Ø20 mm bellows suction cup envelope
CUP_TOTAL_HEIGHT = 23.5     # mm, overall height below aluminum tube bottom face

# ETENWOLF AIR 3 / 4.5 kPa Lightweight Blower Envelope
# *** UPDATE PUMP_NOZZLE_OD & PUMP_NOZZLE_LEN AFTER CALIPER MEASUREMENT ***
PUMP_BODY = (62.0, 48.0, 48.0)  # mm (X_width, Y_depth, Z_height)
PUMP_NOZZLE_OD = 17.5           # mm, Deflation suction port OD (UPDATE AFTER CALIPER CHECK)
PUMP_NOZZLE_LEN = 14.0          # mm, Deflation port insertion depth (UPDATE AFTER CALIPER CHECK)
PUMP_NOZZLE_ID = 13.5           # mm, nominal internal air passage of pump nozzle

# 3D Printing & Fit Tolerances (PETG / ABS / TPU 95A)
PRINT_CLEARANCE = 0.25          # mm, radial/surface clearance for rigid PETG/ABS fits
TPU_NOZZLE_INTERFERENCE = 0.35  # mm, radial interference of TPU sleeve crush ribs onto PUMP_NOZZLE_OD

# Fast Vacuum-Break Seesaw Purge Valve (Separate from Pump Mount, right beside RH Handle!)
PURGE_OPENING = 22.0            # mm, 22 x 22 mm = 484 mm² purge window -> <0.1 kPa in <0.1 s

# ==============================================================================
# 2. DERIVED GEOMETRY & SUB-ASSEMBLY CONSTANTS
# ==============================================================================

TUBE_HALF = TUBE_OD / 2.0                          # 12.70 mm
TUBE_INNER_BORE = TUBE_OD - 2.0 * TUBE_WALL        # 19.05 mm
X_CENTER = TUBE_LENGTH / 2.0                       # 609.60 mm

# Cup X positions: 100.85 mm to 1118.35 mm
CUP_FIRST_X = (TUBE_LENGTH - (CUP_COUNT - 1) * CUP_PITCH) / 2.0
CUP_X_POSITIONS = [round(CUP_FIRST_X + i * CUP_PITCH, 4) for i in range(CUP_COUNT)]

CUP_THREAD_SPECS = {
    "G1/8": {"tap_dia": 8.8, "stem_od": 12.0, "hex_af": 14.0},
    "M5":   {"tap_dia": 4.2, "stem_od": 8.0,  "hex_af": 8.0},
}
if CUP_THREAD not in CUP_THREAD_SPECS:
    raise ValueError(f"Unsupported CUP_THREAD='{CUP_THREAD}'. Use 'G1/8' or 'M5'.")

# Fastener Hole Dimensions
M4_TAP_DIA = 3.3            # mm, M4x0.7 tap drill in aluminum tube
M4_CLEAR_DIA = 4.4          # mm, M4 clearance hole in printed parts
M4_HEAD_DIA = 7.8           # mm, M4 SHCS counterbore clearance
M4_NUT_AF = 7.2             # mm, M4 hex nut trap across flats
M4_NUT_THK = 3.4            # mm, M4 hex nut trap depth
M3_PIN_CLEAR_DIA = 3.2      # mm, M3 fulcrum pin hole in seesaw base clevis
M3_HINGE_FREE_DIA = 3.35    # mm, free-pivoting M3 hole in seesaw rocker

# ------------------------------------------------------------------------------
# A. CENTER PUMP DOCKING MANIFOLD (X = 609.6 mm — Dedicated Pump Mount Only!)
# ------------------------------------------------------------------------------
TOP_SLOT_LEN_X = 30.0           # mm, pump air slot along X
TOP_SLOT_WID_Y = 19.0           # mm, pump air slot along Y
MANIFOLD_MOUNT_OFFSET_X = 25.0  # mm, M4 holes at X = 609.6 ± 25.0 mm
MANIFOLD_LENGTH_X = 72.0        # mm, compact saddle (X = 573.6..645.6 mm)
MANIFOLD_WALL_Y = 4.5           # mm, side saddle wall thickness
SADDLE_OUTER_Y = TUBE_HALF + PRINT_CLEARANCE + MANIFOLD_WALL_Y  # 17.45 mm
MANIFOLD_SADDLE_Z_BOT = -8.0    # mm, side skirt bottom Z
MANIFOLD_GASKET_POCKET_D = 2.0  # mm, bottom EPDM gasket recess depth
MANIFOLD_GASKET_X = 36.0        # mm, EPDM pocket length along X
MANIFOLD_GASKET_Y = 23.0        # mm, EPDM pocket width along Y
MANIFOLD_PLENUM_ID = 22.0       # mm, vertical plenum bore diameter
MANIFOLD_NECK_OD = 32.0         # mm, compact circular docking neck
MANIFOLD_TOP_Z = 44.0           # mm, low-profile pump docking height (28 mm lower than Rev 1!)
MANIFOLD_SOCKET_ID = 24.5       # mm, top socket ID for TPU docking sleeve
MANIFOLD_SOCKET_DEPTH = 16.0    # mm, Z = 28.0..44.0 mm
MANIFOLD_BLEED_DIA = 1.8        # mm, motor-cooling pinhole tuned for 4.5 kPa lightweight blowers
MANIFOLD_BLEED_Z = 24.5         # mm, rear (+Y) upper neck bleed pinhole below TPU sleeve

# TPU Docking Sleeve (Inserts into Center Pump Manifold Z = 28.0..47.0 mm)
SLEEVE_FLANGE_OD = 31.0         # mm
SLEEVE_FLANGE_THK = 3.0         # mm (Z = 44.0..47.0 mm)
SLEEVE_BARREL_OD = MANIFOLD_SOCKET_ID  # 24.5 mm
PUMP_BASE_Z = MANIFOLD_TOP_Z + SLEEVE_FLANGE_THK  # 47.0 mm (low center of gravity!)

# ------------------------------------------------------------------------------
# B. SEPARATE SEESAW PUSH-TO-OPEN PURGE VALVE (Right Side, X = 702.0 mm!)
# ------------------------------------------------------------------------------
PURGE_VALVE_X = 702.0           # mm, global X of 22 x 22 mm purge port (right next to RH handle!)
PURGE_TUBE_PORT_X = 22.0        # mm, 22 x 19 mm rounded opening in tube top face at X = 702.0 mm
PURGE_TUBE_PORT_Y = 19.0        # mm, full internal bore width of tube (418 mm² in tube, 484 mm² valve)
PURGE_BASE_LEN_X = 56.0         # mm, spans X_global = 678.0..734.0 mm (local X = -24..+32 mm)
PURGE_BASE_X_MIN = -24.0        # mm, local X left edge (global 678.0 mm -> 32.4 mm clear of pump manifold)
PURGE_BASE_X_MAX = +34.0        # mm, local X right edge (global 736.0 mm -> 3.6 mm clear of RH handle)
PURGE_BASE_TOP_Z = 19.5         # mm, flat top deck of seesaw valve base (left/center)
PURGE_SPRING_DECK_Z = 16.5      # mm, stepped right spring deck (gives 8.5 mm downward thumb stroke -> >22° open)
PURGE_LIP_HEIGHT = 1.5          # mm, raised 1.5 mm top sealing lip (top face at Z = 21.0 mm)
PURGE_LIP_WALL = 1.0            # mm, lip outer 24 x 24 mm -> seats inside 25 x 25 mm foam pad
PURGE_MOUNT_X_LOCAL = -18.5     # mm, M4 mount hole on left flange (global 683.5 mm)
PURGE_MOUNT_X_RIGHT = +19.5     # mm, M4 mount hole centered under fulcrum clevis (global 721.5 mm)

# Seesaw Fulcrum & Rocker Kinematics (Local to PURGE_VALVE_X = 702.0 mm)
SEESAW_FULCRUM_X = 19.5         # mm, global 721.5 mm (clears sealing head 15.0 & thumb pad 24.5!)
SEESAW_FULCRUM_Z = 27.5         # mm, M3 pivot pin axis along Y!
SEESAW_CLEVIS_GAP_Y = 15.0      # mm, inner gap between front/rear fulcrum clevis ears (Y = -7.5..+7.5)
SEESAW_CLEVIS_EAR_Y = 4.0       # mm, thickness of each fulcrum ear

# Compression Spring Pocket under Right Thumb Arm (pushes thumb pad UP -> keeps left pad SEALED!)
SEESAW_SPRING_X = 29.0          # mm, local X (global 731.0 mm)
SEESAW_SPRING_DIA = 8.5         # mm, pocket for Ø7–8 mm light compression spring

# Seesaw Rocker Lever Dimensions (Inline Y=0 for zero pivot torque, dead-flat top Z=30.5 for bed-flat printing!)
FLAPPER_RECESS_W = 25.0         # mm, 25 x 25 x 2.0 mm bottom recess for 3.0 mm soft silicone/EPDM foam pad
FLAPPER_RECESS_D = 2.0          # mm, foam recess depth
FLAPPER_FOAM_PROUD = 1.0        # mm, uncompressed 3.0 mm foam stands 1.0 mm proud -> pad bottom at Z = 22.0 mm
SEESAW_PAD_BOT_Z = PURGE_BASE_TOP_Z + PURGE_LIP_HEIGHT + FLAPPER_FOAM_PROUD  # 22.0 mm
SEESAW_PAD_TOP_Z = 30.5         # mm, continuous flat top face (prints upside-down flat on Z=0!)
SEESAW_ARM_BOT_Z = 25.0         # mm, 5.5 mm thick rigid rocker beam (8.5 mm travel down to Z=16.5 spring deck!)
SEESAW_THUMB_X_MAX = 41.5       # mm, global 743.5 mm (2.1 mm clear of RH grip at 745.6 mm)

# ------------------------------------------------------------------------------
# C. ERGONOMIC OPERATOR HANDLES (LH & RH at X = 609.6 ± 150.0 mm)
# ------------------------------------------------------------------------------
HANDLE_OFFSET_X = 150.0         # mm
HANDLE_LH_X = X_CENTER - HANDLE_OFFSET_X  # 459.6 mm
HANDLE_RH_X = X_CENTER + HANDLE_OFFSET_X  # 759.6 mm
HANDLE_CLAMP_LEN_X = 40.0       # mm, X_local = -20..+20 (RH spans 739.6..779.6 mm)
HANDLE_GRIP_DIA = 28.0          # mm, nominal ergonomic grip diameter
HANDLE_GRIP_HEIGHT = 110.0      # mm, vertical grip height (Z = 18..128 mm)
HANDLE_SADDLE_TOP_Z = 18.0      # mm

# ------------------------------------------------------------------------------
# D. TUBE END CAP (TPU 95A, x2)
# ------------------------------------------------------------------------------
END_CAP_FLANGE_THK = 4.0        # mm, 25.4 x 25.4 x 4.0 mm outer cap
END_CAP_PLUG_LEN = 18.0         # mm, insertion depth into 19.05 x 19.05 mm bore
END_CAP_CHAMFER = 2.0           # mm, lead-in chamfer at tip
END_CAP_RIB_HEIGHT = 0.4        # mm, two 0.4 mm perimeter sealing ribs
END_CAP_RIB_INTERFERENCE = -0.025  # mm per side (0.025 mm CAD clearance; adjust to +0.15 for hard TPU crush)

# Material Densities (g/cm³)
DENSITY_PETG = 1.27
DENSITY_TPU = 1.21
ESTIMATED_FILL_FACTOR = 0.55

# Output Paths
PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
