
import sqlite3

DATABASE_NAME = "drone_security.db"


def create_database():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS frames (
            frame_id INTEGER PRIMARY KEY,
            timestamp TEXT,
            location TEXT,
            altitude REAL,
            description TEXT,
            objects TEXT,
            activity TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS video_detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            frame_number INTEGER,
            timestamp_seconds REAL,
            objects TEXT,
            tracking_id INTEGER,
            staying_seconds REAL,
            alert TEXT,
            priority TEXT,
            vehicle_type TEXT,
            vehicle_color TEXT,
            make_model TEXT,
            model_confidence REAL
        )
    """)

    cursor.execute("PRAGMA table_info(video_detections)")
    existing_columns = [column[1] for column in cursor.fetchall()]

    required_columns = {
        "tracking_id": "INTEGER",
        "staying_seconds": "REAL",
        "alert": "TEXT",
        "priority": "TEXT",
        "vehicle_type": "TEXT",
        "vehicle_color": "TEXT",
        "make_model": "TEXT",
        "model_confidence": "REAL"
    }

    for column, data_type in required_columns.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE video_detections "
                f"ADD COLUMN {column} {data_type}"
            )

    conn.commit()
    conn.close()


def store_frame(frame):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO frames
        (frame_id, timestamp, location, altitude,
         description, objects, activity)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        frame["frame_id"],
        frame["timestamp"],
        frame["location"],
        frame["altitude"],
        frame["description"],
        ", ".join(frame["objects"]),
        frame["activity"]
    ))

    conn.commit()
    conn.close()


def search_frames(keyword):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM frames
        WHERE description LIKE ?
        OR location LIKE ?
        OR objects LIKE ?
        OR activity LIKE ?
    """, tuple([f"%{keyword}%"] * 4))

    results = cursor.fetchall()
    conn.close()

    return results


def store_video_detections(records):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM video_detections")

    for record in records:
        cursor.execute("""
            INSERT INTO video_detections (
                frame_number,
                timestamp_seconds,
                objects,
                tracking_id,
                staying_seconds,
                alert,
                priority,
                vehicle_type,
                vehicle_color,
                make_model,
                model_confidence
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record.get("frame_number"),
            record.get("timestamp_seconds"),
            record.get("objects"),
            record.get("tracking_id"),
            record.get("staying_seconds"),
            record.get("alert"),
            record.get("priority"),
            record.get("vehicle_type"),
            record.get("vehicle_color"),
            record.get("make_model"),
            record.get("model_confidence")
        ))

    conn.commit()
    conn.close()


def search_video_detections(
    keyword=None,
    start_time=None,
    end_time=None
):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    query = "SELECT * FROM video_detections WHERE 1=1"
    params = []

    if keyword:
        search_fields = [
            "objects",
            "vehicle_type",
            "vehicle_color",
            "make_model",
            "alert",
            "priority"
        ]

        conditions = [
            f"LOWER(COALESCE({field}, '')) LIKE LOWER(?)"
            for field in search_fields
        ]

        query += " AND (" + " OR ".join(conditions) + ")"
        params.extend([f"%{keyword}%"] * len(search_fields))

    if start_time is not None:
        query += " AND timestamp_seconds >= ?"
        params.append(float(start_time))

    if end_time is not None:
        query += " AND timestamp_seconds <= ?"
        params.append(float(end_time))

    query += " ORDER BY timestamp_seconds"

    cursor.execute(query, params)
    results = cursor.fetchall()

    conn.close()
    return results
