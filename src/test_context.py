import json

from src.context_manager import (
    save_frame_descriptions,
    get_video_context,
    search_video_context,
    build_video_context,
)

with open("outputs/vlm_frame_descriptions.json", encoding="utf-8") as file:
    descriptions = json.load(file)

save_frame_descriptions(descriptions)

print("Saved descriptions:", len(get_video_context()))

print("\nTruck search:")
print(search_video_context("truck"))

print("\nFull video context:")
print(build_video_context())