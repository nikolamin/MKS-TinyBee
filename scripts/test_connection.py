#!/usr/bin/env python3

import serial
import time
import glob

def test_ports():
    """Test connection to available USB ports"""
    # Get all cu.usb* and cu.usbserial* ports
    ports = glob.glob('/dev/cu.usb*') + glob.glob('/dev/cu.usbserial*')
    
    print("Available USB ports:")
    for port in ports:
        print(f"  {port}")
    
    if not ports:
        print("No USB ports found!")
        return None
    
    # Try each port
    for port in ports:
        try:
            print(f"\nTrying to connect to {port}...")
            ser = serial.Serial(port, 115200, timeout=2)
            time.sleep(2)
            
            # Test communication
            ser.write(b'M115\n')
            time.sleep(1)
            
            response = ""
            while ser.in_waiting > 0:
                response += ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
                time.sleep(0.1)
            
            if 'FIRMWARE_NAME' in response and 'Marlin' in response:
                print(f"✅ Successfully connected to printer on {port}")
                print(f"Response: {response[:100]}...")
                ser.close()
                return port
            else:
                print(f"❌ No Marlin firmware response from {port}")
                ser.close()
                
        except Exception as e:
            print(f"❌ Failed to connect to {port}: {e}")
    
    return None

if __name__ == "__main__":
    print("=== USB Port Detection ===")
    port = test_ports()
    
    if port:
        print(f"\n🎯 Use this port: {port}")
    else:
        print("\n❌ No printer found on any USB port")
        print("Make sure the printer is:")
        print("- Powered on")
        print("- Connected via USB cable")
        print("- Not being used by another program")