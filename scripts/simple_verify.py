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
    print("=== Simple Calibration Verification ===")
    
    ser = connect_printer()
    if not ser:
        return
    
    try:
        print("\n1. Firmware Information:")
        send_command(ser, "M115")
        
        print("\n2. Current Steps per MM:")
        response = send_command(ser, "M92")
        
        print("\n3. Expected Calibrated Values:")
        print("X: 80.00 steps/mm")
        print("Y: 80.00 steps/mm") 
        print("Z: 405.00 steps/mm")
        print("E: 416.67 steps/mm")
        
        print("\n4. Analysis:")
        if "M92 X80.00 Y80.00 Z405.00 E416.67" in response:
            print("✅ PERFECT! All calibrated values are correctly loaded!")
            print("🎉 Your MKS TinyBee is fully calibrated and ready for printing!")
        elif "X80.00" in response and "Y80.00" in response and "Z405.00" in response:
            print("✅ Most values correct, checking E-steps...")
            if "E416.67" in response:
                print("✅ E-steps also correct!")
            else:
                print("⚠️ E-steps might need adjustment")
        else:
            print("❌ Some calibration values may not be loaded correctly")
            
    finally:
        if ser:
            ser.close()
            print("\nConnection closed")

if __name__ == "__main__":
    main()