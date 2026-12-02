
import sqlite3

conn = sqlite3.connect("drone_security.db")
cursor = conn.cursor()

cursor.execute("""
    SELECT COUNT(*), MAX(staying_seconds)
    FROM video_detections
    WHERE objects LIKE '%person%'
""")

print("Person frames and maximum presence:", cursor.fetchone())

cursor.execute("""
    SELECT frame_number, timestamp_seconds,
           tracking_id, staying_seconds, alert, priority
    FROM video_detections
    WHERE objects LIKE '%person%'
    AND alert != 'No alert'
    LIMIT 10
""")

print("Person alerts:", cursor.fetchall())

conn.close()
