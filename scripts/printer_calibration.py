#!/usr/bin/env python3
"""
3D Printer Calibration Tool
Connects to Marlin firmware via USB serial for movement calibration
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
        
        while time.time() - start_time < 3:  # 3 second timeout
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

def initialize_printer(ser):
    """Send initialization commands"""
    print("\n=== Initializing Printer for Calibration ===")
    
    commands = [
        "G28",      # Home all axes
        "G90",      # Absolute positioning
        "M83",      # Relative extruder moves
        "G1 F3000", # Set feedrate
        "M92"       # Display current steps per mm
    ]
    
    for cmd in commands:
        print(f"\n--- Sending: {cmd} ---")
        response = send_gcode(ser, cmd)
        time.sleep(1)  # Wait between commands

def get_current_steps(ser):
    """Get current steps per mm settings"""
    print("\n=== Current Steps Per MM ===")
    response = send_gcode(ser, "M92")
    return response

def calibrate_axis(ser, axis, distance=100):
    """Guide user through calibrating a specific axis"""
    print(f"\n=== Calibrating {axis.upper()}-Axis ===")
    print(f"1. Make sure the {axis.upper()}-axis is at a known position")
    print(f"2. Mark or note the current position")
    
    input("Press Enter when ready to move...")
    
    # Set appropriate feedrate for each axis
    if axis.upper() == 'Z':
        feedrate = "F300"  # 5 mm/s for Z-axis (safe speed)
    else:
        feedrate = "F3000"  # 50 mm/s for X,Y axes
    
    # Send move command with appropriate feedrate
    move_cmd = f"G1 {axis.upper()}{distance} {feedrate}"
    print(f"Sending: {move_cmd}")
    send_gcode(ser, move_cmd)
    
    print(f"3. Measure the ACTUAL distance moved")
    print(f"4. The command was to move {distance}mm")
    
    while True:
        try:
            actual = float(input(f"Enter the ACTUAL distance moved (mm): "))
            break
        except ValueError:
            print("Please enter a valid number")
    
    return actual

def calculate_new_steps(current_steps, commanded, actual):
    """Calculate new steps per mm"""
    new_steps = current_steps * (commanded / actual)
    return round(new_steps, 2)

def main():
    print("=== 3D Printer Movement Calibration Tool ===")
    print("Make sure your printer is connected via USB and powered on.")
    
    # Connect to printer
    ser = connect_printer()
    if ser is None:
        sys.exit(1)
    
    try:
        # Initialize printer
        initialize_printer(ser)
        
        # Get current settings
        get_current_steps(ser)
        
        # Current steps (from Configuration.h)
        steps = {'X': 80.0, 'Y': 80.0, 'Z': 405.0, 'E': 450.0}
        
        print("\nCalibration Menu:")
        print("1. Calibrate X-axis")
        print("2. Calibrate Y-axis") 
        print("3. Calibrate Z-axis")
        print("4. Update all values")
        print("5. Check current position")
        print("6. Home all axes")
        print("0. Exit")
        
        while True:
            choice = input("\nEnter choice (0-6): ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                actual = calibrate_axis(ser, 'X', 100)
                new_steps = calculate_new_steps(steps['X'], 100, actual)
                print(f"Current X steps: {steps['X']}")
                print(f"New X steps: {new_steps}")
                steps['X'] = new_steps
                
            elif choice == '2':
                # Home X Y first
                send_gcode(ser, "G28 X Y")
                actual = calibrate_axis(ser, 'Y', 100)
                new_steps = calculate_new_steps(steps['Y'], 100, actual)
                print(f"Current Y steps: {steps['Y']}")
                print(f"New Y steps: {new_steps}")
                steps['Y'] = new_steps
                
            elif choice == '3':
                # Home Z first
                send_gcode(ser, "G28 Z")
                print("Z-axis homed to 0mm")
                print("\n=== Calibrating Z-Axis ===")
                print("1. Z-axis is now at position 0mm (homed)")
                print("2. The test will move Z-axis UP by 10mm")
                print("3. Measure the ACTUAL vertical distance moved")
                
                input("Press Enter when ready to move Z+10mm...")
                
                # Use relative positioning for this test
                send_gcode(ser, "G91")  # Relative positioning
                send_gcode(ser, "G1 Z10 F300")  # Move UP 10mm
                send_gcode(ser, "G90")  # Back to absolute positioning
                
                while True:
                    try:
                        actual = float(input("Enter the ACTUAL distance moved UP (mm): "))
                        break
                    except ValueError:
                        print("Please enter a valid number")
                new_steps = calculate_new_steps(steps['Z'], 10, actual)
                print(f"Current Z steps: {steps['Z']}")
                print(f"New Z steps: {new_steps}")
                steps['Z'] = new_steps
                
            elif choice == '4':
                # Update all values
                cmd = f"M92 X{steps['X']} Y{steps['Y']} Z{steps['Z']} E{steps['E']}"
                print(f"Updating steps: {cmd}")
                send_gcode(ser, cmd)
                
                save = input("Save to EEPROM? (y/n): ").lower().strip()
                if save == 'y':
                    print("Saving to EEPROM...")
                    send_gcode(ser, "M500")
                    
            elif choice == '5':
                send_gcode(ser, "M114")  # Get current position
                
            elif choice == '6':
                print("Homing all axes...")
                send_gcode(ser, "G28")
                
            else:
                print("Invalid choice")
    
    except KeyboardInterrupt:
        print("\nCalibration interrupted by user")
    
    finally:
        if ser:
            ser.close()
            print("Connection closed")

if __name__ == "__main__":
    main()