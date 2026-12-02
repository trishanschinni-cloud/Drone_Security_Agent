# Testing Documentation
## Drone Security Analyst Agent

## 1. Objective

Testing verifies the functionality of the Drone Security Analyst Agent, including object detection, tracking, event storage, alert rules, database search, and AI-generated recommendations.

The testing process includes automated unit tests and manual dashboard verification.

## 2. Testing Environment

| Component | Configuration |
|---|---|
| Operating System | Windows |
| Programming Language | Python |
| Object Detection | YOLOv8 |
| Object Tracking | ByteTrack |
| Video Processing | OpenCV |
| Database | SQLite |
| AI Model | Llama 3.2 1B using Ollama |
| Dashboard | Streamlit |
| Testing Framework | Python unittest |

## 3. Automated Unit Test Cases

| Test Case | Description | Expected Result |
|---|---|---|
| TC01 | Test person-presence alert rule | HIGH priority alert generated when the configured condition is met |
| TC02 | Test normal activity | No HIGH priority alert generated |
| TC03 | Test alert processing | Alert records processed correctly |
| TC04 | Test frame storage and search | Matching frame returned from database |
| TC05 | Test HIGH priority video record storage | Detection record saved correctly in SQLite |

## 4. Test Execution

Run the following command from the project folder with the virtual environment activated:

```bash
python -m unittest discover -s tests -v
```

## 5. Automated Test Results

All five automated unit tests passed successfully.

| Test | Result |
|---|---|
| test_loitering_alert | PASS |
| test_normal_activity_no_alert | PASS |
| test_process_alerts | PASS |
| test_store_and_search_frame | PASS |
| test_store_high_priority_video_detection | PASS |

**Overall result: 5/5 automated tests passed.**

These tests verify selected application logic and database operations. They do not establish real-world detection accuracy.

## 6. Manual Video Processing Test

A sample security video was processed through the Streamlit dashboard.

### Observed results

- Processed video was displayed and playback was verified.
- YOLOv8 object detection was integrated into the video-processing pipeline.
- ByteTrack tracking was integrated.
- Continuous person-presence monitoring was implemented.
- Video detection records were stored in SQLite.
- The processed video was available in the dashboard.

### Actual alert result

During the verified actual-video analysis:

**No HIGH priority person alert was detected.**

This is an observed test result, not a failure of the demonstration alert feature. The video did not produce a person-presence event that met the configured alert condition during that test.

## 7. Manual Search and Dashboard Tests

| Test | Observed result |
|---|---|
| Open Streamlit dashboard | PASS |
| Play processed video | PASS |
| Search for truck | PASS |
| Search for person | PASS |
| Search for person using 00:00–00:05 time range | PASS |
| Display simulated telemetry | PASS |
| Display simulated HIGH priority alert | PASS |

### Simulated alert example

```text
DEMONSTRATION SECURITY ALERT

Event: Person detected near monitored area
Location: Main Gate
Timestamp: 00:01
Altitude: 50 metres (simulated)
Priority: HIGH

Source: Simulated demonstration data
```

This demonstration alert is separate from actual video detection results.

## 8. AI Recommendation Test

The AI recommendation feature was checked through the Streamlit dashboard.

Observed behaviour:

- The recommendation feature was available.
- A recommendation was displayed after activation.
- The output provided security guidance for human review.

The AI recommendation is decision support and does not independently verify whether an event is suspicious.

## 9. Additional Test Scenarios

The following scenarios describe expected system behaviour. They are not all independently verified test cases.

| Scenario | Expected System Behaviour |
|---|---|
| Person appears briefly | Record detection without a HIGH priority presence alert |
| Person remains in view beyond threshold | Generate a HIGH priority presence alert |
| Person disappears briefly | Allow a short detection gap |
| No person detected | Do not generate a person-presence alert |
| AI service unavailable | Handle the unavailable service |
| Invalid video file | Handle the video-processing error |

## 10. Limitations

- The prototype monitors continuous person presence, not confirmed stationary behaviour.
- A 10-second presence threshold does not prove loitering.
- Restricted-zone boundary detection is not fully implemented.
- Detection accuracy depends on video quality, lighting, and camera angle.
- Tracking IDs may change during difficult video conditions.
- Vehicle colour and make/model predictions may be uncertain.
- Large-scale and multi-camera performance have not been validated.
- Human verification is required before taking security action.

## 11. Conclusion

The prototype demonstrates an AI-assisted security monitoring workflow with video processing, object detection, tracking, event storage, database search, configurable alert rules, simulated telemetry, and AI-generated recommendations.

All five automated unit tests passed. Manual checks verified dashboard operation, processed video playback, keyword search, time-range search, simulated telemetry, and demonstration alerts.

Actual video analysis did not generate a HIGH priority person alert during the verified test. This result is documented separately from the simulated demonstration alert.

The prototype provides a foundation for further testing and development.