
import sqlite3

DATABASE_NAME = "drone_security.db"


def initialize_context_database():
    """Create a separate table for VLM frame descriptions."""
    with sqlite3.connect(DATABASE_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS vlm_context (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp_seconds REAL NOT NULL,
                description TEXT NOT NULL
            )
        """)


def save_frame_descriptions(descriptions):
    """Save timestamped BLIP descriptions to SQLite."""
    initialize_context_database()

    with sqlite3.connect(DATABASE_NAME) as conn:
        # Replace previous VLM results for a clean analysis run.
        conn.execute("DELETE FROM vlm_context")

        for item in descriptions:
            conn.execute("""
                INSERT INTO vlm_context
                (timestamp_seconds, description)
                VALUES (?, ?)
            """, (
                item["timestamp_seconds"],
                item["description"]
            ))


def get_video_context():
    """Retrieve all descriptions in chronological order."""
    initialize_context_database()

    with sqlite3.connect(DATABASE_NAME) as conn:
        rows = conn.execute("""
            SELECT timestamp_seconds, description
            FROM vlm_context
            ORDER BY timestamp_seconds
        """).fetchall()

    return [
        {
            "timestamp_seconds": row[0],
            "description": row[1]
        }
        for row in rows
    ]


def search_video_context(keyword):
    """Search descriptions using an object or activity keyword."""
    initialize_context_database()

    with sqlite3.connect(DATABASE_NAME) as conn:
        rows = conn.execute("""
            SELECT timestamp_seconds, description
            FROM vlm_context
            WHERE description LIKE ?
            ORDER BY timestamp_seconds
        """, (f"%{keyword}%",)).fetchall()

    return [
        {
            "timestamp_seconds": row[0],
            "description": row[1]
        }
        for row in rows
    ]


def build_video_context():
    """Build a chronological context summary from frame descriptions."""
    frames = get_video_context()

    if not frames:
        return "No video frame descriptions are available."

    return "\n".join(
        f"At {frame['timestamp_seconds']} seconds: "
        f"{frame['description']}"
        for frame in frames
    )
