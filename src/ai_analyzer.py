
import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:1b"


def generate_recommendation(event, location, tracking_id, staying_seconds):

    prompt = f"""
    You are a security monitoring assistant.

    Analyze this detected event:
    Event: {event}
    Location: {location}
    Tracking ID: {tracking_id}
    Continuous presence: {staying_seconds} seconds.

    Provide:
    1. A short summary of the event.
    2. A practical security recommendation.

    Be factual. Do not assume that the person is committing a crime.
    Recommend human verification before taking action.
    Keep the answer short and professional.
    """

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False
            },
            timeout=60
        )

        response.raise_for_status()

        result = response.json()

        return result.get(
            "response",
            "No recommendation was generated."
        )

    except requests.exceptions.RequestException as error:
        return f"AI service unavailable: {error}"
