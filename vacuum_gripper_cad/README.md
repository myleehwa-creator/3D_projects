# M10 Half-Cut 12-Cell Solar PV String — Manual Vacuum Gripper Bar (Rev 3.0, Direct Cordless + Prusa XL)

Ultra-lightweight (~162.4 g total printed parts) parametric 3D CAD project available in **both Native Autodesk Inventor 2026 (`.ipt`/`.iam` with live `fx` UserParameters & full feature history)** and **Python CadQuery (`.stl`/`.step`)**.

---

## Rev 3.0 Key Highlights

1. **1-Piece Direct Cordless Pump Mount (`01_TPU_Direct_Pump_Grommet`, only 5.4 g!)**:
   - Eliminates the entire rigid center manifold, bottom gasket, docking sleeve, 2× M4 bolts, and slot milling!
   - Drill **ONE single `Ø19.0 mm` (3/4") step-drill hole** at `X = 609.6 mm` in the 1" aluminum square pipe, push in the 1-piece TPU 95A grommet (with integrated anti-rocking side stabilizer skirt, 3 airtight internal crush ribs, and built-in `Ø1.8 mm` rear motor-cooling pinhole), and plug in a **cordless physical-button mini pump** (e.g., **ETENWOLF AIR 3** ~100 g / 4.5 kPa / 360 L/min or **FLEXTAIL Tiny Pump 2X** ~96 g) directly at **`Z = 28.0 mm`** (ultra-low center of gravity!).
2. **Separated Seesaw Push-to-Open Purge Valve (`X = 702.0 mm`, right beside RH Handle)**:
   - Press right red thumb paddle **DOWN (`-Z`)** → rocks `>22°` around M3 fulcrum → pops soft TPU seal pad straight **UP (`+Z`)** off the `22 × 22 mm` (`484 mm²`) purge window (`<0.1 kPa` in `<0.1 s`).
   - Release thumb → 3D-printed **TPU 95A 2-convolution bellows return spring (`07`)** automatically snaps the valve closed!
3. **100% 3D-Printable on Prusa XL (`360 × 360 mm`) — Zero Supports**:
   - Aside from the 1" aluminum square pipe, 12 suction cups (`McMaster 5427A642`), cordless pump, and standard M3/M4 bolts/nuts, **every single part (including all gaskets, valve seal pad, and return spring)** is 3D-printable with **zero supports**.

---

## Complete Parts List (BOM)

### A. 3D-Printable Parts — Prusa XL (9 Unique Parts / 10 Pieces, ~162.4 g Total)

| Part (`inventor/*.ipt` & `output/*.stl`) | Material | Qty | Est. Mass | PrusaSlicer XL Recommended Settings |
| :--- | :---: | :---: | :---: | :--- |
| `01_TPU_Direct_Pump_Grommet` | TPU 95A | 1 | **5.4 g** | 0.15 mm, 3 perimeters, 25% Gyroid, **No Supports** (upside-down) |
| `03A_Seesaw_Valve_Base` | PETG/ABS | 1 | **14.0 g** | 0.20 mm, 4 perimeters, 25% Gyroid, **No Supports** |
| `03B_Seesaw_Purge_Lever` | PETG/ABS | 1 | **6.4 g** | 0.20 mm, 4 perimeters, 30% Gyroid, **No Supports** (upside-down) |
| `04_Operator_Handle_LH` | PETG/ABS | 1 | **63.1 g** | 0.20 mm, 3–4 perimeters, 20% Gyroid, **No Supports** (upside-down) |
| `04_Operator_Handle_RH` | PETG/ABS | 1 | **63.1 g** | 0.20 mm, 3–4 perimeters, 20% Gyroid, **No Supports** (upside-down) |
| `05_Tube_End_Cap` | TPU 95A | 2 | **4.5 g ea** | 0.15 mm, 3 perimeters, 20% Gyroid, **No Supports** |
| `06B_TPU_Seesaw_Base_Gasket` | TPU 85A/95A | 1 | **0.3 g** | 0.15 mm, 2 perimeters, 20% Gyroid |
| `06C_TPU_Seesaw_Seal_Pad` | TPU 85A/95A | 1 | **1.1 g** | 0.15 mm, **1 perimeter, 15% Gyroid** (soft foam-like cushion) |
| `07_TPU_Return_Bellows_Spring` | TPU 95A | 1 | **0.2 g** | 0.15 mm, 2 perimeters (0.85 mm elastic wall), **No Supports** |

### B. Purchased Parts (Included as Reference `.ipt` in Assembly)
- `Ref_Aluminum_Square_Tube_6061.ipt` — 1" × 1" × 4 ft (`25.4 × 25.4 × 1219.2 mm`, McMaster `6546K158`)
- `Ref_Suction_Cup_5427A642.ipt` (×12) — McMaster `5427A642` @ `92.5 mm` pitch (`X = 100.85..1118.35 mm`)
- `Ref_Cordless_Vacuum_Pump.ipt` — Cordless 4.5 kPa physical-button mini pump (e.g., **ETENWOLF AIR 3** or **FLEXTAIL Tiny Pump 2X**; update `PUMP_NOZZLE_OD` in `config.py` after caliper check)

### C. Standard Fasteners (Not Modeled in Assembly)
- **M4 × 12 mm SHCS** (×2): Secures `03A_Seesaw_Valve_Base` into aluminum tube top tapped holes.
- **M4 × 35 mm SHCS + M4 Hex Nuts** (×4): Clamps `04_Operator_Handle_LH` (×2) and `04_Operator_Handle_RH` (×2).
- **M3 × 25 mm SHCS + M3 Nyloc Nut** (×1): Seesaw fulcrum pivot pin.

---

## Re-generating After Caliper Check

```powershell
# 1. Regenerate Native Autodesk Inventor 2026 .ipt (12 files) & .iam + native interference check
cd C:\projects\3D\vacuum_gripper_cad\inventor_gen
python build_inventor_asm.py

# 2. Regenerate Prusa XL .stl, .step & 4-view preview PNG
cd C:\projects\3D\vacuum_gripper_cad
.\.venv\Scripts\python.exe verify_and_render.py
```
