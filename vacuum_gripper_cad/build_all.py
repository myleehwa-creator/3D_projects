"""
Master Build & Export Script for the M10 Half-Cut 12-Cell Solar PV Manual Vacuum Gripper Bar.

Generates:
  - Individual 3D-printable parts (oriented flat on optimal print bed face for .stl, and clean .step):
      output/01_Center_Manifold_Body.{stl,step}
      output/02_TPU_Docking_Sleeve.{stl,step}
      output/03_Purge_Flapper_Door.{stl,step}
      output/04_Operator_Handle_LH.{stl,step}
      output/04_Operator_Handle_RH.{stl,step}
      output/05_Tube_End_Cap.{stl,step}
  - Complete color-coded CAD verification assembly:
      output/00_Full_Gripper_Assembly.step
"""

import time
import cadquery as cq

import config as cfg
import hardware
from parts import manifold, docking_sleeve, flapper_door, handles, end_cap


def build_all_components():
    """Builds all reference hardware and printed parts in both assembly and print-bed coordinates."""
    t0 = time.perf_counter()
    print("=" * 78)
    print(" Building Manual Vacuum Gripper Bar (M10 Half-Cut 12-Cell Solar PV String)")
    print(f" Tube: {cfg.TUBE_OD}x{cfg.TUBE_OD}x{cfg.TUBE_LENGTH} mm (wall {cfg.TUBE_WALL} mm)")
    print(f" Cups: {cfg.CUP_COUNT}x McMaster {cfg.CUP_MCMASTER_PN} @ {cfg.CUP_PITCH} mm pitch "
          f"(X = {cfg.CUP_X_POSITIONS[0]:.2f}..{cfg.CUP_X_POSITIONS[-1]:.2f} mm, {cfg.CUP_THREAD})")
    print(f" Pump: ETENWOLF AIR 3 {cfg.PUMP_BODY} mm (Nozzle OD={cfg.PUMP_NOZZLE_OD} mm, L={cfg.PUMP_NOZZLE_LEN} mm)")
    print("=" * 78)

    # 1. Reference Hardware (in global assembly coordinates)
    print("[1/7] Building reference aluminum square tube...")
    hw_tube = hardware.build_aluminum_tube()

    print("[2/7] Building 12x suction cup array...")
    hw_cups = hardware.build_suction_cup_array()

    print("[3/7] Building ETENWOLF AIR 3 pump dummy...")
    hw_pump_local = hardware.build_pump_dummy()
    hw_pump_asm = hw_pump_local.translate((cfg.X_CENTER, 0.0, cfg.PUMP_BASE_Z))

    # 2. Printable Parts (local -> assembly & print-bed oriented)
    print("[4/7] Building 01_Center_Manifold_Body & 02_TPU_Docking_Sleeve...")
    p01_local = manifold.build_center_manifold()
    p01_asm = p01_local.translate((cfg.X_CENTER, 0.0, 0.0))
    p01_print = manifold.orient_for_print(p01_local)

    p02_local = docking_sleeve.build_tpu_docking_sleeve()
    p02_asm = p02_local.translate((cfg.X_CENTER, 0.0, 0.0))
    p02_print = docking_sleeve.orient_for_print(p02_local)

    print("[5/7] Building 03_Purge_Flapper_Door...")
    p03_local = flapper_door.build_purge_flapper_door()
    p03_asm = p03_local.translate((cfg.X_CENTER, 0.0, 0.0))
    p03_print = flapper_door.orient_for_print(p03_local)

    print("[6/7] Building 04_Operator_Handle_LH & 04_Operator_Handle_RH...")
    p04_lh_local = handles.build_handle_lh()
    p04_lh_asm = p04_lh_local.translate((cfg.HANDLE_LH_X, 0.0, 0.0))
    p04_lh_print = handles.orient_for_print(p04_lh_local)

    p04_rh_local = handles.build_handle_rh()
    p04_rh_asm = p04_rh_local.translate((cfg.HANDLE_RH_X, 0.0, 0.0))
    p04_rh_print = handles.orient_for_print(p04_rh_local)

    print("[7/7] Building 05_Tube_End_Cap (x2)...")
    p05_print = end_cap.orient_for_print(end_cap.build_tube_end_cap())
    # Position Left End Cap (X = 0 end: flange X = -4..0, plug X = 0..+18)
    # Native cap has flange Z = 0..4, plug Z = 4..22 -> rotate +90° about Y maps +Z -> +X!
    p05_left_asm = (
        p05_print
        .rotate((0, 0, 0), (0, 1, 0), 90.0)
        .translate((-cfg.END_CAP_FLANGE_THK, 0.0, 0.0))
    )
    # Position Right End Cap (X = 1219.2 end: flange X = 1219.2..1223.2, plug X = 1201.2..1219.2)
    # Rotate -90° about Y maps +Z -> -X!
    p05_right_asm = (
        p05_print
        .rotate((0, 0, 0), (0, 1, 0), -90.0)
        .translate((cfg.TUBE_LENGTH + cfg.END_CAP_FLANGE_THK, 0.0, 0.0))
    )

    dt = time.perf_counter() - t0
    print(f"All solids generated in {dt:.2f} s.\n")

    return {
        "hardware": {
            "Aluminum_Tube": hw_tube,
            "Suction_Cups_12x": hw_cups,
            "ETENWOLF_AIR3_Pump": hw_pump_asm,
        },
        "printed": [
            {
                "name": "01_Center_Manifold_Body",
                "material": "PETG/ABS",
                "density": cfg.DENSITY_PETG,
                "qty": 1,
                "print_wp": p01_print,
                "asm_wps": [("01_Center_Manifold_Body", p01_asm)],
                "color": cq.Color(0.16, 0.45, 0.78, 1.0),
            },
            {
                "name": "02_TPU_Docking_Sleeve",
                "material": "TPU 95A",
                "density": cfg.DENSITY_TPU,
                "qty": 1,
                "print_wp": p02_print,
                "asm_wps": [("02_TPU_Docking_Sleeve", p02_asm)],
                "color": cq.Color(0.95, 0.45, 0.10, 1.0),
            },
            {
                "name": "03_Purge_Flapper_Door",
                "material": "PETG/ABS",
                "density": cfg.DENSITY_PETG,
                "qty": 1,
                "print_wp": p03_print,
                "asm_wps": [("03_Purge_Flapper_Door", p03_asm)],
                "color": cq.Color(0.85, 0.18, 0.18, 1.0),
            },
            {
                "name": "04_Operator_Handle_LH",
                "material": "PETG/ABS",
                "density": cfg.DENSITY_PETG,
                "qty": 1,
                "print_wp": p04_lh_print,
                "asm_wps": [("04_Operator_Handle_LH", p04_lh_asm)],
                "color": cq.Color(0.18, 0.62, 0.36, 1.0),
            },
            {
                "name": "04_Operator_Handle_RH",
                "material": "PETG/ABS",
                "density": cfg.DENSITY_PETG,
                "qty": 1,
                "print_wp": p04_rh_print,
                "asm_wps": [("04_Operator_Handle_RH", p04_rh_asm)],
                "color": cq.Color(0.18, 0.62, 0.36, 1.0),
            },
            {
                "name": "05_Tube_End_Cap",
                "material": "TPU 95A",
                "density": cfg.DENSITY_TPU,
                "qty": 2,
                "print_wp": p05_print,
                "asm_wps": [
                    ("05_Tube_End_Cap_LH", p05_left_asm),
                    ("05_Tube_End_Cap_RH", p05_right_asm),
                ],
                "color": cq.Color(0.95, 0.45, 0.10, 1.0),
            },
        ],
    }


