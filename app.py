"""TraceFlow server: links ESP32-CAM images and RFID tag reads into one event record.

Run:  python app.py        (listens on 0.0.0.0:5000)
"""
import os
import sqlite3
import time
from flask import Flask, g, jsonify, render_template, request, send_from_directory

BASE = os.path.dirname(os.path.abspath(__file__))


def create_app(db_path=None, upload_dir=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.path.join(BASE, "traceflow.db")
    app.config["UPLOAD_DIR"] = upload_dir or os.path.join(BASE, "uploads")
    os.makedirs(app.config["UPLOAD_DIR"], exist_ok=True)

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    def init_db():
        conn = sqlite3.connect(app.config["DB_PATH"])
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tags(
                tag_id TEXT PRIMARY KEY,
                material TEXT NOT NULL,
                in_stock INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS events(
                event_id TEXT PRIMARY KEY,
                tag_id TEXT,
                distance_cm REAL,
                image_file TEXT,
                ts REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending');
            """
        )
        conn.commit()
        conn.close()

    init_db()

    def upsert_event(event_id, **fields):
        conn = db()
        row = conn.execute("SELECT 1 FROM events WHERE event_id=?", (event_id,)).fetchone()
        if row is None:
            conn.execute("INSERT INTO events(event_id, ts) VALUES(?,?)", (event_id, time.time()))
        for key, value in fields.items():
            conn.execute(f"UPDATE events SET {key}=? WHERE event_id=?", (value, event_id))
        conn.commit()

    # ---------- registration ----------
    @app.post("/api/tags")
    def register_tag():
        data = request.get_json(force=True)
        tag_id, material = data.get("tag_id"), data.get("material")
        if not tag_id or not material:
            return jsonify(error="tag_id and material are required"), 400
        conn = db()
        conn.execute(
            "INSERT INTO tags(tag_id, material, in_stock) VALUES(?,?,?) "
            "ON CONFLICT(tag_id) DO UPDATE SET material=excluded.material",
            (tag_id, material, int(data.get("in_stock", 0))),
        )
        conn.commit()
        return jsonify(ok=True), 201

    # ---------- device endpoints ----------
    @app.post("/api/image")
    def upload_image():
        """ESP32-CAM posts raw JPEG bytes: POST /api/image?event_id=<id>"""
        event_id = request.args.get("event_id")
        if not event_id or not request.data:
            return jsonify(error="event_id and JPEG body required"), 400
        safe = "".join(ch for ch in event_id if ch.isalnum() or ch in "-_")
        fname = f"{safe}.jpg"
        with open(os.path.join(app.config["UPLOAD_DIR"], fname), "wb") as fh:
            fh.write(request.data)
        upsert_event(event_id, image_file=fname)
        return jsonify(ok=True, image_file=fname), 201

    @app.post("/api/event")
    def post_event():
        """Controller posts: {event_id, tag_id (or null), distance_cm}"""
        data = request.get_json(force=True)
        event_id = data.get("event_id")
        if not event_id:
            return jsonify(error="event_id required"), 400
        tag_id = data.get("tag_id")
        conn = db()
        status = "unidentified"
        action = None
        if tag_id:
            tag = conn.execute("SELECT * FROM tags WHERE tag_id=?", (tag_id,)).fetchone()
            if tag is None:
                status = "unknown_tag"
            else:
                # Each identified event toggles the item between IN stock and OUT of stock.
                new_state = 0 if tag["in_stock"] else 1
                conn.execute("UPDATE tags SET in_stock=? WHERE tag_id=?", (new_state, tag_id))
                status = "identified"
                action = "IN" if new_state else "OUT"
        upsert_event(event_id, tag_id=tag_id, distance_cm=data.get("distance_cm"), status=status)
        return jsonify(ok=True, status=status, action=action), 201

    # ---------- read endpoints ----------
    @app.get("/api/stock")
    def stock():
        rows = db().execute(
            "SELECT material, COUNT(*) AS total_tags, SUM(in_stock) AS available "
            "FROM tags GROUP BY material ORDER BY material"
        ).fetchall()
        return jsonify([dict(r) for r in rows])

    @app.get("/api/events")
    def events():
        limit = min(int(request.args.get("limit", 20)), 200)
        rows = db().execute(
            "SELECT e.*, t.material FROM events e LEFT JOIN tags t ON t.tag_id=e.tag_id "
            "ORDER BY e.ts DESC LIMIT ?", (limit,)
        ).fetchall()
        return jsonify([dict(r) for r in rows])

    @app.get("/uploads/<path:name>")
    def uploads(name):
        return send_from_directory(app.config["UPLOAD_DIR"], name)

    @app.get("/")
    def dashboard():
        stock_rows = db().execute(
            "SELECT material, COUNT(*) AS total_tags, SUM(in_stock) AS available "
            "FROM tags GROUP BY material ORDER BY material"
        ).fetchall()
        event_rows = db().execute(
            "SELECT e.*, t.material FROM events e LEFT JOIN tags t ON t.tag_id=e.tag_id "
            "ORDER BY e.ts DESC LIMIT 15"
        ).fetchall()
        return render_template("index.html", stock=stock_rows, events=event_rows,
                               fmt=lambda t: time.strftime("%d %b %H:%M:%S", time.localtime(t)))

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000)
