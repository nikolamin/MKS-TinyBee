#!/usr/bin/env python3

import serial
import time
import sys

def connect_printer(port='/dev/cu.usbserial-1430', baudrate=115200, timeout=10):
    """Connect to the printer via serial"""
    try:
        printer = serial.Serial(port, baudrate, timeout=timeout)
        print(f"✅ Connected to printer on {port} at {baudrate} baud")
        time.sleep(2)
        return printer
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return None

def send_gcode(printer, command, wait_time=1, show_response=True):
    """Send G-code command and read response"""
    if not printer:
        return None
    
    if show_response:
        print(f"📤 Sending: {command}")
    printer.write(f"{command}\n".encode())
    time.sleep(wait_time)
    
    response = ""
    start_time = time.time()
    while time.time() - start_time < wait_time + 3:
        if printer.in_waiting > 0:
            new_data = printer.read(printer.in_waiting).decode('utf-8', errors='ignore')
            response += new_data
        time.sleep(0.1)
        if 'ok' in response.lower():
            break
    
    if show_response and response.strip():
        clean_response = '\n'.join([line for line in response.split('\n') 
                                   if line.strip() and not line.startswith('echo:busy')])
        if clean_response.strip():
            print(f"📥 Response: {clean_response.strip()}")
    return response

def test_fan_commands(printer):
    """Test various fan control commands"""
    print("\n" + "="*60)
    print("🌀 PART COOLING FAN DIAGNOSTIC TEST")
    print("="*60)
    
    print("📋 Current fan settings:")
    send_gcode(printer, "M503", 3)  # Show current settings
    
    print("\n🧪 Testing fan control commands...")
    
    # Test fan speeds from 0 to 255
    fan_tests = [
        (0, "Fan OFF"),
        (64, "Fan 25% speed"),
        (127, "Fan 50% speed"),
        (191, "Fan 75% speed"),
        (255, "Fan 100% speed")
    ]
    
    for speed, description in fan_tests:
        print(f"\n--- {description} (M106 S{speed}) ---")
        send_gcode(printer, f"M106 S{speed}", 2)
        
        # Check fan status
        response = send_gcode(printer, "M106", 1)
        
        # Ask user if fan is working
        if speed > 0:
            fan_working = input(f"🔍 Is the part cooling fan spinning at {description.split()[1]}? (y/n): ").lower().startswith('y')
            if fan_working:
                print("✅ Fan is working at this speed!")
            else:
                print("❌ Fan not working at this speed")
        else:
            fan_stopped = input("🔍 Has the part cooling fan stopped? (y/n): ").lower().startswith('y')
            if fan_stopped:
                print("✅ Fan stop command working!")
            else:
                print("❌ Fan not stopping properly")
        
        time.sleep(2)  # Wait between tests
    
    # Turn fan off after tests
    print("\n🛑 Turning fan OFF...")
    send_gcode(printer, "M107", 1)  # Alternative fan off command

def test_multiple_fans(printer):
    """Test if there are multiple fan outputs"""
    print("\n" + "="*60)
    print("🌀 TESTING MULTIPLE FAN OUTPUTS")
    print("="*60)
    
    # Test different fan indices (some printers have multiple fans)
    fan_indices = [0, 1, 2]  # P0, P1, P2
    
    for fan_index in fan_indices:
        print(f"\n--- Testing Fan {fan_index} (M106 P{fan_index}) ---")
        
        # Turn on fan at index
        send_gcode(printer, f"M106 P{fan_index} S255", 2)
        
        fan_working = input(f"🔍 Is any fan spinning with P{fan_index} command? (y/n): ").lower().startswith('y')
        if fan_working:
            print(f"✅ Fan P{fan_index} is working!")
            send_gcode(printer, f"M107 P{fan_index}", 1)  # Turn it off
            return fan_index
        else:
            print(f"❌ No fan response for P{fan_index}")
            send_gcode(printer, f"M107 P{fan_index}", 1)  # Turn it off
    
    return None

