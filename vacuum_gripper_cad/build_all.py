"""
Master Build & Export Script (Rev 2.0 — Separated Pump Mount + Seesaw Push-to-Open Purge Valve).

Exports individual print-bed-oriented STL & STEP files + Full Assembly STEP in ./output/.
"""

import time
import cadquery as cq

import config as cfg
import hardware
from parts import manifold, docking_sleeve, seesaw_valve, handles, end_cap, tpu_seals_and_spring


def build_all_components():
    t0 = time.perf_counter()
    print("=" * 80)
    print(" Building Manual Vacuum Gripper Bar — Rev 2.0 (Separated Pump + Seesaw Valve)")
    print(f" Tube: {cfg.TUBE_OD}x{cfg.TUBE_OD}x{cfg.TUBE_LENGTH} mm | 12x Cups ({cfg.CUP_MCMASTER_PN}) @ {cfg.CUP_PITCH} mm")
    print(f" Pump Mount: X = {cfg.X_CENTER:.1f} mm (Low-profile Z = {cfg.PUMP_BASE_Z:.1f} mm)")
    print(f" Seesaw Purge Valve: X = {cfg.PURGE_VALVE_X:.1f} mm (22x22 mm = 484 mm², beside RH Handle)")
    print("=" * 80)

    print("[1/8] Building reference aluminum tube (dual top ports: Pump Slot + Purge Port)...")
    hw_tube = hardware.build_aluminum_tube()

    print("[2/8] Building 12x suction cup array...")
    hw_cups = hardware.build_suction_cup_array()

    print("[3/8] Building ETENWOLF AIR 3 pump dummy...")
    hw_pump_asm = hardware.build_pump_dummy().translate((cfg.X_CENTER, 0.0, cfg.PUMP_BASE_Z))

    print("[4/8] Building 01_Center_Manifold_Body (Simplified Pump Mount) & 02_TPU_Docking_Sleeve...")
    p01_local = manifold.build_center_manifold()
    p01_asm = p01_local.translate((cfg.X_CENTER, 0.0, 0.0))
    p01_print = manifold.orient_for_print(p01_local)

    p02_local = docking_sleeve.build_tpu_docking_sleeve()
    p02_asm = p02_local.translate((cfg.X_CENTER, 0.0, 0.0))
    p02_print = docking_sleeve.orient_for_print(p02_local)

    print("[5/8] Building 03A_Seesaw_Valve_Base (Separated Purge Base at X = 702.0 mm)...")
    p03a_local = seesaw_valve.build_seesaw_valve_base()
    p03a_asm = p03a_local.translate((cfg.PURGE_VALVE_X, 0.0, 0.0))
    p03a_print = seesaw_valve.orient_base_for_print(p03a_local)

    print("[6/8] Building 03B_Seesaw_Purge_Lever (Push-Down Thumb Rocker)...")
    p03b_local = seesaw_valve.build_seesaw_purge_lever()
    p03b_asm = p03b_local.translate((cfg.PURGE_VALVE_X, 0.0, 0.0))
    p03b_print = seesaw_valve.orient_lever_for_print(p03b_local)

    print("[7/8] Building 04_Operator_Handle_LH & 04_Operator_Handle_RH...")
    p04_lh_local = handles.build_handle_lh()
    p04_lh_asm = p04_lh_local.translate((cfg.HANDLE_LH_X, 0.0, 0.0))
    p04_lh_print = handles.orient_for_print(p04_lh_local)

    p04_rh_local = handles.build_handle_rh()
    p04_rh_asm = p04_rh_local.translate((cfg.HANDLE_RH_X, 0.0, 0.0))
    p04_rh_print = handles.orient_for_print(p04_rh_local)

    print("[8/9] Building 05_Tube_End_Cap (x2)...")
    p05_print = end_cap.orient_for_print(end_cap.build_tube_end_cap())
    p05_left_asm = (
        p05_print
        .rotate((0, 0, 0), (0, 1, 0), 90.0)
        .translate((-cfg.END_CAP_FLANGE_THK, 0.0, 0.0))
    )
    p05_right_asm = (
        p05_print
        .rotate((0, 0, 0), (0, 1, 0), -90.0)
        .translate((cfg.TUBE_LENGTH + cfg.END_CAP_FLANGE_THK, 0.0, 0.0))
    )

    print("[9/9] Building 3D-printable TPU Gaskets (06A/06B), Seal Pad (06C) & Bellows Return Spring (07)...")
    p06a_local = tpu_seals_and_spring.build_pump_manifold_gasket()
    p06a_asm = p06a_local.translate((cfg.X_CENTER, 0.0, 0.0))
    p06a_print = tpu_seals_and_spring.orient_flat_on_z0(p06a_local)

    p06b_local = tpu_seals_and_spring.build_seesaw_base_gasket()
    p06b_asm = p06b_local.translate((cfg.PURGE_VALVE_X, 0.0, 0.0))
    p06b_print = tpu_seals_and_spring.orient_flat_on_z0(p06b_local)

    p06c_local = tpu_seals_and_spring.build_seesaw_seal_pad()
    p06c_asm = p06c_local.translate((cfg.PURGE_VALVE_X, 0.0, 0.0))
    p06c_print = tpu_seals_and_spring.orient_seal_pad_for_print(p06c_local)

    p07_local = tpu_seals_and_spring.build_return_bellows_spring()
    p07_asm = p07_local.translate((cfg.PURGE_VALVE_X, 0.0, 0.0))
    p07_print = tpu_seals_and_spring.orient_flat_on_z0(p07_local)

    print(f"All solids generated in {time.perf_counter() - t0:.2f} s.\n")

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
                "name": "03A_Seesaw_Valve_Base",
                "material": "PETG/ABS",
                "density": cfg.DENSITY_PETG,
                "qty": 1,
                "print_wp": p03a_print,
                "asm_wps": [("03A_Seesaw_Valve_Base", p03a_asm)],
                "color": cq.Color(0.10, 0.68, 0.78, 1.0),
            },
            {
                "name": "03B_Seesaw_Purge_Lever",
                "material": "PETG/ABS",
                "density": cfg.DENSITY_PETG,
                "qty": 1,
                "print_wp": p03b_print,
                "asm_wps": [("03B_Seesaw_Purge_Lever", p03b_asm)],
                "color": cq.Color(0.88, 0.18, 0.18, 1.0),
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
            {
                "name": "06A_TPU_Pump_Manifold_Gasket",
                "material": "TPU 85A",
                "density": cfg.DENSITY_TPU,
                "qty": 1,
                "print_wp": p06a_print,
                "asm_wps": [("06A_TPU_Pump_Manifold_Gasket", p06a_asm)],
                "color": cq.Color(0.95, 0.78, 0.12, 1.0),
            },
            {
                "name": "06B_TPU_Seesaw_Base_Gasket",
                "material": "TPU 85A",
                "density": cfg.DENSITY_TPU,
                "qty": 1,
                "print_wp": p06b_print,
                "asm_wps": [("06B_TPU_Seesaw_Base_Gasket", p06b_asm)],
                "color": cq.Color(0.95, 0.78, 0.12, 1.0),
            },
            {
                "name": "06C_TPU_Seesaw_Seal_Pad",
                "material": "TPU 85A",
                "density": cfg.DENSITY_TPU,
                "qty": 1,
                "print_wp": p06c_print,
                "asm_wps": [("06C_TPU_Seesaw_Seal_Pad", p06c_asm)],
                "color": cq.Color(0.95, 0.78, 0.12, 1.0),
            },
            {
                "name": "07_TPU_Return_Bellows_Spring",
                "material": "TPU 95A",
                "density": cfg.DENSITY_TPU,
                "qty": 1,
                "print_wp": p07_print,
                "asm_wps": [("07_TPU_Return_Bellows_Spring", p07_asm)],
                "color": cq.Color(0.82, 0.36, 0.90, 1.0),
            },
        ],
    }


