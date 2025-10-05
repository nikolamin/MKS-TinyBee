# Movement Calibration Guide for MKS TinyBee

## Overview
Movement calibration ensures that when you command the printer to move a specific distance, it moves exactly that distance. This is critical for dimensional accuracy.

## Current Steps Per MM Settings
From your Configuration.h, the current settings are:
- X-axis: 80 steps/mm
- Y-axis: 80 steps/mm  
- Z-axis: 405 steps/mm
- Extruder: 450 steps/mm

## What You'll Need
- Ruler or calipers (digital calipers preferred)
- USB cable connected to computer
- Terminal software (Arduino IDE Serial Monitor, PuTTY, or Marlin's web interface)

## Step 1: Connect to Printer

### Option A: USB Serial Connection
1. Connect printer to computer via USB
2. Open Arduino IDE Serial Monitor (or equivalent)
3. Set baud rate to **115200**
4. You should see Marlin startup messages

### Option B: WiFi Connection
1. Find printer's IP address on your network
2. Open web browser to `http://[printer-ip]`
3. Use the terminal/console interface

## Step 2: Prepare for Calibration

Send these commands to prepare:
```gcode
G28        ; Home all axes
G90        ; Absolute positioning
M83        ; Relative extruder moves
G1 F3000   ; Set feedrate to 50mm/s
```

## Step 3: Calibrate X-Axis

1. **Mark starting position** on the X-axis (on the print head or frame)
2. **Command 100mm move**: `G1 X100`
3. **Measure actual distance moved** with ruler/calipers
4. **Calculate new steps**:
   ```
   New X Steps = Current Steps × (Commanded Distance / Actual Distance)
   New X Steps = 80 × (100 / [measured distance])
   ```
5. **Example**: If it moved 98mm instead of 100mm:
   ```
   New X Steps = 80 × (100 / 98) = 81.63
   ```

## Step 4: Calibrate Y-Axis

1. **Reset position**: `G28 X Y` or `G1 X0 Y0`
2. **Mark starting position** on Y-axis
3. **Command 100mm move**: `G1 Y100`
4. **Measure actual distance**
5. **Calculate new steps**:
   ```
   New Y Steps = 80 × (100 / [measured distance])
   ```

## Step 5: Calibrate Z-Axis

1. **Home Z-axis**: `G28 Z`
2. **Raise bed/lower nozzle**: `G1 Z10`
3. **Mark position** (use paper/feeler gauge at nozzle tip)
4. **Command 10mm move**: `G1 Z20` (now at 20mm total)
5. **Measure actual distance moved** (should be 10mm)
6. **Calculate new steps**:
   ```
   New Z Steps = 405 × (10 / [measured distance])
   ```

## Step 6: Update Steps Per MM

### Temporary Update (Lost on Restart)
```gcode
M92 X[new_x_steps] Y[new_y_steps] Z[new_z_steps]
```
Example: `M92 X81.63 Y79.5 Z402.1`

### Permanent Update (Saved to EEPROM)
```gcode
M92 X[new_x_steps] Y[new_y_steps] Z[new_z_steps]
M500   ; Save to EEPROM
```

## Step 7: Verify Calibration

Repeat the measurement tests:
1. `G28` (home all)
2. Test X: `G1 X100` - should move exactly 100mm
3. Test Y: `G1 Y100` - should move exactly 100mm  
4. Test Z: `G1 Z20` then `G1 Z30` - should move exactly 10mm

## Step 8: Extruder Calibration (Optional)

1. **Heat hotend**: `M104 S200` (adjust temperature for your filament)
2. **Mark filament** 120mm from extruder entry
3. **Extrude 100mm**: `G1 E100`
4. **Measure remaining distance** from mark to extruder
5. **Calculate**:
   ```
   Actual extruded = 120 - [measured distance]
   New E Steps = 450 × (100 / [actual extruded])
   ```
6. **Update**: `M92 E[new_e_steps]` then `M500`

## Current vs. Typical Values

| Axis | Current | Typical Range | Notes |
|------|---------|---------------|-------|
| X/Y  | 80      | 80-160       | Depends on pulley/belt ratio |
| Z    | 405     | 400-800      | Depends on lead screw pitch |
| E    | 450     | 90-800       | Varies greatly by extruder type |

## Common Issues

### X/Y Axes Wrong
- **Belt tension**: Too loose = inaccurate movement
- **Pulley slipping**: Check set screws on motor pulleys
- **Wrong pulley size**: 16-tooth vs 20-tooth makes big difference

### Z-Axis Wrong  
- **Lead screw pitch**: Common values are 2mm, 4mm, 8mm per revolution
- **Microstepping**: Usually 16x, sometimes 32x

### Values Way Off
- **Motor wiring**: If steps are 2x or 0.5x expected, check wiring
- **Driver microstepping**: Verify jumper settings on drivers

## G-Code Commands Reference

| Command | Description |
|---------|-------------|
| `M92`   | Set steps per mm |
| `M92`   | Display current steps per mm |
| `M500`  | Save settings to EEPROM |
| `M501`  | Load settings from EEPROM |
| `M502`  | Reset to firmware defaults |
| `M503`  | Display all settings |

## Pro Tips

1. **Use calipers**: Much more accurate than ruler
2. **Test longer distances**: 50-100mm moves show errors better than 10mm
3. **Check belt tension**: Should be tight but not over-tensioned  
4. **Verify after changes**: Always test after updating values
5. **Save incrementally**: Use `M500` after each axis to avoid losing work

## Safety Notes

- **Never exceed bed limits**: Be careful with large test moves
- **Watch for crashes**: Keep your finger near power switch
- **Heat extruder safely**: Only heat when calibrating extruder
- **Home after changes**: Always `G28` after major moves