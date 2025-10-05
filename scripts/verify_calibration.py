#!/usr/bin/env python3
"""
Verification script to check if the new firmware has the correct calibrated values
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

def verify_calibration(ser):
    """Verify all calibration values"""
    print("\n" + "="*60)
    print("           FIRMWARE CALIBRATION VERIFICATION")
    print("="*60)
    
    # Get firmware info
    print("\n📡 FIRMWARE INFORMATION:")
    send_gcode(ser, "M115")
    
    # Get current steps per mm
    print("\n📊 CURRENT STEPS PER MM VALUES:")
    response = send_gcode(ser, "M92")
    
    # Parse the M92 response
    expected_values = {
        'X': 80.0,
        'Y': 80.0, 
        'Z': 405.0,
        'E': 416.67
    }
    
    print(f"\n🎯 EXPECTED vs ACTUAL VALUES:")
    print(f"{'Axis':<4} {'Expected':<10} {'Status':<10}")
    print("-" * 30)
    
    current_values = {}
    verification_passed = True
    
    # Parse response to extract values
    for line in response.split('\n'):
        if 'M92' in line:
            parts = line.split()
            for part in parts:
                if part.startswith('X'):
                    current_values['X'] = float(part[1:])
                elif part.startswith('Y'):
                    current_values['Y'] = float(part[1:])
                elif part.startswith('Z'):
                    current_values['Z'] = float(part[1:])
                elif part.startswith('E'):
                    current_values['E'] = float(part[1:])
    
    # Compare values
    for axis in ['X', 'Y', 'Z', 'E']:
        if axis in current_values:
            actual = current_values[axis]
            expected = expected_values[axis]
            if abs(actual - expected) < 0.1:  # Allow small floating point differences
                status = "✅ PASS"
            else:
                status = "❌ FAIL"
                verification_passed = False
            
            print(f"{axis:<4} {expected:<10.2f} {status:<10} (Actual: {actual:.2f})")
        else:
            print(f"{axis:<4} {expected_values[axis]:<10.2f} ❌ MISSING")
            verification_passed = False
    
    print("\n" + "="*60)
    if verification_passed:
        print("🎉 CALIBRATION VERIFICATION PASSED!")
        print("✅ All calibrated values are correctly loaded in firmware")
        print("✅ Your printer is ready for high-quality printing")
    else:
        print("❌ CALIBRATION VERIFICATION FAILED!")
        print("⚠️  Some values don't match expected calibration")
        print("🔧 You may need to re-flash the firmware or check EEPROM")
    
    print("="*60)
    
    return verification_passed

def main():
    print("=== Firmware Calibration Verification ===")
    print("Checking if the new firmware has the correct calibrated values...")
    
    # Connect to printer
    ser = connect_printer()
    if ser is None:
        sys.exit(1)
    
    try:
        # Verify calibration
        success = verify_calibration(ser)
        
        if success:
            print("\n🚀 Your MKS TinyBee is fully calibrated and ready!")
            print("\n📋 CALIBRATION SUMMARY:")
            print("• Motor directions: Fixed")
            print("• X-axis: 80.00 steps/mm")
            print("• Y-axis: 80.00 steps/mm") 
            print("• Z-axis: 405.00 steps/mm")
            print("• E-axis: 416.67 steps/mm (calibrated)")
            print("\n🖨️ Ready for printing!")
        else:
            print("\n⚠️  Verification failed. Please check firmware flash.")
        
    except KeyboardInterrupt:
        print("\nVerification interrupted by user")
    
    finally:
        if ser:
            ser.close()
            print("\nConnection closed")

if __name__ == "__main__":
    main()