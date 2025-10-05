#!/usr/bin/env python3
"""
E-Steps Calibration Tool
Calibrates the extruder steps per mm for accurate filament feeding
"""

import serial
import time
import sys

def connect_printer(port='/dev/cu.usbserial-1430', baudrate=115200, timeout=2):
    """Connect to the 3D printer"""
    try:
        ser = serial.Serial(port, baudrate, timeout=timeout)
        print(f"Connected to printer at {port}")
        print(f"Baudrate: {baudrate}")
        time.sleep(2)  # Wait for connection to stabilize
        return ser
    except Exception as e:
        print(f"Failed to connect: {e}")
        return None

def send_gcode(ser, command):
    """Send G-code command and get response"""
    if ser is None:
        return "Not connected"
    
    try:
        # Send command
        cmd = command.strip() + '\n'
        ser.write(cmd.encode())
        print(f"Sent: {command}")
        
        # Read response
        response_lines = []
        start_time = time.time()
        
        while time.time() - start_time < 5:  # 5 second timeout for heating
            if ser.in_waiting > 0:
                line = ser.readline().decode().strip()
                if line:
                    response_lines.append(line)
                    print(f"Recv: {line}")
                    
                    # Check for completion indicators
                    if 'ok' in line.lower() or 'error' in line.lower():
                        break
            time.sleep(0.1)
        
        return '\n'.join(response_lines)
    
    except Exception as e:
        print(f"Error sending command: {e}")
        return f"Error: {e}"

def get_current_esteps(ser):
    """Get current E-steps per mm"""
    print("Getting current E-steps...")
    response = send_gcode(ser, "M92")
    
    # Parse E-steps from response
    for line in response.split('\n'):
        if 'M92' in line and 'E' in line:
            try:
                # Extract E value from something like "M92 X80.00 Y80.00 Z405.00 E450.00"
                parts = line.split()
                for part in parts:
                    if part.startswith('E'):
                        return float(part[1:])
            except:
                pass
    
    return 450.0  # Default fallback

def calibrate_esteps(ser):
    """Guide user through E-steps calibration"""
    print("\n" + "="*60)
    print("           E-STEPS CALIBRATION PROCEDURE")
    print("="*60)
    
    # Get current E-steps
    current_esteps = get_current_esteps(ser)
    print(f"\nCurrent E-steps: {current_esteps} steps/mm")
    
    print("\n📋 PREPARATION STEPS:")
    print("1. Heat the hotend to printing temperature")
    print("2. Load filament into the extruder")
    print("3. Cut the filament flush at the extruder entrance")
    print("4. Mark the filament exactly 100mm from the extruder entrance")
    print("5. Use a ruler or caliper for accurate measurement")
    
    # Heat hotend
    temp = input("\n🔥 Enter hotend temperature (e.g., 200 for PLA, 240 for PETG): ").strip()
    if temp:
        try:
            temp_val = int(temp)
            if 150 <= temp_val <= 300:
                print(f"Heating hotend to {temp_val}°C...")
                send_gcode(ser, f"M104 S{temp_val}")
                print("Waiting for temperature...")
                send_gcode(ser, f"M109 S{temp_val}")  # Wait for temperature
            else:
                print("Temperature out of safe range. Skipping heating.")
        except:
            print("Invalid temperature. Skipping heating.")
    
    input("\n✅ Press Enter when preparation is complete...")
    
    # Set relative positioning for extruder
    print("\n🔧 Setting up extruder...")
    send_gcode(ser, "G90")  # Absolute positioning
    send_gcode(ser, "M83")  # Relative extruder moves
    
    # Extrude filament
    extrude_amount = 100  # mm
    print(f"\n🎯 EXTRUSION TEST:")
    print(f"The extruder will now feed {extrude_amount}mm of filament")
    print("Watch the mark you made on the filament")
    
    input("Press Enter to start extruding...")
    
    # Extrude slowly for accurate measurement
    print(f"Extruding {extrude_amount}mm at slow speed...")
    send_gcode(ser, f"G1 E{extrude_amount} F300")  # Slow extrusion (5mm/s)
    
    print("\n📏 MEASUREMENT:")
    print("1. Look at the mark you made on the filament")
    print("2. Measure how much filament was actually fed")
    print("3. If the mark moved INTO the extruder:")
    print("   - Measure from extruder entrance to the mark")
    print("   - ACTUAL = 100mm - measured_distance")
    print("4. If the mark is still OUTSIDE:")
    print("   - Measure from extruder entrance to the mark") 
    print("   - ACTUAL = 100mm - measured_distance")
    
    while True:
        try:
            actual = float(input(f"\n📐 Enter ACTUAL amount of filament extruded (mm): "))
            if 0 < actual <= 200:  # Reasonable range
                break
            else:
                print("Please enter a reasonable value between 0 and 200mm")
        except ValueError:
            print("Please enter a valid number")
    
    # Calculate new E-steps
    new_esteps = current_esteps * (extrude_amount / actual)
    
    print(f"\n📊 CALIBRATION RESULTS:")
    print(f"Commanded extrusion: {extrude_amount}mm")
    print(f"Actual extrusion: {actual}mm")
    print(f"Current E-steps: {current_esteps}")
    print(f"New E-steps: {new_esteps:.2f}")
    
    difference = ((actual - extrude_amount) / extrude_amount) * 100
    if abs(difference) < 2:
        print(f"✅ Calibration is very good! Only {abs(difference):.1f}% difference")
    elif abs(difference) < 5:
        print(f"⚠️  Calibration needs adjustment: {abs(difference):.1f}% difference")
    else:
        print(f"❌ Significant calibration needed: {abs(difference):.1f}% difference")
    
    # Update E-steps
    update = input(f"\n💾 Update E-steps from {current_esteps} to {new_esteps:.2f}? (y/n): ").lower().strip()
    
    if update == 'y':
        print("Updating E-steps...")
        send_gcode(ser, f"M92 E{new_esteps:.2f}")
        
        # Verify update
        send_gcode(ser, "M92")
        
        save = input("\n💽 Save to EEPROM? (y/n): ").lower().strip()
        if save == 'y':
            print("Saving to EEPROM...")
            send_gcode(ser, "M500")
            print("✅ E-steps calibration saved!")
        else:
            print("⚠️  Changes are temporary until saved with M500")
    
    # Cool down
    cooldown = input("\n🧊 Turn off hotend? (y/n): ").lower().strip()
    if cooldown == 'y':
        print("Cooling down hotend...")
        send_gcode(ser, "M104 S0")

def main():
    print("=== E-Steps Calibration Tool ===")
    print("This tool will help you calibrate your extruder steps per mm")
    print("Make sure your printer is connected via USB and powered on.")
    
    # Connect to printer
    ser = connect_printer()
    if ser is None:
        sys.exit(1)
    
    try:
        # Initialize printer
        print("\nInitializing printer...")
        send_gcode(ser, "G28")  # Home all axes
        
        # Main calibration
        calibrate_esteps(ser)
        
    except KeyboardInterrupt:
        print("\n\nCalibration interrupted by user")
        # Try to turn off hotend safely
        try:
            send_gcode(ser, "M104 S0")
            print("Hotend turned off")
        except:
            pass
    
    finally:
        if ser:
            ser.close()
            print("\nConnection closed")

if __name__ == "__main__":
    main()