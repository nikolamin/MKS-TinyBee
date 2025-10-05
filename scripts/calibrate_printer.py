#!/usr/bin/env python3

import serial
import time
import sys

def connect_printer(port='/dev/cu.usbserial-1430', baudrate=115200, timeout=10):
    """Connect to the printer via serial"""
    try:
        printer = serial.Serial(port, baudrate, timeout=timeout)
        print(f"Connected to printer on {port} at {baudrate} baud")
        time.sleep(2)  # Wait for connection to stabilize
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
    while printer.in_waiting > 0:
        response += printer.read(printer.in_waiting).decode('utf-8', errors='ignore')
        time.sleep(0.1)
    
    if response.strip():
        print(f"Response: {response.strip()}")
    return response

def main():
    print("MKS TinyBee Printer Calibration Tool")
    print("=====================================")
    
    # Connect to printer
    printer = connect_printer()
    if not printer:
        sys.exit(1)
    
    # Wait for printer to be ready
    print("\nWaiting for printer to initialize...")
    time.sleep(3)
    
    # Clear any initial boot messages
    while printer.in_waiting > 0:
        boot_msg = printer.read(printer.in_waiting).decode('utf-8', errors='ignore')
        print(f"Boot message: {boot_msg.strip()}")
        time.sleep(0.5)
    
    print("\n=== CURRENT SETTINGS (before reset) ===")
    send_gcode(printer, "M503", 3)  # Show current settings
    
    print("\n=== RESETTING EEPROM TO FACTORY DEFAULTS ===")
    send_gcode(printer, "M502", 2)  # Load factory defaults
    send_gcode(printer, "M500", 2)  # Save settings to EEPROM
    
    print("\n=== VERIFYING RESET (after factory reset) ===")
    send_gcode(printer, "M503", 3)  # Show settings after reset
    
    print("\n=== BASIC CALIBRATION COMMANDS ===")
    
    # Home all axes
    print("Homing all axes...")
    send_gcode(printer, "G28", 10)  # Home all axes (takes longer)
    
    # Disable steppers after homing
    send_gcode(printer, "M84", 1)  # Disable steppers
    
    print("\n=== CALIBRATION COMPLETE ===")
    print("Next steps:")
    print("1. Manually level the bed using the LCD menu or G-code commands")
    print("2. Calibrate E-steps: send M92 E<steps> then M500 to save")
    print("3. Fine-tune temperatures for your filament")
    print("4. Perform a test print for final adjustments")
    
    print("\nUseful G-codes for further calibration:")
    print("M851 Z-X.XX  - Set Z-probe offset (if using auto-leveling)")
    print("M92 E<steps> - Set extruder steps per mm")
    print("M203 X<speed> Y<speed> Z<speed> E<speed> - Set max feedrates")
    print("M500         - Save current settings to EEPROM")
    print("M501         - Load settings from EEPROM")
    print("M502         - Load factory defaults")
    print("M503         - Display current settings")
    
    # Close connection
    printer.close()
    print(f"\nConnection closed. Calibration script complete!")

if __name__ == "__main__":
    main()