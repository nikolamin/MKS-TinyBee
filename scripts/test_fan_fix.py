#!/usr/bin/env python3
"""
Test script to verify the fan pin fix is working correctly.
This will test that M106 (without P parameter) now controls the part cooling fan.
"""

import serial
import time
import sys

def find_printer_port():
    """Find the printer's serial port"""
    import serial.tools.list_ports
    
    # Look for common printer port identifiers
    ports = list(serial.tools.list_ports.comports())
    
    for port in ports:
        if "usbserial" in port.device.lower() or "usb" in port.device.lower():
            if "1430" in port.device:  # The specific device we saw earlier
                return port.device
    
    # If no specific match, show available ports
    print("Available serial ports:")
    for port in ports:
        print(f"  {port.device}: {port.description}")
    
    return None

def test_fan_fix():
    """Test that M106 now controls the correct fan"""
    
    port = find_printer_port()
    if not port:
        print("Could not find printer port. Please connect your printer.")
        return False
    
    print(f"Connecting to printer on {port}...")
    
    try:
        # Connect to printer
        ser = serial.Serial(port, 115200, timeout=5)
        time.sleep(2)  # Wait for connection
        
        # Clear any startup messages
        ser.flushInput()
        
        print("Testing fan fix...")
        print("=" * 50)
        
        # Test 1: Turn fan on with M106 (no P parameter - should control part cooling fan now)
        print("Test 1: M106 S128 (50% speed, should control part cooling fan)")
        ser.write(b"M106 S128\n")
        time.sleep(1)
        
        # Read response
        response = ""
        while ser.in_waiting > 0:
            response += ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
        
        print(f"Printer response: {response.strip()}")
        print("Check if the part cooling fan is running at ~50% speed")
        input("Press Enter when you've verified the fan state...")
        
        # Test 2: Turn fan to full speed
        print("\nTest 2: M106 S255 (100% speed)")
        ser.write(b"M106 S255\n")
        time.sleep(1)
        
        response = ""
        while ser.in_waiting > 0:
            response += ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
        
        print(f"Printer response: {response.strip()}")
        print("Check if the part cooling fan is now at full speed")
        input("Press Enter when you've verified the fan state...")
        
        # Test 3: Turn fan off
        print("\nTest 3: M107 (turn fan off)")
        ser.write(b"M107\n")
        time.sleep(1)
        
        response = ""
        while ser.in_waiting > 0:
            response += ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
        
        print(f"Printer response: {response.strip()}")
        print("Check if the part cooling fan has stopped")
        input("Press Enter when you've verified the fan state...")
        
        # Test 4: Verify hotend fan is still working on Fan1 (P1)
        print("\nTest 4: M106 P1 S128 (test hotend fan on P1)")
        ser.write(b"M106 P1 S128\n")
        time.sleep(1)
        
        response = ""
        while ser.in_waiting > 0:
            response += ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
        
        print(f"Printer response: {response.strip()}")
        print("Check if the hotend fan is running (this should be the other fan)")
        input("Press Enter when you've verified the fan state...")
        
        # Turn off the hotend fan
        print("\nTurning off hotend fan...")
        ser.write(b"M106 P1 S0\n")
        time.sleep(1)
        
        print("\n" + "=" * 50)
        print("Fan test complete!")
        print("\nSummary:")
        print("- M106 (no P parameter) should now control the part cooling fan")
        print("- M106 P1 should control the hotend fan")
        print("- The pin swap in firmware has been applied and flashed")
        
        ser.close()
        return True
        
    except Exception as e:
        print(f"Error during test: {e}")
        return False

if __name__ == "__main__":
    success = test_fan_fix()
    if success:
        print("\nTest completed successfully!")
    else:
        print("\nTest failed. Please check your connection and try again.")