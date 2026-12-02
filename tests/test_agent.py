
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.alert_system import generate_alert, process_alerts
from src.database import (
    create_database,
    store_frame,
    search_frames,
    store_video_detections
)


class TestDroneSecurityAgent(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.old_database_name = __import__(
            "src.database", fromlist=["DATABASE_NAME"]
        ).DATABASE_NAME

        import src.database as database
        database.DATABASE_NAME = str(
            Path(self.temp_dir.name) / "test_drone_security.db"
        )

        create_database()

        self.frame = {
            "frame_id": 3,
            "timestamp": "2026-12-02T12:10:00",
            "location": "Main Gate",
            "altitude": 15,
            "description": "A person is standing near the gate.",
            "objects": ["person"],
            "activity": "loitering"
        }

    def tearDown(self):
        import src.database as database
        database.DATABASE_NAME = self.old_database_name
        self.temp_dir.cleanup()

    def test_loitering_alert(self):
        alert = generate_alert(self.frame)

        self.assertIsNotNone(alert)
        self.assertEqual(alert["priority"], "HIGH")
        self.assertEqual(alert["location"], "Main Gate")

    def test_normal_activity_no_alert(self):
        normal_frame = self.frame.copy()
        normal_frame["activity"] = "walking"

        alert = generate_alert(normal_frame)

        self.assertIsNone(alert)

    def test_process_alerts(self):
        normal_frame = self.frame.copy()
        normal_frame["frame_id"] = 4
        normal_frame["activity"] = "walking"

        alerts = process_alerts([
            self.frame,
            normal_frame
        ])

        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["priority"], "HIGH")

    def test_store_and_search_frame(self):
        store_frame(self.frame)

        results = search_frames("person")

        self.assertEqual(len(results), 1)
        self.assertIn("Main Gate", results[0])

    def test_store_high_priority_video_detection(self):
        record = {
            "frame_number": 250,
            "timestamp_seconds": 10.0,
            "objects": "person",
            "tracking_id": 1,
            "staying_seconds": 10.0,
            "alert": "Person loitering detected",
            "priority": "HIGH"
        }

        store_video_detections([record])

        import src.database as database
        conn = sqlite3.connect(database.DATABASE_NAME)

        result = conn.execute(
            "SELECT priority, tracking_id FROM video_detections"
        ).fetchone()

        conn.close()

        self.assertEqual(result[0], "HIGH")
        self.assertEqual(result[1], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
