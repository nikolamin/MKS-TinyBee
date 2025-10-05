#!/usr/bin/env python3

import serial
import time
import sys

def connect_printer(port='/dev/cu.usbserial-1430', baudrate=115200, timeout=10):
    """Connect to the printer via serial"""
    try:
        printer = serial.Serial(port, baudrate, timeout=timeout)
        print(f"Connected to printer on {port} at {baudrate} baud")
        time.sleep(2)
        return printer
    except Exception as e:
        print(f"Failed to connect: {e}")
        return None

def send_gcode(printer, command, wait_time=1):
    """Send G-code command and read response"""
    if not printer:
        return None
    
    print(f"Sending: {command}")
    printer.write(f"{command}\n".encode())
    time.sleep(wait_time)
    
    response = ""
    start_time = time.time()
    while time.time() - start_time < wait_time + 2:
        if printer.in_waiting > 0:
            response += printer.read(printer.in_waiting).decode('utf-8', errors='ignore')
        time.sleep(0.1)
        if 'ok' in response.lower():
            break
    
    if response.strip():
        print(f"Response: {response.strip()}")
    return response

def calibrate_esteps(printer):
    """Calibrate extruder steps per mm"""
    print("\n=== E-STEPS CALIBRATION ===")
    print("Current E-steps: 416.67 steps/mm")
    
    while True:
        choice = input("\nDo you want to:")
        print("1. Test current E-steps (extrude 100mm)")
        print("2. Set new E-steps value")
        print("3. Skip E-steps calibration")
        choice = input("Enter choice (1-3): ").strip()
        
        if choice == "1":
            print("Heating extruder to 200°C...")
            send_gcode(printer, "M104 S200", 2)  # Heat extruder
            print("Waiting for temperature...")
            send_gcode(printer, "M109 S200", 30)  # Wait for temperature
            
            print("Extruding 100mm of filament...")
            send_gcode(printer, "G91", 1)  # Relative positioning
            send_gcode(printer, "G1 E100 F100", 20)  # Extrude 100mm slowly
            send_gcode(printer, "G90", 1)  # Absolute positioning
            send_gcode(printer, "M104 S0", 1)  # Turn off heater
            
            print("Measure the actual extruded length and calculate:")
            print("New E-steps = Current E-steps × (Requested length / Actual length)")
            print("Current E-steps = 416.67")
            
        elif choice == "2":
            try:
                new_esteps = float(input("Enter new E-steps value: "))
                send_gcode(printer, f"M92 E{new_esteps}", 2)
                send_gcode(printer, "M500", 2)  # Save to EEPROM
                print(f"E-steps set to {new_esteps} and saved to EEPROM")
            except ValueError:
                print("Invalid value entered")
                continue
                
        elif choice == "3":
            break
        else:
            print("Invalid choice")
            continue
        
        if choice in ["2", "3"]:
            break

def calibrate_bed_level(printer):
    """Bed leveling assistance"""
    print("\n=== BED LEVELING ===")
    print("Moving to bed leveling positions...")
    
    # Home first
    send_gcode(printer, "G28", 10)
    
    positions = [
        ("Front Left", "G1 X20 Y20 Z5 F3000"),
        ("Front Right", "G1 X200 Y20 Z5 F3000"),
        ("Rear Right", "G1 X200 Y200 Z5 F3000"),
        ("Rear Left", "G1 X20 Y200 Z5 F3000"),
        ("Center", "G1 X110 Y110 Z5 F3000")
    ]
    
    for position_name, gcode in positions:
        send_gcode(printer, gcode, 3)
        send_gcode(printer, "G1 Z0.1 F300", 2)  # Lower to near bed
        input(f"Position: {position_name} - Press Enter when ready for next position...")
    
    print("Bed leveling positions complete!")

