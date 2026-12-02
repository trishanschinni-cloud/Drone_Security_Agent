
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO

from src.vehicle_recognizer import recognize_vehicle


# Configuration
LOITERING_THRESHOLD = 10
MAX_MISSING_SECONDS = 2

DETECTION_CLASSES = [0, 2, 3, 5, 7]
VEHICLE_CLASSES = ["car", "truck", "bus", "motorcycle"]

MODEL_CONFIDENCE_THRESHOLD = 0.20


def detect_vehicle_color(vehicle_image):

    if vehicle_image is None or vehicle_image.size == 0:
        return "Unknown"

    hsv = cv2.cvtColor(vehicle_image, cv2.COLOR_BGR2HSV)

    pixels = hsv.reshape(-1, 3)
    pixels = pixels[pixels[:, 2] > 40]

    if len(pixels) == 0:
        return "Unknown"

    hue = float(np.median(pixels[:, 0]))
    saturation = float(np.median(pixels[:, 1]))
    value = float(np.median(pixels[:, 2]))

    if value < 65:
        return "Black"
    elif saturation < 35 and value > 180:
        return "White"
    elif saturation < 35:
        return "Silver/Grey"
    elif hue < 10 or hue >= 170:
        return "Red"
    elif hue < 25:
        return "Orange/Brown"
    elif hue < 35:
        return "Yellow"
    elif hue < 85:
        return "Green"
    elif hue < 130:
        return "Blue"
    else:
        return "Unknown"


