
import sqlite3
import subprocess
from pathlib import Path

import imageio_ffmpeg
import pandas as pd
import streamlit as st

from src.video_detector import detect_video
from src.database import (
    create_database,
    store_video_detections,
    search_video_detections
)
from src.ai_analyzer import generate_recommendation


# ==============================
# PAGE CONFIGURATION
# ==============================

st.set_page_config(
    page_title="Drone Security Analyst",
    page_icon="🚁",
    layout="wide"
)

st.title("🚁 Drone Security Analyst Agent")
st.write("AI-powered drone monitoring and security dashboard")

create_database()


# ==============================
# SIMULATED DRONE TELEMETRY
# ==============================

telemetry_records = [
    {
        "timestamp": "00:01",
        "location": "Main Gate",
        "altitude_m": 50,
        "event": "Person detected",
        "source": "Simulated"
    },
    {
        "timestamp": "12:00",
        "location": "Garage",
        "altitude_m": 60,
        "event": "Vehicle detected",
        "source": "Simulated"
    }
]

telemetry_df = pd.DataFrame(telemetry_records)

st.header("🚁 Simulated Drone Telemetry")

col1, col2, col3 = st.columns(3)

col1.metric("Drone Altitude", "50 metres")
col2.metric("Current Location", "Main Gate")
col3.metric("Telemetry Source", "Simulated")

st.dataframe(telemetry_df, width="stretch")

st.caption(
    "Telemetry values are simulated for demonstration. "
    "No physical drone or live telemetry connection is used."
)


# ==============================
# DATABASE CONNECTION
# ==============================

def load_data():
    conn = sqlite3.connect("drone_security.db")

    try:
        frames_df = pd.read_sql_query(
            "SELECT * FROM frames",
            conn
        )

        video_df = pd.read_sql_query(
            "SELECT * FROM video_detections ORDER BY timestamp_seconds",
            conn
        )

    finally:
        conn.close()

    return frames_df, video_df


# ==============================
# 1. VIDEO UPLOAD AND PROCESSING
# ==============================

st.header("1. Upload Security Video")

uploaded_video = st.file_uploader(
    "Upload a security video",
    type=["mp4", "avi", "mov"]
)

if uploaded_video is not None:

    input_folder = Path("data/videos")
    input_folder.mkdir(parents=True, exist_ok=True)

    input_path = input_folder / uploaded_video.name

    with open(input_path, "wb") as file:
        file.write(uploaded_video.getbuffer())

    st.success("Video uploaded successfully!")

    if st.button("Analyze Video"):

        with st.spinner("Analyzing video with YOLO..."):

            try:
                records = detect_video(input_path)

                store_video_detections(records)

                st.success(
                    f"Video analysis completed! "
                    f"{len(records)} detection records processed."
                )

                st.rerun()

            except Exception as error:
                st.error(f"Video processing failed: {error}")


# ==============================
# LOAD DATABASE DATA
# ==============================

frames_df, video_df = load_data()


# ==============================
# 2. DASHBOARD METRICS
# ==============================

st.header("2. Security Dashboard")

total_frames = len(frames_df)
total_detections = len(video_df)

if not video_df.empty:

    high_alerts = video_df[
        video_df["priority"].fillna("").str.upper() == "HIGH"
    ]

    total_high_alerts = len(high_alerts)

else:

    high_alerts = pd.DataFrame()
    total_high_alerts = 0


col1, col2, col3 = st.columns(3)

col1.metric("Simulated Frames", total_frames)
col2.metric("Video Detection Records", total_detections)
col3.metric("HIGH Priority Records", total_high_alerts)


# ==============================
# 3. OBJECT DETECTION SUMMARY
# ==============================

st.header("3. 📊 Object Detection Summary")

if not video_df.empty:

    object_categories = [
        "person", "car", "motorcycle", "bus", "truck"
    ]

    object_counts = {}

    for category in object_categories:

        object_counts[category.title()] = video_df[
            video_df["objects"].fillna("").str.contains(
                rf"\b{category}\b",
                case=False,
                regex=True
            )
        ].shape[0]

    summary_columns = st.columns(5)

    for column, (category, count) in zip(
        summary_columns,
        object_counts.items()
    ):
        column.metric(category, count)

    st.caption(
        "Counts represent video frames containing each object category, "
        "not unique objects."
    )

    chart_data = pd.DataFrame({
        "Object": list(object_counts.keys()),
        "Frames": list(object_counts.values())
    })

    st.bar_chart(chart_data.set_index("Object"))

