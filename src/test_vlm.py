
import json
from src.vlm_analyzer import describe_video

VIDEO_PATH = "data/videos/security_test.mp4"

print("Starting BLIP video analysis...")

results = describe_video(
    VIDEO_PATH,
    interval_seconds=5,
    max_frames=12
)

with open("outputs/vlm_frame_descriptions.json", "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4)

print("\nVLM ANALYSIS COMPLETE")
print("Frames described:", len(results))
print("Saved to outputs/vlm_frame_descriptions.json")
