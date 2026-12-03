# Drone Security Analyst Agent
## Final Project Report

**Project:** Drone Security Analyst Agent  
**Purpose:** AI-assisted property security monitoring  
**Programming Language:** Python

---

## 1. Introduction

The Drone Security Analyst Agent is an AI-assisted security monitoring prototype designed to demonstrate how uploaded drone video and simulated telemetry can support property security monitoring.

The system processes video frames, detects supported object categories, tracks objects, records events, applies configurable alert rules, and generates AI-assisted security recommendations.

The prototype uses uploaded sample videos and simulated telemetry. It does not connect to a physical drone or receive live drone data.

## 2. Problem Statement

Traditional security monitoring requires people to continuously observe camera footage. Important events may be missed, and manually reviewing recorded videos can take considerable time.

This project demonstrates an automated approach to detecting, recording, indexing, and searching potentially important security events.

## 3. Project Objectives

- Process uploaded sample video and simulated telemetry.
- Detect people and general vehicle categories.
- Track detected objects across video frames.
- Monitor continuous person presence.
- Generate alerts based on configurable rules.
- Store detection records with timestamps.
- Support searching indexed records by object and timestamp.
- Generate AI-assisted event summaries and recommendations.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenCV | Video processing |
| YOLOv8 | Object detection |
| ByteTrack | Object tracking |
| ONNX Runtime | Vehicle classification inference |
| SQLite | Data storage and event indexing |
| Streamlit | Interactive dashboard |
| Ollama | Local AI model execution |
| Llama 3.2 1B | Event summaries and recommendations |
| Python unittest | Automated testing |

## 5. System Architecture

The system follows these main workflows:

1. A sample video is uploaded.
2. OpenCV processes the video frame by frame.
3. YOLOv8 detects supported object categories.
4. ByteTrack associates detections across frames.
5. Python monitors continuous person presence.
6. Configurable alert rules evaluate detected events.
7. SQLite stores video detection records and simulated frame information.
8. Ollama generates AI-assisted summaries and recommendations.
9. Streamlit displays the results and provides search functionality.

Simulated telemetry is provided separately and includes timestamps, locations, and altitude information.

Refer to `architecture.md` for the architecture diagrams.

## 6. Implementation

### 6.1 Simulated Telemetry

The prototype uses simulated telemetry information, including timestamps, locations, altitude, and event context.

These values provide sample operational context in the dashboard. They are not received from a physical drone.

### 6.2 Video Processing and Object Detection

OpenCV reads uploaded videos frame by frame.

YOLOv8 detects supported object categories, including people, cars, motorcycles, buses, and trucks.

ByteTrack associates detections with tracking IDs across video frames where possible.

### 6.3 Person Presence Monitoring and Alerts

The prototype monitors continuous person presence.

When a tracked person remains detected for at least the configured 10-second threshold, the system can generate a HIGH priority presence alert.

Continuous presence alone does not prove that a person is stationary or loitering. The alert therefore requires human verification.

### 6.4 Vehicle Analysis

The prototype estimates vehicle colour and attempts vehicle make/model classification using an ONNX-based model.

These predictions are experimental and may be uncertain. A detected truck does not independently confirm its manufacturer or specific model.

### 6.5 Database Management and Frame Indexing

SQLite stores simulated frame information and video detection records.

Video records include:

- Frame number.
- Timestamp in seconds.
- Detected object information.
- Tracking ID.
- Person-presence duration.
- Alert description and priority.
- Available vehicle information.

The dashboard supports searching video detection records by object keywords and timestamp ranges.

### 6.6 AI Recommendations

Ollama runs the Llama 3.2 1B model locally.

The AI component uses event information to generate summaries and practical security recommendations.

The recommendations are advisory. They do not independently establish suspicious behaviour or authorize security action.

### 6.7 Dashboard

The Streamlit dashboard provides:

- Video upload and processing.
- Object detection summaries.
- Detection logs.
- Searchable video records.
- Simulated telemetry information.
- Security alerts.
- AI-generated recommendations.
- Processed video playback.

## 7. Sample Results and Observations

The prototype demonstrated the following:

- A simulated vehicle event describing a blue Ford F150 at the Garage.
- A simulated person security event at the Main Gate.
- Object detection and tracking in uploaded sample video.
- Frame-level detection records stored in SQLite.
- Keyword and timestamp-based search.
- AI-generated recommendations displayed in the dashboard.
- Processed video playback.

### 7.1 Simulated Demonstration Alert

