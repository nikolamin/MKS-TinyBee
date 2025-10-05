# MKS TinyBee Documentation

This directory contains all documentation related to the MKS TinyBee 3D printer setup, calibration, and troubleshooting.

## 📘 Official Documentation

### User Manuals
- **`MKS TinyBee V1.0 User Manual.pdf`** - Complete official user manual from MKS
- **`MKS TINYBEE V1.0 using serial screen tutorial.pdf`** - Tutorial for serial communication setup

## 🔧 Hardware & Wiring

- **`LCD_Wiring_Diagram.md`** - LCD display connection diagrams and pinouts
- **`Pin_Test_Instructions.md`** - Instructions for testing hardware pins and connections

## ⚙️ Configuration & Setup

- **`ESP3D_DISABLED_SUMMARY.md`** - Summary of disabled ESP3D/WiFi features and rationale
- **`Movement_Calibration_Guide.md`** - Step-by-step movement and calibration procedures

## 🛠️ Related Resources

For calibration and diagnostic scripts, see the [`scripts/` directory](../scripts/).

For firmware source code and configuration files, see the [`firmware/` directory](../firmware/).

## 📋 Quick Reference

### Key Hardware Specs
- **Board**: MKS TinyBee (ESP32-based)
- **Stepper Drivers**: A4988 compatible
- **Communication**: USB Serial (115200 baud)
- **Power**: 12V/24V compatible

### Calibrated Values
- **X/Y Axis**: 80 steps/mm
- **Z Axis**: 405 steps/mm (calibrated)
- **Extruder**: 416.67 steps/mm (calibrated)
- **Fan Pins**: FAN_PIN=148 (part cooling), FAN1_PIN=147 (hotend)

### Important Notes
- ⚠️ ESP3D/WiFi features are disabled in firmware
- ⚠️ MKS LCD requires ESP3D - currently disabled
- ✅ Fan pin assignment has been corrected in firmware
- ✅ All calibration values have been tested and verified

## 🔄 Document Updates

All documentation reflects the current state of the MKS TinyBee configuration after calibration and fan pin fixes.