else:

    st.info("Analyze a video to view object detection statistics.")


# ==============================
# 4. SIMULATED FRAME SEARCH
# ==============================

st.header("4. Search Simulated Security Frames")

if not frames_df.empty:

    keyword = st.text_input(
        "Search by object, location, or activity",
        key="simulated_frame_search"
    )

    if keyword:

        mask = (
            frames_df["description"].fillna("").str.contains(
                keyword, case=False
            )
            | frames_df["location"].fillna("").str.contains(
                keyword, case=False
            )
            | frames_df["objects"].fillna("").str.contains(
                keyword, case=False
            )
            | frames_df["activity"].fillna("").str.contains(
                keyword, case=False
            )
        )

        search_results = frames_df[mask]

        st.dataframe(search_results, width="stretch")

    else:

        st.dataframe(frames_df, width="stretch")

else:

    st.info("No simulated frame data available.")


# ==============================
# 5. VIDEO FRAME SEARCH
# ==============================

st.header("5. 🔎 Search Indexed Video Frames")

st.write("Search actual video detections by object and time.")

search_keyword = st.text_input(
    "Enter object or vehicle (example: truck, Ford, person)",
    key="video_search_keyword"
)

col_start, col_end = st.columns(2)

with col_start:

    start_time = st.number_input(
        "Start time (seconds)",
        min_value=0.0,
        value=0.0,
        step=1.0,
        key="video_start_time"
    )

with col_end:

    default_end = (
        float(video_df["timestamp_seconds"].max())
        if not video_df.empty
        else 3600.0
    )

    end_time = st.number_input(
        "End time (seconds)",
        min_value=0.0,
        value=max(default_end, 0.0),
        step=1.0,
        key="video_end_time"
    )


if st.button("Search Video Frames"):

    if end_time < start_time:

        st.error(
            "End time must be greater than or equal to start time."
        )

    else:

        try:

            results = search_video_detections(
                keyword=search_keyword.strip() or None,
                start_time=start_time,
                end_time=end_time
            )

            if results:

                columns = [
                    "id",
                    "frame_number",
                    "timestamp_seconds",
                    "objects",
                    "tracking_id",
                    "staying_seconds",
                    "alert",
                    "priority",
                    "vehicle_type",
                    "vehicle_color",
                    "make_model",
                    "model_confidence"
                ]

                results_df = pd.DataFrame(
                    results,
                    columns=columns
                )

                st.success(
                    f"Found {len(results_df)} matching video records."
                )

                st.dataframe(results_df, width="stretch")

            else:

                st.warning(
                    "No matching video records found. "
                    "Analyze a video first to create indexed records."
                )

        except Exception as error:

            st.error(f"Database search failed: {error}")


# ==============================
# 6. SIMULATED SECURITY ALERTS
# ==============================

st.header("6. 🚨 Simulated Security Alerts")

st.error(
    """
    🚨 HIGH PRIORITY ALERT

    Event: Person detected near monitored area
    Location: Main Gate
    Timestamp: 00:01
    Altitude: 50 metres (simulated)
    Priority: HIGH

    Note: Simulated demonstration alert.
    Human verification is required.
    """
)

st.caption(
    "This is simulated demonstration data, "
    "not a confirmed real video detection."
)


# ==============================
# 7. YOLO VIDEO DETECTION LOGS
# ==============================

st.header("7. YOLO Video Detection Logs")

if not video_df.empty:

    st.subheader("Vehicle Detection Details")

    vehicle_df = video_df[
        video_df["vehicle_type"].notna()
        & (video_df["vehicle_type"].astype(str).str.strip() != "")
    ]

    if not vehicle_df.empty:

        st.dataframe(
            vehicle_df[
                [
                    "vehicle_type",
                    "vehicle_color",
                    "make_model",
                    "model_confidence",
                    "tracking_id",
                    "timestamp_seconds"
                ]
            ],
            width="stretch"
        )

    else:

        st.info("No vehicle details available.")

    st.subheader("All YOLO Detection Logs")

    st.dataframe(video_df, width="stretch")