```text
DEMONSTRATION SECURITY ALERT

Event: Person detected near monitored area
Location: Main Gate
Timestamp: 00:01
Altitude: 50 metres (simulated)
Priority: HIGH

Source: Simulated demonstration data
```

### 7.2 Actual Video Analysis Result

During the verified actual-video test, no HIGH priority person alert was detected.

This is separate from the simulated demonstration alert.

The actual video detector monitors continuous person presence and does not independently verify stationary behaviour.

## 8. Testing and Validation

Five automated unit tests were executed successfully.

Command:

```bash
python -m unittest discover -s tests -v
```

### Automated test results

| Test | Result |
|---|---|
| Person-presence alert rule | PASS |
| Normal activity without alert | PASS |
| Alert processing | PASS |
| Database storage and search | PASS |
| HIGH priority video record storage | PASS |

**Total: 5 automated tests passed.**

### Manual verification

The following were manually verified:

- Streamlit dashboard opened successfully.
- Processed video played successfully.
- Truck keyword search returned matching results.
- Person search with a timestamp range returned matching results.
- Simulated telemetry was displayed.
- Simulated HIGH priority demonstration alert was displayed.
- AI recommendation output was displayed.

The actual video analysis did not generate a HIGH priority person alert during the verified test.

Refer to `testing.md` for detailed testing documentation.

## 9. AI Tools and Their Impact

### YOLOv8

Used for detecting supported object categories in uploaded video.

### ByteTrack

Used to associate detections across video frames.

### Ollama and Llama 3.2 1B

Used to generate event summaries and security recommendations locally.

### ONNX vehicle classification

Used to attempt vehicle make/model prediction. Its outputs may be uncertain.

### ChatGPT development assistance

ChatGPT was used as a development-support tool for code explanations, debugging guidance, documentation drafting, and refinement of project descriptions.

AI-generated suggestions were reviewed and the application was run and tested during development. ChatGPT assistance does not replace actual testing or independent verification.

## 10. Assumptions and Limitations

- The prototype processes uploaded videos rather than live drone feeds.
- Telemetry is simulated.
- YOLOv8 may produce false positives or missed detections.
- Continuous person presence does not prove stationary behaviour or loitering.
- Restricted-zone intrusion detection is not fully implemented.
- Vehicle colour and make/model predictions may be uncertain.
- Tracking IDs may change when detection is interrupted.
- Frame timestamps represent elapsed video time, not necessarily real-world event time.
- AI recommendations depend on the locally running Ollama model.
- Large-scale and multi-camera scalability have not been validated.
- Video summarization and follow-up question answering are future enhancements.
- All alerts and AI recommendations require human verification.

## 11. Future Improvements

- Integrate a vision-language model for richer scene understanding.
- Add restricted-zone detection.
- Improve stationary-person and loitering detection.
- Support multiple drone video streams.
- Add video summarization and follow-up question answering.
- Improve scalability through distributed processing and suitable storage.
- Add configurable alert thresholds and notification channels.
- Improve vehicle make, model, and colour recognition.

## 12. Conclusion

The Drone Security Analyst Agent demonstrates a prototype for AI-assisted security monitoring using uploaded video and simulated telemetry.

It combines object detection, object tracking, person-presence monitoring, database indexing, event search, configurable alerts, and locally generated AI recommendations in an interactive dashboard.

The prototype provides a foundation for a more advanced drone-assisted property security monitoring system.

## Additional AI Capabilities Implemented

### Vision-Language Analysis
Integrated Salesforce BLIP image captioning to generate natural-language descriptions from sampled video frames.

### Context Management
Implemented SQLite-based storage, chronological retrieval, and keyword search for frame descriptions.

### Video Summarization
Integrated Ollama Llama 3.2:1b to summarize sampled frame descriptions.

### Video Question Answering
Implemented question answering using stored video context.

### LangChain Agent
Created a LangChain agent with two tools:
- Retrieve complete video context.
- Search video descriptions by keyword.

### Database Performance Testing
Tested SQLite operations using 100, 500, and 1,000 sample records.

### Validation Results
- Original unit tests: 5 passed.
- BLIP frame analysis: 5 descriptions generated.
- Context storage and retrieval: successful.
- Video summarization: successful.
- Video question answering: successful.
- LangChain agent: successful.
- Database scalability test: successful.

### Limitations
- BLIP descriptions may be inaccurate.
- Only sampled video frames are analyzed.
- AI summaries and answers depend on generated descriptions.
- Vehicle identity across frames is not verified.
- Scalability testing covers database operations, not live drone processing.
- The system is a prototype and does not establish production-ready autonomous security monitoring.