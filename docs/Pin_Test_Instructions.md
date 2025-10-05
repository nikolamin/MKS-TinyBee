# Pin Test Instructions for Encoder Debugging

Since pin swapping didn't fix the encoder rotation issue, let's determine if the problem is:
1. **Wiring issue** - pins not connected correctly
2. **Hardware issue** - encoder not working
3. **Pin configuration issue** - wrong GPIO pins

## Method 1: Physical Continuity Test

Use a multimeter in continuity mode:

1. **Power off the printer**
2. **Check continuity** between LCD pins and MKS TinyBee board:
   - LCD Pin 9 (BTN_EN1/Encoder A) ↔ MKS TinyBee GPIO 16 (EXP1 Pin 6)
   - LCD Pin 10 (BTN_EN2/Encoder B) ↔ MKS TinyBee GPIO 17 (EXP1 Pin 8)  
   - LCD Pin 11 (BTN_ENC/Push Button) ↔ MKS TinyBee GPIO 13 (EXP1 Pin 2)

3. **If any continuity fails**, you have a wiring problem

## Method 2: Voltage Test (Power On)

1. **Power on the printer**
2. **Set multimeter to DC voltage mode**
3. **Test encoder pins while rotating**:

   **At rest (no rotation):**
   - Both GPIO 16 and GPIO 17 should read approximately 3.3V (pulled up)

   **While rotating encoder:**
   - You should see voltage changes (from 3.3V to 0V) on both pins
   - The pattern should be: 11 → 10 → 00 → 01 → 11 (for one direction)

## Method 3: Alternative Pin Test

If the standard pins don't work, try testing with different available GPIO pins:

**Available GPIO pins on EXP2 connector:**
- GPIO 14 (EXP2 Pin 8)  
- GPIO 12 (EXP2 Pin 6)
- GPIO 19 (EXP2 Pin 10)
- GPIO 18 (EXP2 Pin 9)

## Method 4: Simple G-Code Test 

Connect via USB serial terminal and send:
```
M119  ; Check endstop states - might show encoder pins if configured
```

## Method 5: Alternative LCD Test

If you have the **original working configuration**, what were the exact pin assignments that worked?

From your working Configuration.h, what LCD type was defined:
- `ZONESTAR_12864LCD`
- `REPRAP_DISCOUNT_SMART_CONTROLLER` 
- `MKS_MINI_12864`
- Something else?

## Quick Pin Swap Test

If you want to try different pins quickly, here are some options:

### Option A: Use EXP2 pins instead
```cpp
#define BTN_EN1    EXP2_08_PIN  // GPIO 14
#define BTN_EN2    EXP2_06_PIN  // GPIO 12  
#define BTN_ENC    EXP1_02_PIN  // GPIO 13 (keep same)
```

### Option B: Try different EXP1 pins
```cpp
#define BTN_EN1    EXP1_03_PIN  // GPIO 21
#define BTN_EN2    EXP1_04_PIN  // GPIO 4  
#define BTN_ENC    EXP1_02_PIN  // GPIO 13 (keep same)
```

## What to Report Back

Please test the continuity/voltage and let me know:
1. **Do all pins have proper continuity?**
2. **Do you see voltage changes when rotating the encoder?**
3. **What LCD type was originally working?**
4. **Does the LCD display work correctly (just encoder rotation is broken)?**

This will help us determine if it's a wiring issue, pin configuration issue, or hardware problem.