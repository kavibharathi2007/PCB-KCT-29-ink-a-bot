"""Register a few demo tags on a running server:  python seed_demo.py http://localhost:5000
Replace the tag IDs with the UIDs printed by the controller's serial monitor."""
import json
import sys
import urllib.request

base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5000"
tags = [("04A1B2C3", "Aluminium billet"), ("04D4E5F6", "PCB laminate"), ("04778899", "PLA filament spool")]
for tag_id, material in tags:
    req = urllib.request.Request(base + "/api/tags", data=json.dumps({"tag_id": tag_id, "material": material}).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    print(tag_id, material, urllib.request.urlopen(req).status)
