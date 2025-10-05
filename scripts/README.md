# MKS TinyBee Calibration and Diagnostic Scripts

This directory contains Python scripts for calibrating and testing the MKS TinyBee 3D printer.

## 🔧 Calibration Scripts

### Core Calibration
- **`full_calibration.py`** - Complete printer calibration suite (X/Y/Z/E steps + PID tuning)
- **`printer_calibration.py`** - Comprehensive calibration with guided steps
- **`advanced_calibration.py`** - Advanced calibration with multiple test patterns

### Individual Calibration
- **`e_steps_calibration.py`** - Extruder steps per mm calibration
- **`z_axis_test.py`** - Z-axis movement and steps calibration
- **`update_steps.py`** - Update axis steps per unit values

### Verification
- **`verify_calibration.py`** - Verify current calibration settings
- **`final_verification_test.py`** - Final test after calibration
- **`simple_verify.py`** - Simple movement verification

## 🔍 Diagnostic Scripts

### Hardware Testing
- **`test_connection.py`** - Test printer connection and basic communication
- **`fan_diagnostic.py`** - Diagnose and test fan functionality (used to fix part cooling fan)
- **`test_fan_fix.py`** - Test the fan pin fix after firmware update

### Configuration
- **`load_firmware_defaults.py`** - Load default firmware settings
- **`calibrate_printer.py`** - Interactive printer calibration assistant

## 📋 Usage Instructions

1. **Connection Test**: Start with `test_connection.py` to verify printer communication
2. **Full Calibration**: Run `full_calibration.py` for complete setup
3. **Individual Tests**: Use specific scripts for targeted calibration
4. **Verification**: Always run verification scripts after calibration

## 🔌 Requirements

All scripts require:
- Python 3.x
- `pyserial` library (`pip install pyserial`)
- MKS TinyBee connected via USB

## ⚙️ Hardware Notes

These scripts are specifically designed for the MKS TinyBee ESP32-based 3D printer board with the following configuration:
- X/Y axes: 80 steps/mm
- Z axis: ~405 steps/mm (calibrated)
- E axis: ~416.67 steps/mm (calibrated)
- Fan pin fix applied (FAN_PIN=148, FAN1_PIN=147)

## 🚨 Safety

Always ensure:
- Printer is properly connected and powered
- Bed and nozzle are at safe temperatures
- Adequate clearance for movement tests
- Emergency stop is accessible

## 📝 Generated

These scripts were generated during the MKS TinyBee calibration and fan fix process.