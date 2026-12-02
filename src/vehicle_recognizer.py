
import cv2
import numpy as np
import onnxruntime as ort
from pathlib import Path

# Model and label file paths
MODEL_PATH = Path("models/resnet50_cars_enhanced.onnx")
LABELS_PATH = Path("models/car_labels.txt")


def load_vehicle_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Vehicle model not found: {MODEL_PATH}"
        )

    if not LABELS_PATH.exists():
        raise FileNotFoundError(
            f"Vehicle labels not found: {LABELS_PATH}"
        )

    session = ort.InferenceSession(
        str(MODEL_PATH),
        providers=["CPUExecutionProvider"]
    )

    with open(LABELS_PATH, "r", encoding="utf-8") as file:
        labels = [
            line.strip()
            for line in file
            if line.strip()
        ]

    if len(labels) != 196:
        raise ValueError(
            f"Expected 196 labels, found {len(labels)}"
        )

    return session, labels


# Load model
session, VEHICLE_LABELS = load_vehicle_model()

input_name = session.get_inputs()[0].name


def recognize_vehicle(vehicle_image):
    """Recognize a vehicle make and model from an image crop."""

    if vehicle_image is None or vehicle_image.size == 0:
        return "Unknown", 0.0

    # Resize image
    image = cv2.resize(vehicle_image, (224, 224))

    # Convert BGR to RGB
    image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    # Normalize pixels
    image = image.astype(np.float32) / 255.0

    mean = np.array(
        [0.485, 0.456, 0.406],
        dtype=np.float32
    )

    std = np.array(
        [0.229, 0.224, 0.225],
        dtype=np.float32
    )

    image = (image - mean) / std

    # Convert image format
    image = np.transpose(image, (2, 0, 1))
    image = np.expand_dims(image, axis=0)

    # Run prediction
    predictions = session.run(
        None,
        {input_name: image}
    )[0]

    probabilities = predictions[0]

    # Convert logits to probabilities if necessary
    if (
        np.any(probabilities < 0)
        or not np.isclose(
            np.sum(probabilities),
            1.0,
            atol=0.01
        )
    ):

        probabilities = np.exp(
            probabilities - np.max(probabilities)
        )

        probabilities = probabilities / np.sum(
            probabilities
        )

    best_index = int(np.argmax(probabilities))

    confidence = float(
        probabilities[best_index]
    )

    vehicle_name = VEHICLE_LABELS[best_index]

    return vehicle_name, confidence


if __name__ == "__main__":

    image_path = "outputs/vehicle_sample.jpg"

    image = cv2.imread(image_path)

    print("\n===== VEHICLE MAKE AND MODEL RECOGNITION =====")

    if image is None:

        print("Vehicle image not found:", image_path)

    else:

        name, confidence = recognize_vehicle(image)

        print("Predicted vehicle:", name)
        print(f"Confidence: {confidence:.2%}")
