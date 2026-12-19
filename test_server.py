import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "server"))
import pytest
from app import create_app


@pytest.fixture()
def client(tmp_path):
    app = create_app(db_path=str(tmp_path / "t.db"), upload_dir=str(tmp_path / "up"))
    return app.test_client()


def register(client):
    r = client.post("/api/tags", json={"tag_id": "RFID-0427", "material": "Aluminium billet"})
    assert r.status_code == 201


def test_identified_event_toggles_stock(client):
    register(client)
    client.post("/api/image?event_id=evt-1", data=b"\xff\xd8fakejpeg", content_type="image/jpeg")
    r = client.post("/api/event", json={"event_id": "evt-1", "tag_id": "RFID-0427", "distance_cm": 8.5})
    assert r.get_json()["status"] == "identified" and r.get_json()["action"] == "IN"
    stock = client.get("/api/stock").get_json()
    assert stock[0]["available"] == 1
    ev = client.get("/api/events").get_json()[0]
    assert ev["image_file"] == "evt-1.jpg" and ev["tag_id"] == "RFID-0427"
    r2 = client.post("/api/event", json={"event_id": "evt-2", "tag_id": "RFID-0427", "distance_cm": 9})
    assert r2.get_json()["action"] == "OUT"
    assert client.get("/api/stock").get_json()[0]["available"] == 0


def test_event_without_tag_is_flagged(client):
    r = client.post("/api/event", json={"event_id": "evt-3", "tag_id": None, "distance_cm": 7})
    assert r.get_json()["status"] == "unidentified"


def test_image_can_arrive_after_event(client):
    register(client)
    client.post("/api/event", json={"event_id": "evt-4", "tag_id": "RFID-0427", "distance_cm": 6})
    client.post("/api/image?event_id=evt-4", data=b"\xff\xd8x", content_type="image/jpeg")
    ev = client.get("/api/events").get_json()[0]
    assert ev["image_file"] == "evt-4.jpg" and ev["status"] == "identified"


def test_unknown_tag(client):
    r = client.post("/api/event", json={"event_id": "evt-5", "tag_id": "NOPE", "distance_cm": 5})
    assert r.get_json()["status"] == "unknown_tag"


def test_dashboard_renders(client):
    register(client)
    assert b"Live material availability" in client.get("/").data
