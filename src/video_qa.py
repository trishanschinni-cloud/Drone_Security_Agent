import requests
from src.context_manager import build_video_context


def ask_video_question(question):
    context = build_video_context()

    prompt = f"""
    You are a drone security analyst answering questions about a video.

    Use only the timestamped frame descriptions below.
    Do not invent details or assume that vehicles in different frames
    are different vehicles.
    If the descriptions do not contain the answer, say so clearly.

    VIDEO CONTEXT:
    {context}

    QUESTION:
    {question}

    ANSWER:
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
    question = input("Ask a question about the video: ")
    print("\nAI Answer:")
    print(ask_video_question(question))