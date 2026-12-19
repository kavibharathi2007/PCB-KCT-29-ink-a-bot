![PCB-KCT-29-ink-a-bot](./traceflow_concept.jpg)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Hackathon](https://img.shields.io/badge/PCB%20Cupid-Hardware%20Hackathon%204.0-blue.svg)](https://github.com/<your-username>/TEAM-29)
[![Ultrasonic](https://img.shields.io/badge/Ultrasonic-Auto%20Detection-orange.svg)](firmware/controller/controller.ino)
[![ESP32-CAM](https://img.shields.io/badge/ESP32--CAM-Image%20Capture-red.svg)](firmware/esp32_cam/esp32_cam.ino)
[![RFID](https://img.shields.io/badge/RFID-Material%20ID-blue.svg)](hardware/README.md)
[![Backend](https://img.shields.io/badge/Python-Flask%20%2B%20SQLite-brightgreen.svg)](server/app.py)
[![Tests](https://img.shields.io/badge/tests-5%20passing-brightgreen.svg)](tests/test_server.py)
[![Team](https://img.shields.io/badge/Team-29-brightgreen.svg)](https://github.com/<your-username>/TEAM-29) 

TraceFlow: Smart Material Tracking for Factories
Team 29 | Sri Ramakrishna Institute of Technology | PCB Cupid Hardware Hackathon 4.0
TraceFlow is a low-cost smart station that tracks factory materials automatically. When material comes close, an ultrasonic sensor detects it, an ESP32-CAM captures its image, and an RFID reader identifies it from its tag. The image, tag ID and time are saved as one record, so the factory always sees what is available, with no manual entry.
> **Detect, capture, identify, update.**
![TraceFlow concept](images/traceflow_concept.jpg)
Concept rendering of the station (ultrasonic sensor, RFID reader and material bays).
Why it matters
Only 16% of surveyed manufacturers report real-time monitoring across production, and 33% call real-time visibility a major quality challenge (Zebra Technologies, 2024 Manufacturing Vision Study).
Manual stock registers lag behind the shop floor, causing missing material, wasted offcuts and stock-outs.
How it works
![Architecture](images/system_architecture.png)
The HC-SR04 measures distance continuously. Three consecutive readings below the threshold count as an arrival (debouncing).
The ESP32 controller calls the ESP32-CAM, which captures a JPEG and uploads it to the server.
The controller waits up to 5 seconds for an RFID tag scan on the RC522.
The controller posts the event (event ID, tag ID or null, distance) to the Flask server.
The server links the image and the tag by event ID, updates availability and shows everything on the dashboard. An event with no tag read is saved as unidentified and flagged.
Each identified event toggles the tagged item between IN stock and OUT of stock, and the dashboard counts available items per material.
Repository layout
```
TEAM-29/
├── README.md
├── docs/                      Project documentation, pitch deck, test plan
├── images/                    Concept image and architecture diagram
├── firmware/
│   ├── controller/            ESP32: ultrasonic + RFID + event logic
│   └── esp32_cam/             ESP32-CAM: capture and upload
├── server/                    Flask + SQLite backend and live dashboard
├── ai/
│   ├── classifier/            MobileNetV2 material classifier + mismatch alert
│   └── forecast/              Demand forecasting (linear regression vs mean baseline)
├── hardware/                  Pin map, BOM, PCB files and DFM checklist
└── tests/                     Server tests (pytest)
```
Quick start
1. Run the server and dashboard
```bash
cd server
pip install -r requirements.txt
python app.py                      # http://localhost:5000
python seed_demo.py                # optional: register demo tags
```
2. Flash the devices (Arduino IDE)
In both `firmware/controller/` and `firmware/esp32_cam/`, copy `config.h.example` to `config.h` and enter your Wi-Fi details, the server URL and the camera IP.
Install the MFRC522 library for the controller.
Flash `controller.ino` to the ESP32 (board: ESP32 Dev Module) and `esp32_cam.ino` to the ESP32-CAM (board: AI Thinker ESP32-CAM).
Open the controller's serial monitor (115200 baud). Scan a tag, copy its UID, and register it:
```bash
curl -X POST http://localhost:5000/api/tags \
  -H "Content-Type: application/json" \
  -d '{"tag_id":"04A1B2C3","material":"Aluminium billet"}'
```
See hardware/README.md for the pin map. The HC-SR04 ECHO pin is 5 V: use a voltage divider into the ESP32.
3. Run the tests
```bash
pip install -r server/requirements.txt pytest
python -m pytest tests
```
API
Method	Endpoint	Purpose
POST	`/api/tags`	Register a tag: `{tag_id, material}`
POST	`/api/image?event_id=ID`	Camera uploads raw JPEG bytes
POST	`/api/event`	Controller posts `{event_id, tag_id, distance_cm}`
GET	`/api/stock`	Availability per material
GET	`/api/events?limit=20`	Recent events with image file names
GET	`/`	Live dashboard (refreshes every 5 s)
AI layer
Module	Purpose	Script
Material classifier	Checks the photo against the RFID result (transfer learning, MobileNetV2)	`ai/classifier/train.py`, `predict.py`
Mismatch alert	Flags wrong or mislabelled items when image and tag disagree	`ai/classifier/predict.py --rfid-material ...`
Demand forecasting	Predicts days until stock-out; picks linear regression or mean baseline by held-out MAE	`ai/forecast/forecast.py`
```bash
pip install -r ai/requirements.txt
python ai/forecast/forecast.py --demo          # simulated data, for a quick check only
python ai/classifier/train.py --data ai/classifier/data --epochs 10
```
The classifier is a second opinion and does not replace RFID. Report forecast accuracy only after at least about seven days of real data.
Documentation
Project documentation (PDF) and Word version
Pitch deck (PDF)
Test plan
Limitations
The ultrasonic sensor measures distance only. It cannot identify a material or measure weight.
The camera gives visual evidence. Classifier accuracy depends on lighting and a consistent background.
RFID needs a tag on every item.
Performance in dusty, noisy factories must be validated in a pilot.
Team 29
Name	Role
Kamalesh R	    Project lead, embedded systems and electronics
[Joshika]	      [Mechanical design and fabrication]
[Kavibharathi]	[Dashboard, analytics and validation]
[Arivumathi]  	[Assigning and Testing]

Sri Ramakrishna Institute of Technology, Computer Science Engineering.
