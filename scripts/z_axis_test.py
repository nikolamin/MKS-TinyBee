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
    print("=== Z-Axis Diagnostic Test ===")
    
    ser = connect_printer()
    if not ser:
        return
    
    try:
        # Test basic communication
        print("\n1. Testing communication...")
        send_command(ser, "M115")  # Get firmware info
        
        # Disable stepper timeout
        print("\n2. Disabling stepper timeout...")
        send_command(ser, "M17")  # Enable steppers
        send_command(ser, "M84 S0")  # Disable stepper timeout
        
        # Check current position
        print("\n3. Getting current position...")
        send_command(ser, "M114")
        
        # Test Z enable pin
        print("\n4. Testing Z stepper enable...")
        send_command(ser, "M17 Z")  # Enable Z stepper specifically
        
        # Try very small Z movements
        print("\n5. Trying small Z movements...")
        print("WARNING: Make sure Z-axis can move safely!")
        
        input("Press Enter to try Z+1mm (or Ctrl+C to cancel)...")
        send_command(ser, "G91")  # Relative positioning
        send_command(ser, "G1 Z1 F60")  # Move Z up 1mm very slowly
        send_command(ser, "M114")  # Check position
        
        input("Press Enter to try Z-1mm (or Ctrl+C to cancel)...")
        send_command(ser, "G1 Z-1 F60")  # Move Z down 1mm very slowly
        send_command(ser, "M114")  # Check position
        
        # Test with different speeds
        input("Press Enter to try faster movement (or Ctrl+C to cancel)...")
        send_command(ser, "G1 Z2 F300")  # Move Z up 2mm at normal speed
        send_command(ser, "M114")  # Check position
        
        print("\n6. Test complete!")
        
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    except Exception as e:
        print(f"Error during test: {e}")
    finally:
        if ser and ser.is_open:
            ser.close()
        print("Connection closed")

if __name__ == "__main__":
    main()