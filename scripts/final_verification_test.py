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
    print("=== Final 3D Printer Calibration Verification ===")
    print("This will test all axes with the new calibrated values")
    
    ser = connect_printer()
    if not ser:
        return
    
    try:
        # Verify steps per mm
        print("\n1. Verifying calibrated steps per mm:")
        send_command(ser, "M92")
        
        # Home all axes
        print("\n2. Homing all axes...")
        send_command(ser, "G28")
        
        # Set relative positioning
        send_command(ser, "G91")
        
        # Test X-axis
        print("\n3. Testing X-axis movement (50mm)...")
        input("Press Enter to move X+50mm (or Ctrl+C to cancel)...")
        send_command(ser, "G1 X50 F3000")
        send_command(ser, "M114")
        print("✓ Measure: Did X-axis move exactly 50mm?")
        
        # Test Y-axis  
        print("\n4. Testing Y-axis movement (50mm)...")
        input("Press Enter to move Y+50mm (or Ctrl+C to cancel)...")
        send_command(ser, "G1 Y50 F3000")
        send_command(ser, "M114")
        print("✓ Measure: Did Y-axis move exactly 50mm?")
        
        # Test Z-axis
        print("\n5. Testing Z-axis movement (10mm)...")
        input("Press Enter to move Z+10mm (or Ctrl+C to cancel)...")
        send_command(ser, "G1 Z10 F300")
        send_command(ser, "M114")
        print("✓ Measure: Did Z-axis move exactly 10mm?")
        
        # Return to absolute positioning
        send_command(ser, "G90")
        
        # Final summary
        print("\n" + "="*50)
        print("CALIBRATION COMPLETE!")
        print("="*50)
        print("Summary of changes made:")
        print("• Fixed motor direction inversions in firmware")
        print("• Updated X-axis: 133.33 steps/mm (was 80)")
        print("• Updated Y-axis: 150.94 steps/mm (was 80)")  
        print("• Z-axis: 405 steps/mm (unchanged)")
        print("• All movements should now be accurate")
        print("\nIf movements are not accurate, you may need fine-tuning.")
        print("Use M92 X<value> Y<value> Z<value> E<value> followed by M500 to adjust.")
        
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