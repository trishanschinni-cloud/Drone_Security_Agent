
import cv2
import torch
from PIL import Image
from transformers import BlipProcessor, BlipForConditionalGeneration


MODEL_NAME = "Salesforce/blip-image-captioning-base"

_processor = None
_model = None


def load_model():
    """Load the BLIP image-captioning model once."""
    global _processor, _model

    if _processor is None or _model is None:
        print("Loading BLIP vision-language model...")

        _processor = BlipProcessor.from_pretrained(MODEL_NAME)
        _model = BlipForConditionalGeneration.from_pretrained(
            MODEL_NAME
        )

        _model.eval()
        print("BLIP model loaded successfully.")

    return _processor, _model


def describe_frame(frame):
    """
    Generate a natural-language description
    from an OpenCV video frame.
    """
    processor, model = load_model()

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = Image.fromarray(rgb_frame)

    inputs = processor(
        images=image,
        return_tensors="pt"
    )

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=50
        )

    description = processor.decode(
        output[0],
        skip_special_tokens=True
    )

    return description


def describe_video(video_path, interval_seconds=5, max_frames=12):
    """
    Describe selected frames from a video.
    Returns timestamp and description for each frame.
    """
    capture = cv2.VideoCapture(video_path)

    if not capture.isOpened():
        raise ValueError(f"Cannot open video: {video_path}")

    fps = capture.get(cv2.CAP_PROP_FPS)

    if not fps or fps <= 0:
        capture.release()
        raise ValueError("Could not determine video FPS.")

    frame_interval = max(1, int(fps * interval_seconds))
    results = []
    frame_index = 0

    try:
        while len(results) < max_frames:
            success, frame = capture.read()

            if not success:
                break

            if frame_index % frame_interval == 0:
                timestamp = frame_index / fps
                description = describe_frame(frame)

                results.append({
                    "timestamp_seconds": round(timestamp, 2),
                    "description": description
                })

                print(
                    f"Frame at {timestamp:.2f}s: {description}"
                )

            frame_index += 1

    finally:
        capture.release()

    return results
