# M10 Half-Cut 12-Cell Solar PV String — Manual Vacuum Gripper Bar (Parametric CadQuery CAD)

Parametric 3D CAD project built with Python + CadQuery for a lightweight (~192 g printed parts) manual vacuum gripper bar designed to lift and place M10 Half-Cut 12-cell solar PV strings (~150 g) using an **ETENWOLF AIR 3** blower running continuously ON with a fast-acting **484 mm² thumb-actuated vacuum purge flapper**.

---

## Project Layout

```
vacuum_gripper_cad/
├── .venv/                         # Local Python 3.13 venv with cadquery, matplotlib, numpy
├── config.py                      # Top-level parametric dimensions & fit tolerances
├── hardware.py                    # Reference aluminum tube, 12x cups (5427A642), ETENWOLF AIR 3 dummy
├── parts/
│   ├── manifold.py                # 01_Center_Manifold_Body (PETG/ABS)
│   ├── docking_sleeve.py          # 02_TPU_Docking_Sleeve (TPU 95A)
│   ├── flapper_door.py            # 03_Purge_Flapper_Door (PETG/ABS)
│   ├── handles.py                 # 04_Operator_Handle_LH & 04_Operator_Handle_RH (PETG/ABS)
│   └── end_cap.py                 # 05_Tube_End_Cap x2 (TPU 95A)
├── build_all.py                   # Builds & exports all STL + STEP files (CadQuery)
├── verify_and_render.py           # Full build + automated interference/mass checks + 4-view PNG render
├── inventor_gen/                  # Native Autodesk Inventor 2026 COM API scripts (pywin32)
│   ├── inv_helpers.py             # Inventor COM helpers (WorkPlanes, UserParameters fx, Sketches, Features)
│   ├── build_inventor_parts.py    # Generates 9 native parametric .ipt files with full feature trees
│   └── build_inventor_asm.py      # Assembles 00_Full_Gripper_Assembly.iam + native AnalyzeInterference()
├── inventor/                      # Native Autodesk Inventor 2026 CAD files (.ipt & .iam)
│   ├── 00_Full_Gripper_Assembly.iam
│   ├── 01_Center_Manifold_Body.ipt
│   ├── 02_TPU_Docking_Sleeve.ipt
│   ├── 03_Purge_Flapper_Door.ipt
│   ├── 04_Operator_Handle_LH.ipt
│   ├── 04_Operator_Handle_RH.ipt
│   ├── 05_Tube_End_Cap.ipt
│   ├── Ref_Aluminum_Square_Tube_6061.ipt
│   ├── Ref_Suction_Cup_5427A642.ipt
│   └── Ref_ETENWOLF_AIR3_Pump.ipt
└── output/
    ├── 00_Full_Gripper_Assembly.step
    ├── 01_Center_Manifold_Body.{stl,step}
    ├── 02_TPU_Docking_Sleeve.{stl,step}
    ├── 03_Purge_Flapper_Door.{stl,step}
    ├── 04_Operator_Handle_LH.{stl,step}
    ├── 04_Operator_Handle_RH.{stl,step}
    ├── 05_Tube_End_Cap.{stl,step}
    └── assembly_preview.png
```

---

## Key Design Notes

- **12-Cup Cell Pitch**: 12 suction cups (`McMaster 5427A642`, toggleable `G1/8` / `M5` in `config.py`) spaced at `CUP_PITCH = 92.5 mm` (`11 × 92.5 = 1017.5 mm` center-to-center span; `X = 100.85 mm` to `1118.35 mm`, centered symmetrically on the `1219.2 mm` / 4 ft 6061 tube).
  - *Tip*: Drop McMaster's official `5427A642.STEP` into the project root to automatically replace the parametric Ø20 mm bellows placeholder in `00_Full_Gripper_Assembly.step`.
- **Handle-to-Cup Clearance**: Because cups #5 (`470.85 mm`) and #8 (`748.35 mm`) sit only `11.25 mm` inward from the handles (`X = 459.6 mm` & `759.6 mm`), each split-clamp lower pinch jaw (with twin M4 bolts + captive hex nut traps) is engineered onto the outward half of the saddle, providing `>2.7 mm` clearance to the adjacent Ø20 mm bellows cups.
- **Fast Vacuum-Break Kinematics**:
  - `22.0 × 22.0 mm` (`484 mm²`) front purge window with `1.5 mm` raised sealing lip seating into a `25 × 25 × 2.0 mm` recess holding a `3.0 mm` soft silicone/EPDM foam pad.
  - Pushing the RH thumb paddle forward (`+Y`) by ~5.5 mm swings the flapper door open `>22°` (`-Y`), cracking the plenum open cleanly below the pump envelope (`Z = 75 mm`) while the permanent `Ø2.2 mm` rear motor-cooling bleed hole prevents dead-heading the 40W impeller when all 12 cups seal.
- **Support-Free 3D Print Orientation**: Every `.stl` is pre-oriented flat on its optimal bed face (`zmin = 0.00 mm`):
  - `01_Center_Manifold_Body`: flat rear face (`+Y`) down — sealing lip & clevis ears print straight up with zero overhangs.
  - `02_TPU_Docking_Sleeve`: inverted on `Ø31 mm` top flange — 100% support-free.
  - `03_Purge_Flapper_Door`: flat outer face down — foam recess faces up & lever arm layers run longitudinally for max stiffness.
  - `04_Operator_Handle_LH/RH`: inverted on flat `Ø29 mm` pommel top — tube saddle opens straight up, 100% support-free.
  - `05_Tube_End_Cap` (x2): flat `25.4 × 25.4 mm` outer flange down — 100% support-free.

---

## Re-generating After Caliper Measurements

1. Edit `PUMP_NOZZLE_OD`, `PUMP_NOZZLE_LEN`, `CUP_THREAD`, or `PRINT_CLEARANCE` in `config.py`.
2. Run:
   ```powershell
   .\.venv\Scripts\python.exe verify_and_render.py
   ```
