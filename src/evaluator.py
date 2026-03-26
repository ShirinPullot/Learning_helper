
from src.client import client



EVAL_PROMPT = """You are evaluating an Obsidian knowledge note generated from a conversation.

Original Topic: {topic}
User Level: {level}

Generated Note:
{note}

Rate the note on each criterion from 1-5:
1. Accuracy — does it correctly reflect the concepts discussed?
2. Completeness — are the key concepts covered?
3. Clarity — is it easy to understand?
4. Reusability — would this be useful as a future reference?
5. Obsidian fit — is it structured as a knowledge note, not a chat summary?

Respond ONLY in this JSON format:
{{
  "accuracy": <1-5>,
  "completeness": <1-5>,
  "clarity": <1-5>,
  "reusability": <1-5>,
  "obsidian_fit": <1-5>,
  "overall": <1-5>,
  "feedback": "<one sentence on the biggest weakness>"
}}"""


def evaluate_with_llm(note: str, conversation: dict) -> dict:
    import json

    prompt = EVAL_PROMPT.format(
        topic=conversation.get("topic"),
        level=conversation.get("user_level"),
        note=note
    )

    response = client.chat.completions.create(
        model="openrouter/free",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}]
    )

    content = response.choices[0].message.content
    if content is None:
        raise ValueError("No evaluation response returned")

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"error": "Could not parse evaluation", "raw": content}