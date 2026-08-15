"""
Chapter 6 — Context Engineering and Memory

LangGraph example: conversation history compression.

After a configurable number of messages the agent summarises the full
conversation and replaces it with a compact summary message. This prevents
context window overflow while preserving the key facts, decisions, and open
questions from earlier in the conversation.

The compression node runs on every turn but only acts when the threshold
is crossed — making the cost transparent in the graph structure.
"""

import os
from typing_extensions import TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph


# Compress the history once the message count exceeds this limit.
COMPRESSION_THRESHOLD = 6

llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)


class ConversationState(TypedDict):
    messages: list[BaseMessage]
    summary: str
    compressed: bool


def maybe_compress(state: ConversationState) -> dict:
    """Summarise and compress history when the message count exceeds the threshold."""
    messages = state["messages"]

    if len(messages) < COMPRESSION_THRESHOLD:
        return {"compressed": False}

    # Exclude system messages from the summary text — they are preserved separately.
    dialogue = "\n".join(
        f"{'User' if isinstance(m, HumanMessage) else 'Assistant'}: {m.content}"
        for m in messages
        if not isinstance(m, SystemMessage)
    )

    summary_prompt = f"""Summarise this conversation concisely.
Preserve all key facts, decisions, and unresolved questions.
Return only the summary — no preamble.

Conversation:
{dialogue}""".strip()

    summary = llm.invoke(summary_prompt).content

    # Rebuild the message list: system messages + summary + most recent user turn.
    system_messages = [m for m in messages if isinstance(m, SystemMessage)]
    last_user = next(
        (m for m in reversed(messages) if isinstance(m, HumanMessage)), None
    )

    compressed_messages: list[BaseMessage] = system_messages + [
        SystemMessage(content=f"Summary of the conversation so far: {summary}")
    ]
    if last_user:
        compressed_messages.append(last_user)

    return {"messages": compressed_messages, "summary": summary, "compressed": True}


def respond(state: ConversationState) -> dict:
    """Generate the next assistant reply using the current (possibly compressed) context."""
    reply = llm.invoke(state["messages"])
    return {"messages": state["messages"] + [AIMessage(content=reply.content)]}


graph = StateGraph(ConversationState)
graph.add_node("maybe_compress", maybe_compress)
graph.add_node("respond", respond)

graph.add_edge(START, "maybe_compress")
graph.add_edge("maybe_compress", "respond")
graph.add_edge("respond", END)

agent = graph.compile()


if __name__ == "__main__":
    system = SystemMessage(content="You are a helpful enterprise AI assistant.")

    # Six turns will trigger one compression event, demonstrating the threshold.
    turns = [
        "What is the main risk with fully autonomous AI agents?",
        "How does human-in-the-loop help mitigate that?",
        "What is the performance cost of adding a human review step?",
        "Can the approval step be made asynchronous?",
        "What patterns exist for asynchronous approval workflows?",
        "Summarise the key design principle we have been discussing.",
    ]

    messages: list[BaseMessage] = [system]
    summary = ""

    for turn in turns:
        messages.append(HumanMessage(content=turn))
        result = agent.invoke(
            {"messages": messages, "summary": summary, "compressed": False}
        )

        messages = result["messages"]
        summary = result.get("summary", summary)

        ai_reply = next(
            (m for m in reversed(messages) if isinstance(m, AIMessage)), None
        )

        print(f"User : {turn}")
        print(f"Agent: {ai_reply.content if ai_reply else '(no reply)'}")
        if result.get("compressed"):
            print("[Context compressed — history replaced with summary]")
        print()
