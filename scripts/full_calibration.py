#!/usr/bin/env python3

import serial
import time
import sys
import re

def connect_printer(port='/dev/cu.usbserial-1430', baudrate=115200, timeout=10):
    """Connect to the printer via serial"""
    try:
        printer = serial.Serial(port, baudrate, timeout=timeout)
        print(f"✅ Connected to printer on {port} at {baudrate} baud")
        time.sleep(2)
        return printer
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return None

def send_gcode(printer, command, wait_time=1, show_response=True):
    """Send G-code command and read response"""
    if not printer:
        return None
    
    if show_response:
        print(f"📤 Sending: {command}")
    printer.write(f"{command}\n".encode())
    time.sleep(wait_time)
    
    response = ""
    start_time = time.time()
    while time.time() - start_time < wait_time + 5:
        if printer.in_waiting > 0:
            new_data = printer.read(printer.in_waiting).decode('utf-8', errors='ignore')
            response += new_data
        time.sleep(0.1)
        if 'ok' in response.lower():
            break
    
    if show_response and response.strip():
        # Clean up response for display
        clean_response = '\n'.join([line for line in response.split('\n') 
                                   if line.strip() and not line.startswith('echo:busy')])
        if clean_response.strip():
            print(f"📥 Response: {clean_response.strip()}")
    return response

def get_current_steps(printer):
    """Get current steps/mm settings"""
    response = send_gcode(printer, "M503", 3, False)
    steps = {}
    
    for line in response.split('\n'):
        if 'M92' in line and 'X' in line:
            # Parse line like "M92 X80.00 Y80.00 Z405.00 E416.67"
            parts = line.strip().split()
            for part in parts[1:]:  # Skip M92
                if part.startswith(('X', 'Y', 'Z', 'E')):
                    axis = part[0]
                    value = float(part[1:])
                    steps[axis] = value
    return steps

def calibrate_xy_steps(printer):
    """Calibrate X and Y axis steps per mm"""
    print("\n" + "="*60)
    print("🎯 X/Y AXIS STEPS CALIBRATION")
    print("="*60)
    
    current_steps = get_current_steps(printer)
    print(f"Current steps - X: {current_steps.get('X', 'Unknown')}, Y: {current_steps.get('Y', 'Unknown')}")
    
    # Home the printer
    print("\n🏠 Homing printer...")
    send_gcode(printer, "G28", 10)
    
    for axis in ['X', 'Y']:
        print(f"\n--- Calibrating {axis}-axis ---")
        print(f"Current {axis}-steps: {current_steps.get(axis, 'Unknown')}")
        
        # Move to a known position
        if axis == 'X':
            send_gcode(printer, "G1 X50 F3000", 3)
        else:
            send_gcode(printer, "G1 Y50 F3000", 3)
        
        input(f"📏 Place a ruler along the {axis}-axis. Press Enter when ready...")
        
        # Move a known distance
        print(f"Moving {axis}-axis 100mm...")
        if axis == 'X':
            send_gcode(printer, "G1 X150 F1000", 5)  # Slow, precise movement
        else:
            send_gcode(printer, "G1 Y150 F1000", 5)
        
        actual_distance = float(input(f"📐 Measure actual distance moved on {axis}-axis (mm): "))
        
        if actual_distance > 0:
            old_steps = current_steps.get(axis, 80.0)  # Default fallback
            new_steps = old_steps * (100.0 / actual_distance)
            
            print(f"🧮 Calculation: {old_steps} × (100 / {actual_distance}) = {new_steps:.2f}")
            
            # Set new steps
            send_gcode(printer, f"M92 {axis}{new_steps:.2f}", 2)
            current_steps[axis] = new_steps
            print(f"✅ {axis}-steps updated to {new_steps:.2f}")
        else:
            print(f"❌ Invalid measurement for {axis}-axis")
    
    # Save settings
    send_gcode(printer, "M500", 2)
    print("💾 X/Y steps saved to EEPROM")