else:

    st.info("Upload and analyze a video to view detection logs.")


# ==============================
# 8. VIDEO SECURITY ALERTS
# ==============================

st.header("8. 🚨 Video Security Alerts")

if not high_alerts.empty:

    st.success(
        f"Found {len(high_alerts)} HIGH priority video alerts."
    )

    for _, alert in high_alerts.iterrows():

        st.error(
            f"""
            🚨 HIGH PRIORITY VIDEO ALERT

            Event: {alert['alert']}
            Tracking ID: {alert['tracking_id']}
            Staying Time: {alert['staying_seconds']} seconds
            Video Timestamp: {alert['timestamp_seconds']} seconds
            Location: Video camera view
            Priority: HIGH
            """
        )

else:

    st.info(
        "No HIGH priority alerts detected in actual video analysis."
    )

    st.warning(
        """
        🚨 DEMONSTRATION SECURITY ALERT

        Event: Person detected near monitored area
        Location: Main Gate
        Timestamp: 00:01
        Altitude: 50 metres (simulated)
        Priority: HIGH
        """
    )

    st.caption(
        "This is simulated demonstration data, "
        "not an actual video detection."
    )


# ==============================
# 9. AI SECURITY RECOMMENDATIONS
# ==============================

st.header("9. 🤖 AI Security Recommendations")

if st.button("Generate AI Security Recommendation"):

    with st.spinner("Generating AI security recommendation..."):

        try:

            if not high_alerts.empty:

                latest_alert = high_alerts.iloc[-1]

                recommendation = generate_recommendation(
                    event=latest_alert["alert"],
                    location="Video camera view",
                    tracking_id=latest_alert["tracking_id"],
                    staying_seconds=latest_alert["staying_seconds"]
                )

                st.caption(
                    "Recommendation based on actual indexed video alert."
                )

            else:

                recommendation = generate_recommendation(
                    event="Simulated person detection alert",
                    location="Main Gate",
                    tracking_id="SIMULATED",
                    staying_seconds=10
                )

                st.caption(
                    "Recommendation based on simulated demonstration data."
                )

            st.subheader("AI Analysis")

            st.success("Recommendation generated successfully.")

            st.write(recommendation)

        except Exception as error:

            st.error(
                f"AI recommendation failed: {error}"
            )


# ==============================
# 10. PROCESSED VIDEO
# ==============================

st.header("10. Processed Video")

output_path = Path("outputs/detected_video.mp4")
browser_video_path = Path("outputs/browser_video.mp4")

if output_path.exists() and output_path.stat().st_size > 0:

    needs_conversion = (
        not browser_video_path.exists()
        or browser_video_path.stat().st_size == 0
        or output_path.stat().st_mtime > browser_video_path.stat().st_mtime
    )

    if needs_conversion:

        try:

            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

            command = [
                ffmpeg_exe,
                "-y",
                "-i", str(output_path),
                "-vcodec", "libx264",
                "-pix_fmt", "yuv420p",
                "-movflags", "+faststart",
                str(browser_video_path)
            ]

            subprocess.run(
                command,
                check=True,
                capture_output=True
            )

        except subprocess.CalledProcessError as error:

            st.warning(
                "Processed video conversion failed. "
                "Detection logs are still available."
            )

            if error.stderr:

                st.code(
                    error.stderr.decode(
                        "utf-8",
                        errors="replace"
                    )[-1500:]
                )

        except Exception as error:

            st.warning(f"Video conversion issue: {error}")

    if (
        browser_video_path.exists()
        and browser_video_path.stat().st_size > 0
    ):

        st.success("Processed video is ready.")

        st.video(str(browser_video_path))

    else:

        st.warning(
            "Browser video is unavailable. "
            "Check the video conversion output above."
        )

else:

    st.info(
        "No processed video available. Upload and analyze a video first."
    )


# ==============================
# 11. DRONE SECURITY DETECTION
# ==============================

