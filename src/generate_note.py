from src.client import client


SYSTEM_PROMPT = """You are a technical note-taking assistant.
Convert conversation transcripts into clean, structured Markdown notes.
Always use emoji headings, tables where appropriate, and code blocks for any code examples.
Be concise — do not repeat the full transcript."""


def format_transcript(messages: list[dict]) -> str:
    return "\n".join(
        f"{msg['role'].upper()}: {msg['content']}"
        for msg in messages
    )


def build_prompt(conversation: dict) -> str:
    topic = conversation.get("topic", "Unknown Topic")
    transcript = format_transcript(conversation["messages"])

    return f"""Convert this conversation transcript into a reusable Obsidian knowledge note.

Topic: {topic}

Rules:
- Start with a # Main Heading (the topic name)
- Write a short ## Overview as a knowledge statement (not "the user asked..." — write it as a fact)
- Choose the most appropriate subheadings (##, ###) for this specific topic and conversation
- Always end with a ## Quick Reference section — a table, bullet list, or code snippet for fast scanning
- Use [[wikilinks]] for any concept worth linking to another note
- Write as a reference note, not a conversation summary
- Do not mention the user, their level, or that this came from a chat

Transcript:
{transcript}
"""



def conversation_to_markdown(conversation: dict) -> str:
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(conversation)}
        ]
    )
    return response.choices[0].message.content or ""