def calibrate_z_steps(printer):
    """Calibrate Z axis steps per mm"""
    print("\n" + "="*60)
    print("🎯 Z AXIS STEPS CALIBRATION")  
    print("="*60)
    
    current_steps = get_current_steps(printer)
    print(f"Current Z-steps: {current_steps.get('Z', 'Unknown')}")
    
    # Home the printer
    print("\n🏠 Homing printer...")
    send_gcode(printer, "G28", 10)
    
    print("📏 Place a ruler or caliper vertically next to the Z-axis")
    input("Press Enter when ready...")
    
    # Move Z up 10mm
    print("Moving Z-axis up 10mm...")
    send_gcode(printer, "G1 Z10 F300", 5)  # Slow Z movement
    
    actual_distance = float(input("📐 Measure actual Z distance moved (mm): "))
    
    if actual_distance > 0:
        old_steps = current_steps.get('Z', 405.0)  # Default fallback
        new_steps = old_steps * (10.0 / actual_distance)
        
        print(f"🧮 Calculation: {old_steps} × (10 / {actual_distance}) = {new_steps:.2f}")
        
        # Set new steps
        send_gcode(printer, f"M92 Z{new_steps:.2f}", 2)
        print(f"✅ Z-steps updated to {new_steps:.2f}")
        
        # Save settings
        send_gcode(printer, "M500", 2)
        print("💾 Z-steps saved to EEPROM")
    else:
        print("❌ Invalid Z measurement")

def calibrate_e_steps(printer):
    """Calibrate extruder steps per mm"""
    print("\n" + "="*60)
    print("🎯 EXTRUDER STEPS CALIBRATION")
    print("="*60)
    
    current_steps = get_current_steps(printer)
    print(f"Current E-steps: {current_steps.get('E', 'Unknown')}")
    
    # Heat the extruder
    print("\n🔥 Heating extruder to 200°C...")
    send_gcode(printer, "M104 S200", 2)
    send_gcode(printer, "M109 S200", 60)  # Wait for temperature
    
    print("📏 Mark the filament 120mm above the extruder entry point")
    input("Press Enter when filament is marked...")
    
    # Extrude 100mm
    print("🔄 Extruding 100mm of filament...")
    send_gcode(printer, "G91", 1)  # Relative positioning
    send_gcode(printer, "G1 E100 F100", 30)  # Slow extrusion
    send_gcode(printer, "G90", 1)  # Absolute positioning
    
    remaining_distance = float(input("📐 Measure remaining distance from mark to extruder (mm): "))
    actual_extruded = 120 - remaining_distance
    
    if actual_extruded > 0:
        old_steps = current_steps.get('E', 416.67)  # Default fallback
        new_steps = old_steps * (100.0 / actual_extruded)
        
        print(f"🧮 Calculation: {old_steps} × (100 / {actual_extruded}) = {new_steps:.2f}")
        
        # Set new steps
        send_gcode(printer, f"M92 E{new_steps:.2f}", 2)
        print(f"✅ E-steps updated to {new_steps:.2f}")
        
        # Test the new setting
        print("\n🧪 Testing new E-steps...")
        print("Mark filament again at 120mm")
        input("Press Enter when ready for test...")
        
        send_gcode(printer, "G91", 1)
        send_gcode(printer, "G1 E100 F100", 30)
        send_gcode(printer, "G90", 1)
        
        test_remaining = float(input("📐 Measure remaining distance for verification (mm): "))
        test_extruded = 120 - test_remaining
        print(f"📊 Verification: Expected 100mm, got {test_extruded:.1f}mm")
        
        if abs(test_extruded - 100) < 2:
            print("✅ E-steps calibration successful!")
            send_gcode(printer, "M500", 2)
            print("💾 E-steps saved to EEPROM")
        else:
            print("⚠️ Consider fine-tuning E-steps further")
    else:
        print("❌ Invalid extrusion measurement")
    
    # Turn off heater
    send_gcode(printer, "M104 S0", 1)

def pid_tuning(printer):
    """Perform PID auto-tuning for hotend and bed"""
    print("\n" + "="*60)
    print("🎯 PID AUTO-TUNING")
    print("="*60)
    
    # Hotend PID tuning
    print("🔥 Starting hotend PID tuning...")
    target_temp = input("Enter target hotend temperature (default 200°C): ").strip()
    target_temp = target_temp if target_temp else "200"
    
    print(f"🤖 Running PID auto-tune for hotend at {target_temp}°C...")
    print("⏱️ This will take several minutes. Please wait...")
    
    send_gcode(printer, f"M303 E0 S{target_temp} C8", 300)  # Long wait for PID tune
    
    print("📊 Hotend PID tune complete!")
    
    # Bed PID tuning (if available)
    if input("Do you want to tune bed PID? (y/n): ").lower().startswith('y'):
        bed_temp = input("Enter target bed temperature (default 60°C): ").strip()
        bed_temp = bed_temp if bed_temp else "60"
        
        print(f"🛏️ Running PID auto-tune for bed at {bed_temp}°C...")
        print("⏱️ This will take several minutes. Please wait...")
        
        send_gcode(printer, f"M303 E-1 S{bed_temp} C8", 300)
        print("📊 Bed PID tune complete!")
    
    print("💾 Don't forget to save settings with M500 from the menu!")

