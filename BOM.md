# Bill of materials (one TraceFlow station)

| Item | Part | Qty | Notes |
|---|---|---|---|
| Controller | ESP32 DevKit module | 1 | Runs event logic |
| Camera | ESP32-CAM (AI-Thinker, OV2640) | 1 | Captures images on command |
| Ultrasonic sensor | HC-SR04 | 1 | Detects arrival |
| RFID reader | RC522 (13.56 MHz) | 1 | Reads tags |
| RFID tags | MIFARE 13.56 MHz tags or cards | per item | One per tracked item |
| Level shifting | Resistors for ECHO divider (1 kΩ, 2 kΩ) | 1 set | Protects 3.3 V input |
| Power | 5 V supply, 3.3 V regulator, decoupling capacitors | 1 set | Size for camera current peaks |
| Connectors | Headers or JST / screw terminals | as needed | Field-replaceable sensor wiring |
| Indicators | Status LEDs and resistors | as needed | Power, Wi-Fi, activity |
| PCB | Custom controller board | 1 | See `hardware/pcb/` |
| Enclosure | Acrylic | 1 | Holds sensors at fixed positions |

Add your actual prices and part numbers in your own copy of this table.