def check_fan_pins(printer):
    """Check fan pin configuration"""
    print("\n" + "="*60)
    print("🔧 FAN PIN CONFIGURATION CHECK")
    print("="*60)
    
    print("📋 Getting current configuration...")
    send_gcode(printer, "M503", 3)
    
    print("\n📍 Common MKS TinyBee fan pin issues:")
    print("1. Part cooling fan should be connected to FAN0 connector")
    print("2. Hotend fan should be connected to FAN1 connector")
    print("3. Check if fan connector is properly seated")
    print("4. Verify fan voltage (12V vs 24V compatibility)")
    
    print("\n🔌 Hardware checks to perform:")
    print("• Check fan connector is fully inserted")
    print("• Verify fan power LED (if present) lights up")
    print("• Test fan by connecting to 12V/24V power directly")
    print("• Check for loose wires in fan connector")

def advanced_fan_diagnostics(printer):
    """Advanced fan diagnostics"""
    print("\n" + "="*60)
    print("🔬 ADVANCED FAN DIAGNOSTICS")
    print("="*60)
    
    # Test PWM frequencies
    print("🔄 Testing different PWM approaches...")
    
    # Test with different M106 parameters
    test_commands = [
        "M106 S255",           # Standard full speed
        "M106 S255 P0",        # Explicit fan 0
        "M106 I1",             # Invert fan signal
        "M106 S255 I0",        # Normal polarity
        "M106 S128 F100",      # Different frequency
        "M42 P13 S255",        # Direct pin control (common fan pin)
        "M42 P14 S255",        # Alternative fan pin
    ]
    
    for cmd in test_commands:
        print(f"\n--- Testing: {cmd} ---")
        send_gcode(printer, cmd, 2)
        
        fan_response = input("🔍 Any fan activity with this command? (y/n): ").lower().startswith('y')
        if fan_response:
            print(f"✅ Command '{cmd}' worked!")
            send_gcode(printer, "M107", 1)  # Turn off
            return cmd
        else:
            print(f"❌ No response from '{cmd}'")
            send_gcode(printer, "M107", 1)  # Turn off
    
    return None

def main():
    print("🔧 MKS TinyBee FAN DIAGNOSTIC TOOL")
    print("=" * 60)
    print("This tool will help diagnose part cooling fan issues")
    print("Make sure you can see/hear the part cooling fan during tests")
    print("=" * 60)
    
    # Connect to printer
    printer = connect_printer()
    if not printer:
        sys.exit(1)
    
    time.sleep(2)
    
    # Clear any boot messages
    while printer.in_waiting > 0:
        printer.read(printer.in_waiting)
        time.sleep(0.1)
    
    try:
        # Basic fan tests
        test_fan_commands(printer)
        
        # Test multiple fan outputs
        working_fan = test_multiple_fans(printer)
        
        if not working_fan:
            # Advanced diagnostics if basic tests fail
            working_command = advanced_fan_diagnostics(printer)
            
            if not working_command:
                # Hardware diagnostics
                check_fan_pins(printer)
                
                print("\n" + "="*60)
                print("🚨 TROUBLESHOOTING SUMMARY")
                print("="*60)
                print("❌ Software fan commands not working")
                print("\n🔧 Recommended actions:")
                print("1. Check physical fan connection to FAN0 port")
                print("2. Verify fan power requirements (12V/24V)")
                print("3. Test fan with external power source")
                print("4. Check firmware fan pin configuration")
                print("5. Inspect for damaged fan or wiring")
                print("\n📖 Check printer manual for fan connector pinout")
            else:
                print(f"\n✅ Found working command: {working_command}")
                print("💡 You may need to use this specific command for fan control")
        else:
            print(f"\n✅ Part cooling fan working on P{working_fan}")
            
            # Test final configuration
            print("\n🎯 Final fan test...")
            send_gcode(printer, f"M106 P{working_fan} S200", 2)
            input("🔍 Fan should be running at ~80%. Press Enter to continue...")
            send_gcode(printer, "M107", 1)
            print("✅ Fan diagnostic complete!")
        
    except KeyboardInterrupt:
        print("\n⚠️ Diagnostic interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during diagnostic: {e}")
    
    # Cleanup
    print("\n🛑 Shutting down safely...")
    send_gcode(printer, "M107", 1)      # All fans off
    send_gcode(printer, "M84", 1)       # Disable steppers
    
    printer.close()
    print("🔌 Connection closed. Fan diagnostic complete.")

if __name__ == "__main__":
    main()