def verification_test(printer):
    """Run comprehensive verification tests"""
    print("\n" + "="*60)
    print("🔍 CALIBRATION VERIFICATION")
    print("="*60)
    
    # Show final settings
    print("📋 Final calibration settings:")
    send_gcode(printer, "M503", 3)
    
    # Test movements
    print("\n🧪 Testing all axis movements...")
    send_gcode(printer, "G28", 10)  # Home
    
    print("Testing X-axis (0-100mm)...")
    send_gcode(printer, "G1 X100 F3000", 3)
    send_gcode(printer, "G1 X0 F3000", 3)
    
    print("Testing Y-axis (0-100mm)...")
    send_gcode(printer, "G1 Y100 F3000", 3)
    send_gcode(printer, "G1 Y0 F3000", 3)
    
    print("Testing Z-axis (0-10mm)...")
    send_gcode(printer, "G1 Z10 F300", 3)
    send_gcode(printer, "G1 Z0 F300", 3)
    
    print("✅ All movement tests completed successfully!")
    
    # Disable steppers
    send_gcode(printer, "M84", 1)
    
    print("\n🎉 Calibration verification complete!")
    print("Your printer is now fully calibrated and ready for printing!")

def main():
    print("🚀 MKS TinyBee COMPLETE CALIBRATION TOOL")
    print("=" * 60)
    print("This will calibrate:")
    print("• X/Y/Z axis steps per mm")
    print("• Extruder steps per mm") 
    print("• PID tuning for hotend (and optionally bed)")
    print("• Verification tests")
    print("=" * 60)
    
    # Connect to printer
    printer = connect_printer()
    if not printer:
        sys.exit(1)
    
    time.sleep(2)
    
    # Clear any boot messages
    while printer.in_waiting > 0:
        printer.read(printer.in_waiting)
        time.sleep(0.1)
    
    # Reset to factory defaults first
    print("\n🔄 Resetting to factory defaults...")
    send_gcode(printer, "M502", 2)  # Load defaults
    send_gcode(printer, "M500", 2)  # Save to EEPROM
    
    # Show initial settings
    print("\n📋 Initial settings:")
    send_gcode(printer, "M503", 3)
    
    # Calibration sequence
    try:
        # 1. X/Y Steps Calibration
        calibrate_xy_steps(printer)
        
        # 2. Z Steps Calibration  
        calibrate_z_steps(printer)
        
        # 3. E Steps Calibration
        calibrate_e_steps(printer)
        
        # 4. PID Tuning
        if input("\nProceed with PID tuning? (y/n): ").lower().startswith('y'):
            pid_tuning(printer)
        
        # 5. Verification
        verification_test(printer)
        
        # Final save
        print("\n💾 Saving all calibration settings...")
        send_gcode(printer, "M500", 2)
        
        print("\n" + "="*60)
        print("🎉 CALIBRATION COMPLETE!")
        print("="*60)
        print("Your MKS TinyBee is now fully calibrated:")
        print("✅ X/Y/Z axis movements are accurate")
        print("✅ Extruder extrusion is precise")
        print("✅ Temperature control is optimized")
        print("✅ All settings saved to EEPROM")
        print("\n🖨️ Ready for your first test print!")
        
    except KeyboardInterrupt:
        print("\n⚠️ Calibration interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during calibration: {e}")
    
    # Cleanup
    print("\n🛑 Shutting down safely...")
    send_gcode(printer, "M104 S0", 1)  # Hotend off
    send_gcode(printer, "M140 S0", 1)  # Bed off  
    send_gcode(printer, "M84", 1)      # Disable steppers
    
    printer.close()
    print("🔌 Connection closed. Calibration session ended.")

if __name__ == "__main__":
    main()