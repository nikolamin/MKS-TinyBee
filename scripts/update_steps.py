#!/usr/bin/env python3

import serial
import time

def connect_printer():
    try:
        ser = serial.Serial('/dev/cu.usbserial-1430', 115200, timeout=2)
        time.sleep(2)
        return ser
    except Exception as e:
        print(f"Connection failed: {e}")
        return None

def send_command(ser, command):
    print(f"Sending: {command}")
    ser.write((command + '\n').encode())
    time.sleep(0.5)
    
    response = ""
    while ser.in_waiting > 0:
        response += ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
        time.sleep(0.1)
    
    print(f"Response: {response.strip()}")
    return response

def main():
    print("=== Updating Steps Per MM in EEPROM ===")
    
    ser = connect_printer()
    if not ser:
        return
    
    try:
        # Check current values
        print("\n1. Current steps per mm:")
        send_command(ser, "M92")
        
        # Update steps per mm with calibrated values
        print("\n2. Updating steps per mm to calibrated values:")
        print("X: 133.33, Y: 150.94, Z: 405, E: 450")
        
        send_command(ser, "M92 X133.33 Y150.94 Z405 E450")
        
        # Verify new values
        print("\n3. Verifying new values:")
        send_command(ser, "M92")
        
        # Save to EEPROM
        print("\n4. Saving to EEPROM...")
        send_command(ser, "M500")
        
        print("\n5. Settings saved! The printer now has the calibrated step values.")
        print("X-axis: 133.33 steps/mm (was 80)")
        print("Y-axis: 150.94 steps/mm (was 80)")
        print("Z-axis: 405 steps/mm (unchanged)")
        print("E-axis: 450 steps/mm (unchanged)")
        
    except Exception as e:
        print(f"Error during update: {e}")
    finally:
        if ser and ser.is_open:
            ser.close()
        print("Connection closed")

if __name__ == "__main__":
    main()