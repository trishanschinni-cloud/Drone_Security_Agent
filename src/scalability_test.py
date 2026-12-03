import json
import time
from src.context_manager import (
    initialize_context_database,
    save_frame_descriptions,
    get_video_context,
    search_video_context,
)

sizes = [100, 500, 1000]

for size in sizes:
    records = [
        {
            "timestamp_seconds": float(i * 5),
            "description": (
                f"Frame {i}: a blue truck visible in the parking area"
            )
        }
        for i in range(size)
    ]

    start = time.perf_counter()
    save_frame_descriptions(records)
    save_time = time.perf_counter() - start

    start = time.perf_counter()
    retrieved = get_video_context()
    read_time = time.perf_counter() - start

    start = time.perf_counter()
    results = search_video_context("truck")
    search_time = time.perf_counter() - start

    print(f"\nRecords tested: {size}")
    print(f"Records retrieved: {len(retrieved)}")
    print(f"Search results: {len(results)}")
    print(f"Save time: {save_time:.6f} seconds")
    print(f"Read time: {read_time:.6f} seconds")
    print(f"Search time: {search_time:.6f} seconds")

    # Restore the original BLIP video descriptions
with open("outputs/vlm_frame_descriptions.json", encoding="utf-8") as file:
    original_descriptions = json.load(file)

save_frame_descriptions(original_descriptions)

print("\nOriginal BLIP descriptions restored!")