def export_all(data: dict):
    cfg.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    # Remove superseded Rev 1 flapper files if present
    for old_name in ("03_Purge_Flapper_Door.stl", "03_Purge_Flapper_Door.step"):
        old_p = cfg.OUTPUT_DIR / old_name
        if old_p.exists():
            old_p.unlink()

    print("Exporting individual 3D-printable STL & STEP files...")
    for part in data["printed"]:
        name = part["name"]
        wp = part["print_wp"]
        stl_path = cfg.OUTPUT_DIR / f"{name}.stl"
        step_path = cfg.OUTPUT_DIR / f"{name}.step"
        cq.exporters.export(wp, str(stl_path), tolerance=0.05, angularTolerance=0.1)
        cq.exporters.export(wp, str(step_path))
        print(f"  -> {stl_path.name}  &  {step_path.name}")

    print("Exporting 00_Full_Gripper_Assembly.step...")
    assy = cq.Assembly(name="M10_Solar_Vacuum_Gripper_Assembly_Rev2")
    assy.add(data["hardware"]["Aluminum_Tube"], name="Ref_Aluminum_Square_Tube_6061", color=cq.Color(0.76, 0.78, 0.80, 1.0))
    assy.add(data["hardware"]["Suction_Cups_12x"], name=f"Ref_Suction_Cups_12x_{cfg.CUP_MCMASTER_PN}", color=cq.Color(0.22, 0.22, 0.25, 1.0))
    assy.add(data["hardware"]["ETENWOLF_AIR3_Pump"], name="Ref_ETENWOLF_AIR3_Pump", color=cq.Color(0.32, 0.34, 0.38, 1.0))

    for part in data["printed"]:
        for inst_name, wp_asm in part["asm_wps"]:
            assy.add(wp_asm, name=inst_name, color=part["color"])

    assy_path = cfg.OUTPUT_DIR / "00_Full_Gripper_Assembly.step"
    assy.export(str(assy_path))
    print(f"  -> {assy_path.name} saved successfully!\n")


if __name__ == "__main__":
    components = build_all_components()
    export_all(components)