st.header("11. 🚁 Drone Security Detection")

st.caption(
    "Simulated security monitoring — no live drone connection."
)

detection_events = [

    {
        "object": "Truck",
        "vehicle": "Blue Ford F-150",
        "location": "Garage",
        "timestamp": "12:00",
        "seconds": 720,
        "altitude": 60,
        "message": "Blue Ford F-150 spotted at garage, 12:00."
    },

    {
        "object": "Person",
        "vehicle": "Person",
        "location": "Main Gate",
        "timestamp": "00:01",
        "seconds": 1,
        "altitude": 50,
        "message": "Person detected near Main Gate, 00:01."
    }

]


# VEHICLE DETECTION DEMONSTRATION

st.subheader("Vehicle Detection")

st.success("VEHICLE DETECTED")

st.markdown("### Blue Ford F-150")

st.write("Location: Garage")
st.write("Timestamp: 12:00")
st.write("Altitude: 60 metres (simulated)")


# PERSON DETECTION DEMONSTRATION

st.subheader("Person Detection")

st.error("HIGH PRIORITY ALERT")

st.write("Person detected near the monitored area.")
st.write("Location: Main Gate")
st.write("Timestamp: 00:01")
st.write("Altitude: 50 metres (simulated)")
st.write("Priority: HIGH")

st.warning(
    "Human verification is required before confirming suspicious activity."
)

st.caption(
    "Simulated security alert for project demonstration."
)


# ==============================
# COMBINED EVENT SEARCH
# ==============================

st.subheader("Indexed Event Search")

st.write(
    "Search simulated sample events and actual stored video detections."
)

simulation_query = st.text_input(
    "Search by object, vehicle or location",
    placeholder="Try truck, Ford F150, person or garage",
    key="combined_event_search"
)

sim_start, sim_end = st.columns(2)

with sim_start:

    sim_start_time = st.number_input(
        "Search start time (seconds)",
        min_value=0.0,
        value=0.0,
        key="combined_start_time"
    )

with sim_end:

    sim_end_time = st.number_input(
        "Search end time (seconds)",
        min_value=0.0,
        value=3600.0,
        key="combined_end_time"
    )


if st.button("Search All Events"):

    if sim_end_time < sim_start_time:

        st.error(
            "End time must be greater than or equal to start time."
        )

    else:

        query = simulation_query.strip().lower()

        # SEARCH SIMULATED EVENTS

        simulated_results = [

            event for event in detection_events

            if (
                (not query or query in str(event).lower())
                and sim_start_time <= event["seconds"] <= sim_end_time
            )

        ]

        st.subheader("Simulated Sample Events")

        if simulated_results:

            for event in simulated_results:

                if event["object"] == "Person":

                    st.error(event["message"])
                    st.write("Priority: HIGH")

                else:

                    st.success(event["message"])

                st.write(f"Location: {event['location']}")
                st.write(f"Timestamp: {event['timestamp']}")
                st.write(
                    f"Altitude: {event['altitude']} metres (simulated)"
                )

        else:

            st.info("No matching simulated sample events.")


        # SEARCH ACTUAL DATABASE EVENTS

        st.subheader("Actual Indexed Video Events")

        try:

            actual_results = search_video_detections(
                keyword=query or None,
                start_time=sim_start_time,
                end_time=sim_end_time
            )

            if actual_results:

                actual_columns = [
                    "id",
                    "frame_number",
                    "timestamp_seconds",
                    "objects",
                    "tracking_id",
                    "staying_seconds",
                    "alert",
                    "priority",
                    "vehicle_type",
                    "vehicle_color",
                    "make_model",
                    "model_confidence"
                ]

                actual_df = pd.DataFrame(
                    actual_results,
                    columns=actual_columns
                )

                st.success(
                    f"Found {len(actual_df)} actual indexed records."
                )

                st.dataframe(
                    actual_df,
                    width="stretch"
                )

            else:

                st.info(
                    "No matching actual video records in this time range."
                )

        except Exception as error:

            st.error(f"Database search failed: {error}")


# ==============================
# FOOTER
# ==============================

st.divider()

st.caption(
    "Drone Security Analyst Agent | AI-powered prototype"
)
