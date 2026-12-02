
import json
from src.database import create_database, store_frame
from src.alert_system import process_alerts


def main():
    with open("data/simulated_frames.json", "r") as file:
        frames = json.load(file)

    create_database()

    for frame in frames:
        store_frame(frame)

    print("\n===== DRONE SECURITY ANALYST =====")
    print("Frames processed:", len(frames))

    print("\n===== VEHICLE DETECTION LOG =====")

    for frame in frames:
        if frame["activity"] == "vehicle parked":
            print(frame["description"])

    alerts = process_alerts(frames)

    print("\n===== SECURITY ALERTS =====")

    if alerts:
        for alert in alerts:
            print("\nAlert:", alert["alert"])
            print("Location:", alert["location"])
            print("Timestamp:", alert["timestamp"])
            print("Priority:", alert["priority"])
    else:
        print("No suspicious activity detected.")


if __name__ == "__main__":
    main()