def export_all(data: dict):
    """Exports individual print-oriented STL & STEP files plus the full assembly STEP."""
    cfg.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Exporting individual 3D-printable STL & STEP files...")

    for part in data["printed"]:
        name = part["name"]
        wp = part["print_wp"]
        stl_path = cfg.OUTPUT_DIR / f"{name}.stl"
        step_path = cfg.OUTPUT_DIR / f"{name}.step"
        cq.exporters.export(wp, str(stl_path), tolerance=0.05, angularTolerance=0.1)
        cq.exporters.export(wp, str(step_path))
        print(f"  -> {stl_path.name}  &  {step_path.name}")

    # Build full color-coded CAD Assembly STEP
    print("Exporting 00_Full_Gripper_Assembly.step...")
    assy = cq.Assembly(name="M10_Solar_Vacuum_Gripper_Assembly")
    assy.add(
        data["hardware"]["Aluminum_Tube"],
        name="Ref_Aluminum_Square_Tube_6061",
        color=cq.Color(0.76, 0.78, 0.80, 1.0),
    )
    assy.add(
        data["hardware"]["Suction_Cups_12x"],
        name=f"Ref_Suction_Cups_12x_{cfg.CUP_MCMASTER_PN}",
        color=cq.Color(0.22, 0.22, 0.25, 1.0),
    )
    assy.add(
        data["hardware"]["ETENWOLF_AIR3_Pump"],
        name="Ref_ETENWOLF_AIR3_Pump",
        color=cq.Color(0.32, 0.34, 0.38, 1.0),
    )

    for part in data["printed"]:
        for inst_name, wp_asm in part["asm_wps"]:
            assy.add(wp_asm, name=inst_name, color=part["color"])

    assy_path = cfg.OUTPUT_DIR / "00_Full_Gripper_Assembly.step"
    assy.export(str(assy_path))
    print(f"  -> {assy_path.name} saved successfully!\n")


if __name__ == "__main__":
    components = build_all_components()
    export_all(components)
