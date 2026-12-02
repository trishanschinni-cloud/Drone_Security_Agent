
import cv2
import numpy as np


def detect_vehicle_color(image_path):
    image = cv2.imread(image_path)

    if image is None:
        return "Image not found"

    # Convert image from BGR to HSV
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    # Sample the central region of the image
    height, width = hsv.shape[:2]

    region = hsv[
        height // 4: 3 * height // 4,
        width // 4: 3 * width // 4
    ]

    # Calculate average colour
    average = np.mean(region, axis=(0, 1))
    hue, saturation, value = average

    if value < 60:
        color = "Black"
    elif saturation < 35 and value > 180:
        color = "White"
    elif saturation < 35:
        color = "Silver or Grey"
    elif hue < 10 or hue >= 170:
        color = "Red"
    elif hue < 25:
        color = "Orange or Brown"
    elif hue < 35:
        color = "Yellow"
    elif hue < 85:
        color = "Green"
    elif hue < 130:
        color = "Blue"
    else:
        color = "Unknown"

    return color


if __name__ == "__main__":
    image_path = "outputs/vehicle_sample.jpg"

    result = detect_vehicle_color(image_path)

    print("===== VEHICLE COLOUR ANALYSIS =====")
    print("Image:", image_path)
    print("Estimated colour:", result)