def temperature_calibration(printer):
    """Temperature calibration assistance"""
    print("\n=== TEMPERATURE CALIBRATION ===")
    
    while True:
        choice = input("\nTemperature options:")
        print("1. Test hotend temperature")
        print("2. Test bed temperature") 
        print("3. PID auto-tune hotend")
        print("4. Skip temperature calibration")
        choice = input("Enter choice (1-4): ").strip()
        
        if choice == "1":
            try:
                temp = int(input("Enter hotend temperature (°C): "))
                send_gcode(printer, f"M104 S{temp}", 2)
                send_gcode(printer, f"M109 S{temp}", 30)
                input("Temperature reached. Press Enter to turn off heater...")
                send_gcode(printer, "M104 S0", 1)
            except ValueError:
                print("Invalid temperature")
                
        elif choice == "2":
            try:
                temp = int(input("Enter bed temperature (°C): "))
                send_gcode(printer, f"M140 S{temp}", 2)
                send_gcode(printer, f"M190 S{temp}", 30)
                input("Temperature reached. Press Enter to turn off heater...")
                send_gcode(printer, "M140 S0", 1)
            except ValueError:
                print("Invalid temperature")
                
        elif choice == "3":
            print("Starting PID auto-tune for hotend...")
            temp = input("Enter target temperature for PID tune (default: 200): ").strip()
            temp = temp if temp else "200"
            send_gcode(printer, f"M303 E0 S{temp} C8", 60)  # PID tune (takes time)
            print("PID tune complete. Use M500 to save new PID values.")
            
        elif choice == "4":
            break
        else:
            print("Invalid choice")

def movement_test(printer):
    """Test movement calibration"""
    print("\n=== MOVEMENT TEST ===")
    
    # Home all axes
    send_gcode(printer, "G28", 10)
    
    print("Testing X-axis movement...")
    send_gcode(printer, "G1 X100 F3000", 3)
    send_gcode(printer, "G1 X0 F3000", 3)
    
    print("Testing Y-axis movement...")
    send_gcode(printer, "G1 Y100 F3000", 3) 
    send_gcode(printer, "G1 Y0 F3000", 3)
    
    print("Testing Z-axis movement...")
    send_gcode(printer, "G1 Z10 F300", 3)
    send_gcode(printer, "G1 Z0 F300", 3)
    
    print("Movement test complete!")

def main():
    print("MKS TinyBee Advanced Calibration Tool")
    print("====================================")
    
    # Connect to printer
    printer = connect_printer()
    if not printer:
        sys.exit(1)
    
    time.sleep(2)
    
    # Clear boot messages
    while printer.in_waiting > 0:
        printer.read(printer.in_waiting)
        time.sleep(0.1)
    
    # Show current settings
    print("\n=== CURRENT SETTINGS ===")
    send_gcode(printer, "M503", 3)
    
    while True:
        print("\n" + "="*50)
        print("CALIBRATION MENU")
        print("="*50)
        print("1. E-steps calibration")
        print("2. Bed leveling assistance")
        print("3. Temperature calibration")
        print("4. Movement test")
        print("5. Show current settings (M503)")
        print("6. Save settings to EEPROM (M500)")
        print("7. Exit")
        
        choice = input("Enter your choice (1-7): ").strip()
        
        if choice == "1":
            calibrate_esteps(printer)
        elif choice == "2":
            calibrate_bed_level(printer)
        elif choice == "3":
            temperature_calibration(printer)
        elif choice == "4":
            movement_test(printer)
        elif choice == "5":
            send_gcode(printer, "M503", 3)
        elif choice == "6":
            send_gcode(printer, "M500", 2)
            print("Settings saved to EEPROM!")
        elif choice == "7":
            break
        else:
            print("Invalid choice, please try again")
    
    # Turn off all heaters and disable steppers
    print("\nShutting down...")
    send_gcode(printer, "M104 S0", 1)  # Hotend off
    send_gcode(printer, "M140 S0", 1)  # Bed off
    send_gcode(printer, "M84", 1)      # Disable steppers
    
    printer.close()
    print("Advanced calibration complete!")

if __name__ == "__main__":
    main()