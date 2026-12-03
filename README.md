# 🚁 Drone Security Analyst Agent

## 1. Project Overview

The Drone Security Analyst Agent is an AI-assisted security monitoring prototype designed to demonstrate how docked drones can support property security monitoring.

The prototype processes uploaded sample videos and simulated security telemetry. It detects and tracks objects, records frame-level events, applies configurable alert rules, stores searchable records, and provides AI-generated summaries and security recommendations.

This is a prototype using uploaded video and simulated telemetry. It does not connect to a physical drone or provide live drone-feed monitoring.

## 2. Key Features

- Video processing using OpenCV.
- Object detection using YOLOv8.
- Object tracking using ByteTrack.
- Continuous person-presence monitoring.
- Configurable 10-second person-presence alert threshold.
- Estimated vehicle colour recognition.
- Experimental vehicle make/model classification.
- Frame-by-frame video detection records.
- Simulated telemetry records, including location and altitude.
- SQLite database for storing detection records.
- Search by object and time range.
- AI-generated event summaries and recommendations using Ollama.
- Interactive Streamlit dashboard.
- Automated unit tests.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| YOLOv8 | Object detection |
| ByteTrack | Object tracking |
| OpenCV | Video processing |
| ONNX Runtime | Vehicle classification model inference |
| SQLite | Event and detection storage |
| Streamlit | Interactive dashboard |
| Ollama - Llama 3.2 1B | AI summaries and recommendations |
| NumPy and Pandas | Data handling |
| Unittest | Automated testing |

## 4. Project Architecture

### Video-processing pipeline

```text
Uploaded Drone Video
        |
        v
OpenCV Frame Extraction
        |
        v
YOLOv8 Object Detection
        |
        v
ByteTrack Object Tracking
        |
        v
Person Presence Monitoring
        |
        v
Event and Alert Rules
        |
        v
SQLite Detection Database
        |
        +------------------+
        |                  |
        v                  v
   Frame Search       AI Analysis
                           |
                           v
                    Ollama LLM
                           |
                           v
                 Security Recommendations
                           |
                           v
                  Streamlit Dashboard
```

### Simulated telemetry pipeline

```text
Simulated Telemetry
        |
        v
Timestamp, Location,
Altitude and Context
        |
        v
SQLite Database
        |
        v
Dashboard and Event Search
```

The telemetry pipeline is separate from the uploaded-video processing pipeline. Telemetry values are simulated and are not received from a physical drone.

## 5. Project Structure

```text
FlytBase_Drone_Security_Agent/
│
├── data/
│   ├── simulated_frames.json
│   └── videos/
│       ├── security_test.mp4
│       └── security_test_2.mp4
│
├── src/
│   ├── database.py
│   ├── alert_system.py
│   ├── video_detector.py
│   ├── ai_analyzer.py
│   ├── vehicle_analyzer.py
│   └── vehicle_recognizer.py
│
├── models/
│   ├── resnet50_cars_enhanced.onnx
│   └── car_labels.txt
│
├── tests/
│   └── test_agent.py
│
├── outputs/
│   ├── detected_video.mp4
│   └── vehicle_sample.jpg
│
├── screenshots/
│
├── videos/
│
├── main.py
├── app.py
├── requirements.txt
├── feature_spec.md
├── architecture.md
├── testing.md
├── FINAL_REPORT.md
└── README.md
```

Additional files and folders may be present in the working project.

## 6. Installation and Setup

### Step 1: Create a virtual environment

```bash
python -m venv venv
```

### Step 2: Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install Ollama

Install Ollama separately, then download the language model:

```bash
ollama pull llama3.2:1b
```

Make sure Ollama is running before using the AI recommendation feature.

### Step 5: Run the dashboard

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal.

### Step 6: Run automated tests

```bash
python -m unittest discover -s tests -v
```

## 7. How the System Works

1. The user selects or uploads a sample security video.
2. OpenCV extracts video frames.
3. YOLOv8 detects supported object categories.
4. ByteTrack maintains object tracking IDs where possible.
5. The system monitors continuous person presence.
6. A configurable threshold is used to generate a HIGH priority presence alert.
7. Vehicle analysis estimates colour and attempts make/model classification.
8. Frame-level detection records are stored in SQLite.
9. Users can search detection records by object and time range.
10. Simulated telemetry is displayed separately in the dashboard.
11. Ollama generates AI-assisted event summaries and security recommendations.
12. The Streamlit dashboard displays the results.

