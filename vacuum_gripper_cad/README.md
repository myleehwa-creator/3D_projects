# M10 Half-Cut 12-Cell Solar PV String — Manual Vacuum Gripper Bar (Rev 2.1, Prusa XL Ready)

Parametric 3D CAD project available in **both Native Autodesk Inventor 2026 (`.ipt`/`.iam` with live `fx` UserParameters & full feature history)** and **Python CadQuery (`.stl`/`.step`)**.

**100% 3D-Printable on a Prusa XL (`360 × 360 mm`)**: Aside from the 6061 aluminum square pipe, 12 suction cups (`McMaster 5427A642`), blower pump, and standard M3/M4 hardware, **every single part — including all gaskets, the soft valve seal pad, and the elastic return bellows spring — is modeled and 3D-printable in PETG & TPU!**

---

## Complete Parts List (BOM)

### A. 3D-Printable Parts — Prusa XL (11 Unique Parts / 12 Pieces, ~185.7 g Total)

| File | Material | Qty | Print Bed Orientation | PrusaSlicer XL Recommended Settings |
| :--- | :---: | :---: | :--- | :--- |
| `01_Center_Manifold_Body` | PETG/ABS | 1 | Flat `+Y` rear face down | 0.20 mm, 4 perimeters, 25% Gyroid, **No Supports** |
| `02_TPU_Docking_Sleeve` | TPU 95A | 1 | Inverted on `Ø31 mm` flange | 0.15 mm, 4 perimeters (solid walls), **No Supports** |
| `03A_Seesaw_Valve_Base` | PETG/ABS | 1 | Flat `+Y` rear face down | 0.20 mm, 4 perimeters, 25% Gyroid, **No Supports** |
| `03B_Seesaw_Purge_Lever` | PETG/ABS | 1 | Inverted on flat top face | 0.20 mm, 4 perimeters, 30% Gyroid, **No Supports** |
| `04_Operator_Handle_LH` | PETG/ABS | 1 | Inverted on flat `Ø29 mm` pommel | 0.20 mm, 3–4 perimeters, 20% Gyroid, **No Supports** |
| `04_Operator_Handle_RH` | PETG/ABS | 1 | Inverted on flat `Ø29 mm` pommel | 0.20 mm, 3–4 perimeters, 20% Gyroid, **No Supports** |
| `05_Tube_End_Cap` | TPU 95A | 2 | Flat `25.4×25.4 mm` flange down | 0.15 mm, 3 perimeters, 20% Gyroid, **No Supports** |
| `06A_TPU_Pump_Manifold_Gasket` | TPU 85A/95A | 1 | Flat bottom down | 0.15 mm, 2 perimeters, 20% Gyroid (soft compression) |
| `06B_TPU_Seesaw_Base_Gasket` | TPU 85A/95A | 1 | Flat bottom down | 0.15 mm, 2 perimeters, 20% Gyroid (soft compression) |
| `06C_TPU_Seesaw_Seal_Pad` | TPU 85A/95A | 1 | Flat back down (relief UP) | 0.15 mm, **1 perimeter, 15% Gyroid** (foam-like softness!) |
| `07_TPU_Return_Bellows_Spring` | TPU 95A | 1 | Upright on flat base | 0.15 mm, 2 perimeters (0.85 mm elastic wall), **No Supports** |

### B. Purchased Mechanical & Pneumatic Parts (Included as Reference `.ipt` in Assembly)
- `Ref_Aluminum_Square_Tube_6061.ipt` — 1" × 1" × 4 ft (`25.4 × 25.4 × 1219.2 mm`, `3.175 mm` wall, McMaster `6546K158`)
- `Ref_Suction_Cup_5427A642.ipt` (×12) — McMaster-Carr `5427A642` @ `92.5 mm` pitch (`X = 100.85..1118.35 mm`)
- `Ref_ETENWOLF_AIR3_Pump.ipt` — 4.5 kPa blower pump placeholder (update `PUMP_BODY`/`PUMP_NOZZLE_OD` in `config.py` for Nicetree `B0H2MR4M9J` or ETENWOLF AIR 3 after caliper check)

### C. Standard Fasteners (Not Modeled in Assembly)
- **M4 × 12 mm SHCS** (×4): Secures `01_Center_Manifold_Body` (×2) and `03A_Seesaw_Valve_Base` (×2) into aluminum tube top tapped holes.
- **M4 × 35 mm SHCS + M4 Hex Nuts** (×4): Clamps `04_Operator_Handle_LH` (×2) and `04_Operator_Handle_RH` (×2) split-clamps onto tube.
- **M3 × 25 mm SHCS + M3 Nyloc Nut** (×1): Seesaw fulcrum pivot pin joining `03A_Seesaw_Valve_Base` and `03B_Seesaw_Purge_Lever`.

---

## Re-generating After Caliper Measurements

```powershell
# 1. Regenerate Native Autodesk Inventor 2026 .ipt (14 files) & .iam + native interference check
cd C:\projects\3D\vacuum_gripper_cad\inventor_gen
python build_inventor_asm.py

# 2. Regenerate Prusa XL print-oriented .stl, .step & 4-view preview PNG
cd C:\projects\3D\vacuum_gripper_cad
.\.venv\Scripts\python.exe verify_and_render.py
```
