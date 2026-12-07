# M10 Half-Cut 12-Cell Solar PV String — Manual Vacuum Gripper Bar (Rev 2.0)

Parametric 3D CAD project available in **both Native Autodesk Inventor 2026 (`.ipt`/`.iam` with live `fx` UserParameters & full feature history)** and **Python CadQuery (`.stl`/`.step`)** for a lightweight (~183.8 g printed parts) manual vacuum gripper bar handling M10 Half-Cut 12-cell solar PV strings (~150 g) with a 4.5 kPa blower running continuously ON.

---

## Rev 2.0 Architecture — Separated Pump Mount + Seesaw Push-to-Open Purge Valve

1. **Dedicated Low-Profile Center Pump Mount (`X = 609.6 mm`)**:
   - `01_Center_Manifold_Body` (24.8 g): Compact `72 mm` saddle, `2.0 mm` EPDM gasket pocket, M4 counterbored flanges, low-profile `Z = 44 mm` docking neck (28 mm lower CG!), and a `Ø1.8 mm` rear motor-cooling bleed pinhole tuned for lightweight 4.5 kPa blowers.
   - `02_TPU_Docking_Sleeve` (3.5 g, TPU 95A): 3 circumferential airtight crush ribs (`0.35 mm` radial interference) for tool-less vertical pump plug-in & hot-swap.
2. **Separated Seesaw Push-to-Open Purge Valve (`X = 702.0 mm`, right beside RH Handle)**:
   - `03A_Seesaw_Valve_Base` (14.0 g): Dedicated `22 × 22 mm` (`484 mm²`) top purge port with `1.5 mm` raised sealing lip, bottom EPDM gasket pocket, twin M3 fulcrum clevis ears (`X_local = +19.5 mm`), and stepped right spring deck (`Z = 16.5 mm`) with `Ø8.5 mm` compression spring pocket.
   - `03B_Seesaw_Purge_Lever` (6.4 g): Inline `Y = 0` seesaw rocker (zero hinge twist torque!) with `25 × 25 × 2.0 mm` bottom foam pad recess and a wide right thumb-press paddle right next to the RH grip. Press **DOWN (`-Z`)** with your right thumb → rocks `>22°` around the M3 fulcrum → pops the foam sealing pad straight **UP (`+Z`)** to drop vacuum below `0.1 kPa` in `<0.1 s`. Release thumb → compression spring snaps closed.
3. **Sleek Symmetric Operator Handles (`X = 609.6 ± 150.0 mm`)**:
   - `04_Operator_Handle_LH` & `04_Operator_Handle_RH` (63.1 g ea): Contoured `Ø28 mm × 110 mm` ergonomic grips with outward-offset M4 split-clamp pinch jaws clearing adjacent Ø20 mm suction cups (#5 & #8) by `>2.7 mm`.
4. **Airtight Tube End Caps (×2)**:
   - `05_Tube_End_Cap` (4.5 g ea, TPU 95A): `25.4 × 25.4 × 4.0 mm` flush outer flange, `2.0 mm` tip lead-in chamfer, two `0.4 mm` perimeter sealing ribs.

---

## Project Layout

```
vacuum_gripper_cad/
├── config.py                      # Single source of truth for all dimensions & tolerances
├── hardware.py                    # Reference tube (dual top ports), 12x cups (5427A642), pump dummy
├── parts/                         # CadQuery parametric 3D-printable part modules
│   ├── manifold.py                # 01_Center_Manifold_Body (Simplified Pump Mount)
│   ├── docking_sleeve.py          # 02_TPU_Docking_Sleeve
│   ├── seesaw_valve.py            # 03A_Seesaw_Valve_Base & 03B_Seesaw_Purge_Lever
│   ├── handles.py                 # 04_Operator_Handle_LH & 04_Operator_Handle_RH
│   └── end_cap.py                 # 05_Tube_End_Cap
├── inventor_gen/                  # Native Autodesk Inventor 2026 COM API scripts (pywin32)
│   ├── inv_helpers.py
│   ├── build_inventor_parts.py    # Generates 10 native .ipt parts with live fx parameters
│   └── build_inventor_asm.py      # Assembles 00_Full_Gripper_Assembly.iam + AnalyzeInterference()
├── inventor/                      # Native Autodesk Inventor 2026 CAD (.iam + 10 .ipt files)
└── output/                        # Bed-oriented .stl, .step, 00_Full_Gripper_Assembly.step & preview PNG
```

---

## Re-generating After Caliper Measurements (Pump Nozzle / Cup Thread)

Edit `PUMP_BODY`, `PUMP_NOZZLE_OD`, `PUMP_NOZZLE_LEN`, or `CUP_THREAD` in `config.py`, then run:

```powershell
# 1. Regenerate Native Autodesk Inventor 2026 .ipt & .iam + native interference check
cd C:\projects\3D\vacuum_gripper_cad\inventor_gen
python build_inventor_asm.py

# 2. Regenerate print-oriented .stl, .step & 4-view preview PNG
cd C:\projects\3D\vacuum_gripper_cad
.\.venv\Scripts\python.exe verify_and_render.py
```
