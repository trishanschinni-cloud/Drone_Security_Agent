import requests
from src.context_manager import build_video_context


def summarize_video():
    context = build_video_context()

    prompt = f"""
    You are a drone security analyst.

    Summarize the following timestamped video frame descriptions.
    Mention the visible objects and how the scene changes over time.

    Do not invent events or details that are not in the descriptions.
    Remember that these are AI-generated frame captions and may contain errors.

    Video context:
    {context}
    """

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3.2:1b",
            "prompt": prompt,
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()
    return response.json()["response"]


if __name__ == "__main__":
    print("Generating video summary...\n")
    print(summarize_video())