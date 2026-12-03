from langchain.agents import create_agent
from langchain.tools import tool
from langchain_ollama import ChatOllama

from src.context_manager import (
    build_video_context,
    search_video_context
)


@tool
def get_video_context() -> str:
    """Retrieve all timestamped descriptions from the analyzed video."""
    return build_video_context()


@tool
def search_video(keyword: str) -> str:
    """Search video descriptions for an object or keyword."""
    results = search_video_context(keyword)

    if not results:
        return f"No descriptions found for: {keyword}"

    return "\n".join(
        f"At {item['timestamp_seconds']} seconds: {item['description']}"
        for item in results
    )


llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)

agent = create_agent(
    model=llm,
    tools=[get_video_context, search_video],
    system_prompt=(
    "You are a drone security analyst. "
    "Always use the video tools when answering questions about the video. "
    "Carefully read the tool results before answering. "
    "If the tool results mention trucks, report that trucks are visible. "
    "Never contradict the information returned by the tools. "
    "Include timestamps when available. "
    "Do not assume that vehicles in different frames are different vehicles. "
    "Do not invent events, identities, or details. "
    "If the evidence is insufficient, explain the limitation."
)
    )


def ask_security_agent(question):
    result = agent.invoke({
        "messages": [{"role": "user", "content": question}]
    })

    return result["messages"][-1].content


if __name__ == "__main__":
    question = input("Ask the Drone Security Agent: ")
    print("\nAgent response:")
    print(ask_security_agent(question))