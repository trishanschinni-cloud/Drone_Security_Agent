
def generate_alert(frame):
    activity = frame["activity"].lower()

    if activity == "loitering":
        return {
            "frame_id": frame["frame_id"],
            "timestamp": frame["timestamp"],
            "location": frame["location"],
            "event": "Possible loitering",
            "alert": (
                "Person detected near the monitored area "
                "for an extended period. Movement verification "
                "is required to confirm loitering."
            ),
            "priority": "HIGH",
            "verification_required": True
        }

    return None


def process_alerts(frames):
    alerts = []

    for frame in frames:
        alert = generate_alert(frame)

        if alert:
            alerts.append(alert)

    return alerts