def detect_video(video_path):

    model = YOLO("yolov8n.pt")

    cap = cv2.VideoCapture(str(video_path))

    if not cap.isOpened():
        raise ValueError("Could not open input video.")

    output_folder = Path("outputs")
    output_folder.mkdir(exist_ok=True)

    output_path = output_folder / "detected_video.mp4"

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        fps = 25

    writer = cv2.VideoWriter(
        str(output_path),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    if not writer.isOpened():
        cap.release()
        raise ValueError("Could not create output video.")

    person_tracks = {}
    logged_vehicle_tracks = set()
    vehicle_recognition_cache = {}
    detection_records = []

    frame_count = 0

    print("\n===== DRONE SECURITY ANALYST =====")
    print("Starting frame-by-frame video indexing...")

    try:

        while True:

            success, frame = cap.read()

            if not success:
                break

            current_time = frame_count / fps

            results = model.track(
                frame,
                persist=True,
                tracker="bytetrack.yaml",
                classes=DETECTION_CLASSES,
                verbose=False
            )

            annotated_frame = frame.copy()

            frame_objects = []
            frame_tracking_ids = []
            frame_alerts = []
            frame_vehicles = []

            maximum_staying_time = 0
            frame_priority = "NORMAL"

            if results[0].boxes is not None:

                boxes = results[0].boxes

                if len(boxes) > 0:

                    coordinates = boxes.xyxy.cpu().tolist()
                    confidences = boxes.conf.cpu().tolist()
                    class_ids = boxes.cls.int().cpu().tolist()

                    if boxes.id is not None:
                        tracking_ids = boxes.id.int().cpu().tolist()
                    else:
                        tracking_ids = [None] * len(coordinates)

                    for track_id, box, confidence, class_id in zip(
                        tracking_ids,
                        coordinates,
                        confidences,
                        class_ids
                    ):

                        object_name = model.names[class_id]

                        x1, y1, x2, y2 = map(int, box)

                        x1 = max(0, min(x1, width))
                        x2 = max(0, min(x2, width))
                        y1 = max(0, min(y1, height))
                        y2 = max(0, min(y2, height))

                        staying_time = 0
                        vehicle_color = "N/A"
                        make_model = "N/A"
                        model_confidence = 0.0

                        # Vehicle recognition
                        if object_name in VEHICLE_CLASSES:

                            vehicle_crop = frame[y1:y2, x1:x2]

                            vehicle_color = detect_vehicle_color(
                                vehicle_crop
                            )

                            vehicle_key = (
                                (object_name, track_id)
                                if track_id is not None else None
                            )

                            if (
                                vehicle_key is not None
                                and vehicle_key in vehicle_recognition_cache
                            ):

                                make_model, model_confidence = (
                                    vehicle_recognition_cache[vehicle_key]
                                )

                            elif vehicle_crop.size > 0:

                                try:

                                    predicted_name, predicted_confidence = (
                                        recognize_vehicle(vehicle_crop)
                                    )

                                    model_confidence = float(
                                        predicted_confidence
                                    )

                                    if (
                                        model_confidence
                                        >= MODEL_CONFIDENCE_THRESHOLD
                                    ):
                                        make_model = predicted_name
                                    else:
                                        make_model = "Uncertain"

                                    if vehicle_key is not None:
                                        vehicle_recognition_cache[
                                            vehicle_key
                                        ] = (
                                            make_model,
                                            model_confidence
                                        )

                                except Exception as error:

                                    make_model = "Recognition error"
                                    print(
                                        "Vehicle recognition error:",
                                        error
                                    )

                            frame_vehicles.append({
                                "vehicle_type": object_name.title(),
                                "vehicle_color": vehicle_color,
                                "make_model": make_model,
                                "model_confidence": model_confidence
                            })

                        # Person presence tracking
                        if object_name == "person" and track_id is not None:

                            frame_tracking_ids.append(track_id)

                            if track_id not in person_tracks:

                                person_tracks[track_id] = {
                                    "start_time": current_time,
                                    "last_seen": current_time,
                                    "alerted": False
                                }

                            track = person_tracks[track_id]

                            if (
                                current_time - track["last_seen"]
                                > MAX_MISSING_SECONDS
                            ):

                                track["start_time"] = current_time
                                track["alerted"] = False

                            track["last_seen"] = current_time

                            staying_time = (
                                current_time - track["start_time"]
                            )

                            maximum_staying_time = max(
                                maximum_staying_time,
                                staying_time
                            )

                        elif track_id is not None:

                            frame_tracking_ids.append(track_id)

                        # Vehicle logging
                        if object_name in VEHICLE_CLASSES:

                            vehicle_key = (
                                object_name,
                                track_id if track_id is not None
                                else frame_count
                            )

                            if vehicle_key not in logged_vehicle_tracks:

                                logged_vehicle_tracks.add(vehicle_key)

                                minutes = int(current_time // 60)
                                seconds = int(current_time % 60)

                                print("\n===== VEHICLE DETECTION LOG =====")
                                print(f"Vehicle type: {object_name.title()}")
                                print(f"Estimated colour: {vehicle_color}")
                                print(f"Predicted make/model: {make_model}")
                                print(
                                    f"Model confidence: {model_confidence:.2%}"
                                )
                                print(f"Tracking ID: {track_id}")
                                print(
                                    f"Timestamp: {minutes:02d}:{seconds:02d}"
                                )
                                print(
                                    f"YOLO confidence: {confidence:.2f}"
                                )

                        # Frame indexing description
                        if track_id is not None:

                            object_description = (
                                f"{object_name} "
                                f"(ID: {track_id}, "
                                f"confidence: {confidence:.2f})"
                            )

                        else:

                            object_description = (
                                f"{object_name} "
                                f"(confidence: {confidence:.2f})"
                            )

                        if object_name in VEHICLE_CLASSES:

                            object_description += (
                                f", estimated colour: {vehicle_color}, "
                                f"predicted make/model: {make_model}"
                            )

                        frame_objects.append(object_description)

                        # Presence-duration alert
                        if (
                            object_name == "person"
                            and track_id is not None
                            and staying_time >= LOITERING_THRESHOLD
                        ):

                            color = (0, 0, 255)

                            status = (
                                "HIGH PRIORITY: PERSON PRESENCE"
                            )

                            alert = (
                                "Person detected for 10 seconds; "
                                "verification required"
                            )

                            frame_priority = "HIGH"
                            frame_alerts.append(alert)

                        elif object_name == "person":

                            color = (0, 255, 0)
                            status = "Person detected"

                        else:

                            color = (255, 165, 0)
                            status = f"{object_name.title()} detected"

                        cv2.rectangle(
                            annotated_frame,
                            (x1, y1),
                            (x2, y2),
                            color,
                            2
                        )

                        if object_name in VEHICLE_CLASSES:

                            label = (
                                f"{object_name.title()} | "
                                f"{vehicle_color} | {make_model}"
                            )

                        elif track_id is not None:

                            label = f"{object_name} ID: {track_id}"

                        else:

                            label = object_name

                        cv2.putText(
                            annotated_frame,
                            label,
                            (x1, max(20, y1 - 40)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.55,
                            color,
                            2
                        )

                        cv2.putText(
                            annotated_frame,
                            f"YOLO Confidence: {confidence:.2f}",
                            (x1, max(40, y1 - 15)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.55,
                            color,
                            2
                        )

                        if object_name == "person":

                            cv2.putText(
                                annotated_frame,
                                f"Presence: {staying_time:.1f} sec",
                                (x1, min(height - 10, y2 + 20)),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.6,
                                color,
                                2
                            )

                        cv2.putText(
                            annotated_frame,
                            status,
                            (x1, min(height - 10, y2 + 45)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            color,
                            2
                        )

                        # Print alert only once per person track
                        if (
                            object_name == "person"
                            and track_id is not None
                            and staying_time >= LOITERING_THRESHOLD
                            and not person_tracks[track_id]["alerted"]
                        ):

                            print("\nHIGH PRIORITY ALERT!")
                            print("Location: Video camera view")
                            print(f"Person Tracking ID: {track_id}")
                            print(
                                f"Continuous presence: "
                                f"{staying_time:.1f} seconds"
                            )
                            print(
                                "Alert reason: Person presence threshold "
                                "reached."
                            )
                            print(
                                "Verification required: stationary "
                                "behaviour is not confirmed."
                            )

                            person_tracks[track_id]["alerted"] = True

            if not frame_objects:
                frame_objects = ["no objects detected"]

            # Save first vehicle's details for this frame
            vehicle_details = (
                frame_vehicles[0] if frame_vehicles else {}
            )

            detection_records.append({

                "frame_number": frame_count,

                "timestamp_seconds": round(current_time, 3),

                "objects": "; ".join(frame_objects),

                "tracking_id": (
                    frame_tracking_ids[0]
                    if frame_tracking_ids else None
                ),

                "staying_seconds": round(maximum_staying_time, 2),

                "alert": (
                    "; ".join(sorted(set(frame_alerts)))
                    if frame_alerts else "No alert"
                ),

                "priority": frame_priority,

                "vehicle_type": vehicle_details.get(
                    "vehicle_type"
                ),

                "vehicle_color": vehicle_details.get(
                    "vehicle_color"
                ),

                "make_model": vehicle_details.get(
                    "make_model"
                ),

                "model_confidence": vehicle_details.get(
                    "model_confidence"
                )

            })

            writer.write(annotated_frame)

            frame_count += 1

            if frame_count % 100 == 0:
                print(f"Indexed video frames: {frame_count}")

    finally:

        cap.release()
        writer.release()

    print("\n===== VIDEO ANALYSIS COMPLETED =====")
    print("Total frames processed:", frame_count)
    print("Total indexed frame records:", len(detection_records))
    print(
        "Unique tracked vehicle detections:",
        len(logged_vehicle_tracks)
    )
    print("Output saved at:", output_path)

    return detection_records


if __name__ == "__main__":

    records = detect_video("data/videos/security_test.mp4")

    print("\nFirst five indexed frame records:")

    for record in records[:5]:
        print(record)
