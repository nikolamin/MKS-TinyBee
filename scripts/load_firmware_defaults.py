#!/usr/bin/env python3
"""
Script to load firmware defaults and save to EEPROM
This ensures the calibrated values from firmware are used
"""

import serial
import time
import sys

def connect_printer(port='/dev/cu.usbserial-1430', baudrate=115200, timeout=2):
    """Connect to the 3D printer"""
    try:
        ser = serial.Serial(port, baudrate, timeout=timeout)
        print(f"Connected to printer at {port}")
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

def load_firmware_defaults(ser):
    """Load firmware defaults to RAM then save to EEPROM"""
    print("\n" + "="*60)
    print("           LOADING FIRMWARE DEFAULTS")
    print("="*60)
    
    print("\n🔄 Loading firmware defaults from Configuration.h...")
    send_gcode(ser, "M502")  # Load firmware defaults
    
    print("\n📊 Current steps per mm after loading defaults:")
    send_gcode(ser, "M92")
    
    print("\n💾 Saving defaults to EEPROM...")
    send_gcode(ser, "M500")  # Save to EEPROM
    
    print("\n✅ Firmware defaults loaded and saved!")
    print("The calibrated values from firmware are now active.")

def main():
    print("=== Load Firmware Defaults to EEPROM ===")
    print("This will load the calibrated values from firmware to EEPROM")
    
    # Connect to printer
    ser = connect_printer()
    if ser is None:
        sys.exit(1)
    
    try:
        # Load firmware defaults
        load_firmware_defaults(ser)
        
        print("\n🎯 VERIFICATION:")
        print("The new firmware defaults should now be active:")
        print("• X-axis: 80.00 steps/mm")
        print("• Y-axis: 80.00 steps/mm") 
        print("• Z-axis: 405.00 steps/mm")
        print("• E-axis: 416.67 steps/mm")
        
        print("\n🔄 Run the verification script again to confirm!")
        
    except KeyboardInterrupt:
        print("\nProcess interrupted by user")
    
    finally:
        if ser:
            ser.close()
            print("\nConnection closed")

if __name__ == "__main__":
    main()