## 8. AI Models and Development Tools

### YOLOv8

YOLOv8 is used for object detection. It identifies supported object categories, including people, cars, motorcycles, buses, and trucks.

### ByteTrack

ByteTrack is used to associate detections across video frames and maintain tracking IDs.

### Vehicle classification model

An ONNX-based vehicle classification model is integrated to attempt vehicle make/model prediction. Its output is experimental and may be uncertain, especially for vehicles outside the model's supported classes.

Vehicle colour is estimated using image colour information. It is not guaranteed to be accurate.

### Ollama - Llama 3.2 1B

A locally running language model is used to generate event summaries and security recommendations.

Its recommendations are decision-support outputs and do not independently establish suspicious behaviour.

### ChatGPT assistance

ChatGPT was used as a development-support tool to help with code explanations, debugging guidance, documentation drafting, and refinement of project descriptions.

The project code was reviewed and tested during development. AI-generated suggestions were checked against the working prototype. ChatGPT was not used as a substitute for actual system testing.

## 9. Testing and Results

Automated tests were executed using:

```bash
python -m unittest discover -s tests -v
```

### Test results

| Test case | Result |
|---|---|
| Person presence alert rule | PASS |
| Normal activity without alert | PASS |
| Alert processing | PASS |
| Frame storage and search | PASS |
| HIGH priority video record storage | PASS |

**Total: 5 automated tests passed.**

### Manual dashboard verification

- Streamlit dashboard opened successfully.
- Processed video playback was verified.
- Truck keyword search returned matching results.
- Person search with a time range returned matching results.
- Simulated HIGH priority demonstration alert was displayed separately from actual video analysis.

During the verified actual-video analysis, no HIGH priority person alert was detected. The demonstration alert is simulated data and must not be interpreted as an actual video detection.

## 10. Assumptions and Limitations

- Uploaded sample videos are used instead of live drone footage.
- Telemetry values such as location and altitude are simulated.
- YOLOv8 can produce false positives and missed detections.
- ByteTrack tracking IDs may change when detection is interrupted.
- The 10-second threshold measures continuous detected person presence; it does not independently verify stationary behaviour or prove loitering.
- Vehicle colour is an estimate and may be affected by lighting and video quality.
- Vehicle make/model predictions are experimental and may be uncertain.
- Frame timestamps represent elapsed video-processing time, not necessarily real-world event time.
- The AI recommendation feature requires a locally running Ollama model.
- Restricted-zone intrusion detection is not fully implemented.
- Large-scale performance and multi-camera scalability have not yet been validated.
- Video summarization and follow-up question answering are future enhancements.
- All security alerts and AI recommendations require human verification before action.

## 11. Future Improvements

- Add restricted-area and gate-zone detection.
- Improve stationary behaviour and loitering verification.
- Improve vehicle classification accuracy.
- Integrate real drone telemetry.
- Add video summarization and natural-language follow-up questions.
- Improve multi-camera tracking.
- Perform scalability and performance testing.
- Add real-time notification support.

## 12. Conclusion

The Drone Security Analyst Agent demonstrates an AI-assisted security monitoring workflow that combines computer vision, object tracking, person-presence monitoring, database indexing, simulated telemetry, alert rules, and AI-generated recommendations.

The prototype provides a foundation for further development of intelligent drone-based property monitoring. Its current outputs are intended for demonstration and decision support, with human verification required before security action.

## Advanced AI Features

### 1. Vision-Language Model (BLIP)
- Uses Salesforce BLIP image captioning.
- Generates natural-language descriptions of sampled video frames.
- Records timestamps for each description.

### 2. Video Context Manager
- Stores frame descriptions in SQLite.
- Retrieves descriptions chronologically.
- Supports keyword-based searches.

### 3. AI Video Summarization
- Uses Ollama with Llama 3.2:1b.
- Summarizes timestamped frame descriptions.

### 4. Video Question Answering
- Allows users to ask questions about analyzed video.
- Uses saved frame descriptions as context.

### 5. LangChain Security Agent
- Built using LangChain and LangChain Ollama.
- Includes tools for retrieving and searching video context.

### 6. Database Scalability Test
- Tests 100, 500, and 1,000 sample records.
- Measures SQLite storage, retrieval, and search time.

## Running the New Features

Run these commands from the project root:

```bash
python -m src.test_vlm
python -m src.test_context
python -m src.video_summarizer
python -m src.video_qa
python -m src.security_agent
python -m src.scalability_test