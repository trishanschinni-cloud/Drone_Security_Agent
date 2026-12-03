# Feature Specification
## Drone Security Analyst Agent

## 1. Overview

The Drone Security Analyst Agent is an AI-assisted security monitoring prototype designed to demonstrate how drone-based monitoring can support property security.

The prototype processes uploaded sample videos and simulated telemetry. It uses object detection, object tracking, event indexing, alert rules, database search, and AI-generated recommendations.

The current implementation is a demonstration prototype. It does not connect to a physical drone or receive live drone telemetry.

## 2. Value to Property Owners

- Helps reduce manual review of security videos.
- Identifies supported people and vehicle categories.
- Records detected events for later searching.
- Generates configurable presence-duration alerts.
- Provides AI-assisted event summaries and recommendations.
- Displays security information through an interactive dashboard.

## 3. Functional Requirements

### Requirement 1: Video and Telemetry Processing

**Description:** The system should process sample drone video and simulated telemetry information.

**Inputs:**
- Uploaded sample video.
- Simulated timestamps.
- Simulated location information.
- Simulated altitude information.

**Implementation status:** Implemented for uploaded sample videos and simulated telemetry.

**Expected output:** Processed video frames, detection records, and contextual telemetry displayed in the dashboard.

### Requirement 2: Object Detection and Tracking

**Description:** The system should detect supported objects and associate detections across video frames.

**Technologies:**
- YOLOv8 for object detection.
- ByteTrack for object tracking.
- OpenCV for video frame processing.

**Implementation status:** Implemented for supported object categories.

**Expected output:** Detected object categories, confidence values, tracking IDs where available, and annotated video.

### Requirement 3: Person Presence Monitoring

**Description:** Monitor the continuous presence of detected people and apply a configurable threshold.

**Rule:** A HIGH priority presence alert can be generated when continuous detected presence reaches the configured 10-second threshold.

**Implementation status:** Partially implemented.

**Limitation:** Continuous presence does not independently prove that a person is stationary or loitering. Actual stationary-behaviour verification requires additional motion and position analysis.

### Requirement 4: Vehicle Analysis

**Description:** Estimate vehicle colour and attempt vehicle make/model classification.

**Technologies:**
- OpenCV and NumPy for colour estimation.
- ONNX Runtime for vehicle classification.

**Implementation status:** Partially implemented.

**Limitations:**
- Colour estimates may be affected by lighting and video quality.
- Make/model predictions may be uncertain.
- The classification model may not support every vehicle category.

### Requirement 5: Event Storage and Frame Indexing

**Description:** Store video detection records and simulated frame information in SQLite.

**Database tables:**
- `frames`
- `video_detections`

**Implementation status:** Implemented.

**Expected output:** Frame-level records containing timestamps, object descriptions, tracking information, alerts, and available vehicle information.

### Requirement 6: Event Search

**Description:** Allow users to retrieve relevant stored records.

**Search capabilities:**
- Object keyword search.
- Time-range search.
- Retrieval of matching event records.

**Implementation status:** Implemented and manually tested for truck and person searches with a time range.

### Requirement 7: AI Summaries and Recommendations

**Description:** Use a locally running language model to generate event summaries and security recommendations.

**Technology:** Ollama with Llama 3.2 1B.

**Implementation status:** AI recommendation feature is integrated into the dashboard and has been verified during previous dashboard testing.

**Limitation:** Recommendations are decision-support outputs and require human verification.

### Requirement 8: Dashboard

**Description:** Display processed video, detection records, simulated telemetry, alerts, search results, and AI recommendations.

**Technology:** Streamlit.

**Implementation status:** Implemented and manually verified.

## 4. AI Capabilities

| AI component | Technology | Purpose |
|---|---|---|
| Object detection | YOLOv8 | Detect supported object categories |
| Object tracking | ByteTrack | Associate detections across frames |
| Vehicle classification | ONNX model | Attempt make/model prediction |
| Language model | Ollama Llama 3.2 1B | Generate summaries and recommendations |

## 5. Expected Demonstration Outputs

The following are examples of simulated demonstration events, not confirmed real-world detections.

### Example 1: Vehicle Event

```text
Vehicle: Blue Ford F150
Location: Garage
Timestamp: 12:00
Source: Simulated demonstration event
```

### Example 2: Person Security Event

```text
Event: Person detected near monitored area
Location: Main Gate
Timestamp: 00:01
Altitude: 50 metres (simulated)
Priority: HIGH
Source: Simulated demonstration event
```

The actual video analysis did not produce a HIGH priority person alert during the verified test. The demonstration alert must remain clearly labelled as simulated.

## 6. Success Criteria

| Success criterion | Status |
|---|---|
| Process uploaded sample video | Verified |
| Detect supported objects | Verified |
| Track objects across frames | Implemented |
| Store frame-level detection records | Implemented |
| Search by object keyword | Verified |
| Search using time range | Verified |
| Generate configurable presence alerts | Implemented; no HIGH alert in verified actual-video test |
| Display simulated telemetry | Verified |
| Generate AI recommendations | Verified in dashboard |
| Automated unit testing | 5 tests passed |
| Validate large-scale performance | Not yet tested |
| Live drone integration | Future work |

## 7. Non-Functional Requirements

- **Usability:** Provide a dashboard that is easy to operate.
- **Maintainability:** Organize code into separate modules.
- **Data storage:** Store searchable detection records using SQLite.
- **Reliability:** Handle missing detections and uncertain predictions where possible.
- **Transparency:** Clearly distinguish simulated events from actual video detections.

## 8. Future Enhancements

- Real drone telemetry integration.
- Restricted-area and gate-zone intrusion detection.
- Improved stationary behaviour and loitering verification.
- More accurate vehicle classification.
- Video summarization and generated captions.
- Natural-language follow-up questions about recorded events.
- Multi-camera tracking.
- Scalability and performance testing.
- Real-time notifications.

## 9. Limitations

- The prototype processes uploaded videos rather than live drone streams.
- Telemetry is simulated.
- Continuous person presence does not prove loitering.
- Vehicle colour and make/model predictions may be inaccurate.
- Tracking IDs may change when detection is interrupted.
- Large-scale and multi-camera performance has not been validated.
- AI recommendations require human review before security action.

## 10. Conclusion

The Drone Security Analyst Agent demonstrates a prototype workflow combining video processing, object detection, object tracking, simulated telemetry, frame indexing, event search, configurable alerts, and AI-generated recommendations.

The system provides a foundation for future development into a more complete drone-assisted property security platform.

## Implemented Advanced Features

| Feature | Implementation |
|---|---|
| Frame descriptions | BLIP image captioning |
| Context management | SQLite storage and keyword search |
| Video summarization | Ollama Llama 3.2:1b |
| Video question answering | Context-based LLM responses |
| AI agent | LangChain with two retrieval tools |
| Performance testing | SQLite tests with 100, 500, and 1,000 records |

## Feature Limitations

- Frame descriptions may contain errors.
- Analysis uses sampled frames rather than every video frame.
- Vehicle identity is not verified across frames.
- Performance testing does not establish real-time drone scalability.