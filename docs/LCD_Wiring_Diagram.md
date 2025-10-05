# MKS TinyBee to Zonestar 12864 LCD Wiring Diagram

## MKS TinyBee EXP1 and EXP2 Connector Pinouts

```
MKS TinyBee Board Connectors:

EXP1 Connector:                           EXP2 Connector:
   _____                                     _____
  | · · |  1-2 (149-13)                    | · · |  1-2 (19-18)  
  | · · |  3-4 (21-4)                      | · · |  3-4 (14-5)
  | · · |  5-6 (0-16)                      | · · |  5-6 (12-23)
  | · · |  7-8 (15-17)                     | · · |  7-8 (34-RST)
  | · · |  9-10 (GND-5V)                   | · · |  9-10 (GND-3.3V)
   ￣￣￣                                     ￣￣￣

Pin mapping:
EXP1_01_PIN = 149 (BEEPER - not connected)
EXP1_02_PIN = 13  (BTN_ENC - Encoder Push Button)
EXP1_03_PIN = 21  (LCD_PINS_ENABLE)
EXP1_04_PIN = 4   (LCD_PINS_RS)
EXP1_05_PIN = 0   (LCD_PINS_D4)
EXP1_06_PIN = 16  (BTN_EN1 - Encoder A)
EXP1_07_PIN = 15  (LCD_PINS_D6)
EXP1_08_PIN = 17  (BTN_EN2 - Encoder B)

EXP2_08_PIN = 14  (Not used for standard LCD)
EXP2_07_PIN = 5   (Not used for standard LCD)
EXP2_06_PIN = 12  (Not used for standard LCD)
EXP2_05_PIN = 23  (Not used for standard LCD)
```

## Zonestar 12864 LCD Standard Pinout

The Zonestar 12864 LCD typically uses this pinout:

```
Zonestar 12864 LCD Connector:
Pin 1:  VCC (5V)
Pin 2:  GND
Pin 3:  LCD_PINS_RS (Register Select)
Pin 4:  LCD_PINS_ENABLE
Pin 5:  LCD_PINS_D4
Pin 6:  LCD_PINS_D5 (if used)
Pin 7:  LCD_PINS_D6 (if used) 
Pin 8:  LCD_PINS_D7 (if used)
Pin 9:  BTN_EN1 (Encoder A)
Pin 10: BTN_EN2 (Encoder B) 
Pin 11: BTN_ENC (Encoder Push Button)
Pin 12: BEEPER (if present)
```

## Wiring Connection Table

| Zonestar 12864 LCD Pin | Function | MKS TinyBee Pin | EXP Connector |
|------------------------|----------|-----------------|---------------|
| 1 | VCC (5V) | 5V | EXP1 Pin 10 |
| 2 | GND | GND | EXP1 Pin 9 |
| 3 | LCD_RS | GPIO 4 | EXP1 Pin 4 |
| 4 | LCD_EN | GPIO 21 | EXP1 Pin 3 |
| 5 | LCD_D4 | GPIO 0 | EXP1 Pin 5 |
| 6 | LCD_D5 | GPIO 16 | EXP1 Pin 6 |
| 7 | LCD_D6 | GPIO 15 | EXP1 Pin 7 |
| 8 | LCD_D7 | GPIO 17 | EXP1 Pin 8 |
| 9 | BTN_EN1 (Encoder A) | GPIO 16 | EXP1 Pin 6 |
| 10 | BTN_EN2 (Encoder B) | GPIO 17 | EXP1 Pin 8 |
| 11 | BTN_ENC (Push Button) | GPIO 13 | EXP1 Pin 2 |
| 12 | BEEPER | GPIO 149 | EXP1 Pin 1 (Not connected) |

## Important Notes:

1. **Pin Conflict**: Notice that LCD_D5 and BTN_EN1 both use GPIO 16, and LCD_D7 and BTN_EN2 both use GPIO 17. This is normal for the Zonestar 12864 LCD as it shares pins between display and encoder functions.

2. **Common Issues**:
   - Check that your LCD uses the standard Zonestar pinout
   - Some LCD modules may have different pin arrangements
   - Ensure power connections (5V and GND) are correct
   - Check for loose connections

3. **Debugging Steps**:
   - First, verify the LCD displays something (even if encoder doesn't work)
   - If LCD doesn't work, check power and data pins
   - If LCD works but encoder doesn't, focus on pins 9, 10, and 11 of the LCD

## Physical Connection Verification:

To test if your wiring is correct:

1. **Power Test**: 
   - Measure 5V between LCD pin 1 (VCC) and pin 2 (GND)
   - Should read approximately 5V DC

2. **Encoder Test**:
   - Use a multimeter to check continuity between:
     - LCD Pin 9 (BTN_EN1) ↔ MKS TinyBee GPIO 16 (EXP1 Pin 6)
     - LCD Pin 10 (BTN_EN2) ↔ MKS TinyBee GPIO 17 (EXP1 Pin 8) 
     - LCD Pin 11 (BTN_ENC) ↔ MKS TinyBee GPIO 13 (EXP1 Pin 2)

3. **LCD Data Test**:
   - Check continuity for LCD data pins 3-8 to their corresponding MKS TinyBee GPIOs

If your LCD has a different pinout or if these connections don't work, you may need to check your specific LCD module's documentation or try different pin assignments in the firmware.