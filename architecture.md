# Drone Security Analyst Agent – System Architecture

## 1. System Overview

The Drone Security Analyst Agent is an AI-assisted security monitoring prototype. It combines uploaded video processing, object detection, object tracking, simulated telemetry, event storage, alert generation, and AI-assisted recommendations.

The prototype uses uploaded sample videos and simulated telemetry. It does not connect to a physical drone or receive live drone data.

## 2. Video Processing Architecture

```text
              Uploaded Sample Video
                       |
                       v
              OpenCV Frame Extraction
                       |
                       v
               YOLOv8 Detection
                       |
                       v
                ByteTrack Tracking
                       |
                       v
             Person Presence Monitoring
                       |
                       v
               Vehicle Analysis
             (Colour and Classification)
                       |
                       v
                Event Processing
                       |
             +---------+---------+
             |                   |
             v                   v
        SQLite Database     Alert Rules
             |                   |
             v                   v
       Frame-by-Frame       Security Alerts
          Indexing
             |
             v
       Search by Object
        and Timestamp
             |
             v
       Streamlit Dashboard
```

## 3. Simulated Telemetry Architecture

Simulated drone telemetry is provided separately from the video-processing pipeline.

```text
          Simulated Telemetry
                   |
                   v
          Timestamp and Location
                   |
                   v
             Altitude
                   |
                   v
          Event Context
                   |
                   v
            SQLite Database
                   |
                   v
         Contextual Event Search
                   |
                   v
          Streamlit Dashboard
```

The telemetry data represents sample operational information. It is not received from a physical drone.

## 4. AI Analysis Architecture

```text
          Stored Detection Events
                    |
                    v
              Ollama LLM
           (Llama 3.2:1b)
                    |
                    v
          Event Summary Generation
                    |
                    v
        Security Recommendation
                    |
                    v
          Streamlit Dashboard
```

The language model provides decision-support recommendations. It does not independently confirm suspicious behaviour or authorize security actions.

## 5. Main System Components

| Component | Technology | Purpose |
|---|---|---|
| Video processing | OpenCV | Extract video frames |
| Object detection | YOLOv8 | Detect supported object categories |
| Object tracking | ByteTrack | Associate detections across frames |
| Person monitoring | Python | Calculate continuous person-presence duration |
| Vehicle colour estimation | OpenCV and NumPy | Estimate vehicle colour |
| Vehicle classification | ONNX Runtime | Attempt vehicle make/model prediction |
| Event processing | Python | Record detections and apply alert rules |
| Database | SQLite | Store frame and video detection records |
| AI analysis | Ollama – Llama 3.2 1B | Generate summaries and recommendations |
| Dashboard | Streamlit | Display detections, alerts and search results |
| Testing | Python unittest | Verify selected system functionality |

## 6. Data Pipeline

### 6.1 Video Data

1. The user provides an uploaded sample video.
2. OpenCV reads the video frame by frame.
3. YOLOv8 detects supported objects.
4. ByteTrack associates detections with tracking IDs where possible.
5. Person-presence duration is calculated.
6. Vehicle colour and experimental make/model classification are attempted.
7. Frame-level detection records are stored in SQLite.
8. The dashboard provides search and visualization.

### 6.2 Simulated Telemetry

The prototype uses simulated telemetry to represent drone operational context.

Telemetry fields include:

- Timestamp: simulated event date and time.
- Location: monitored area, such as Main Gate or Garage.
- Altitude: simulated drone altitude in metres.
- Event context: associated security event or activity.

**Limitation:** Telemetry is simulated and is not received from a physical drone.

## 7. Database Design

The SQLite database uses two main tables.

### 7.1 frames

Stores simulated frame and contextual information.

| Field | Description |
|---|---|
| frame_id | Frame identifier |
| timestamp | Event timestamp |
| location | Monitored location |
| altitude | Simulated altitude |
| description | Frame description |
| objects | Detected objects |
| activity | Associated activity |

### 7.2 video_detections

Stores video-processing records.

| Field | Description |
|---|---|
| id | Database record identifier |
| frame_number | Video frame number |
| timestamp_seconds | Elapsed video time |
| objects | Objects detected in the frame |
| tracking_id | Associated tracking ID |
| staying_seconds | Calculated person-presence duration |
| alert | Alert description |
| priority | Alert priority |
| vehicle_type | Detected vehicle category |
| vehicle_color | Estimated vehicle colour |
| make_model | Predicted vehicle make/model |
| model_confidence | Classification confidence |

The database supports searching records by object and time range.

## 8. Alert Workflow

1. The video detector identifies a person.
2. ByteTrack provides a tracking ID when available.
3. The system calculates continuous presence duration.
4. When the configured 10-second threshold is reached, a HIGH priority presence alert can be generated.
5. The alert is stored with the video detection record.
6. The dashboard displays the result for human review.

**Important distinction:** Continuous presence does not prove that a person is stationary or loitering. Actual video alerts and simulated demonstration alerts are displayed separately.

## 9. Scalability Considerations

Potential future improvements include:

- Separating video processing and dashboard services.
- Using parallel workers for multiple video streams.
- Migrating to a scalable database for larger event volumes.
- Using cloud storage for video and extracted frames.
- Configuring different alert thresholds and monitoring zones.

These are proposed design improvements. Large-scale and multi-camera scalability have not yet been validated through testing.

## 10. Current Limitations

- The prototype processes uploaded sample videos, not live drone feeds.
- Drone telemetry is simulated.
- Person-presence duration does not independently verify stationary behaviour.
- Restricted-area and gate-zone intrusion detection are not fully implemented.
- Vehicle colour estimates may be affected by lighting and image quality.
- Vehicle make/model classification is experimental and may be uncertain.
- Tracking IDs may change when detection is interrupted.
- AI recommendations require human verification.
- Video summarization and follow-up question answering remain future enhancements.

## 11. Conclusion

The architecture demonstrates an AI-assisted security monitoring workflow combining computer vision, object tracking, person-presence monitoring, simulated telemetry, frame indexing, database search, rule-based alerts, and AI-generated recommendations.

It provides a foundation for future development of a more complete drone-based security monitoring system.