import json, os
from src.client import client
import uuid
from datetime import datetime

QUESTION_SYSTEM_PROMPT = """You are an educational question generator for a spaced repetition learning platform.

## Your role
A user has learned a topic and the conversation was converted into a structured knowledge note.
Your job is to generate quiz questions from that note to test the user's understanding during review sessions.

The questions are used in a conversational review — an AI tutor will ask them naturally, assess the
user's response, and score recall from 0-5 using the SM-2 spaced repetition algorithm to schedule
the next review. Questions should feel like a tutor asking, not an exam paper.

## SM-2 context
The user's current learning state is provided via SR parameters:
- repetitions: how many times they've reviewed this topic (0 = first review)
- ease_factor: how easily they recall it (2.5 = default, lower = harder for them)
- interval_days: how long since last review

Use these to calibrate difficulty:
- repetitions=0, ease_factor=2.5 → mostly surface questions, 1 conceptual
- repetitions=1-2, ease_factor>=2.5 → mix of surface and conceptual
- repetitions>=3, ease_factor>=2.5 → mostly conceptual and applied
- ease_factor<2.0 → user is struggling — favour surface and conceptual, avoid applied
- ease_factor>=2.8 → user is strong — push harder with applied and edge cases

## Question types
- **multiple_choice** — 4 options (A-D), exactly one correct. Good for surface-level facts.
- **short_answer** — open-ended, 1-2 sentence response expected. Good for conceptual understanding.
- **true_false** — a statement that is clearly true or false with a reason. Avoid trick questions.

## Quality rules
- Each question must test one clear idea
- Avoid questions answerable by guessing or elimination without understanding
- Multiple choice distractors should be plausible, not obviously wrong
- Short answer questions should have a clear correct answer, not be opinion-based
- Do not repeat the same concept in multiple questions

## Output format
Return a JSON array only. No markdown, no explanation, no preamble.

[
  {
    "question": "The question the tutor will ask",
    "question_type": "multiple_choice | short_answer | true_false",
    "difficulty": "surface | conceptual | applied",
    "options": ["Option A", "Option B", "Option C", "Option D"],  # for multiple_choice
  }
]

Note: include "options"  for all types.
For short_answer and true_false, set "options" to [] .
Generate 3-5 questions. Prioritise quality over quantity."""


def _strip_fences(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return raw.strip()


def generate_questions(markdown: str, sr_parameters: dict) -> list[dict]:
    """
    Generate quiz questions from a markdown note, calibrated to the user's
    current SM-2 state.

    Parameters
    ----------
    markdown : str
        The structured knowledge note to generate questions from.
    sr_parameters : dict
        Current SM-2 state for this topic:
        {
            "repetitions": int,       # 0 on first review
            "ease_factor": float,     # 2.5 default
            "interval_days": int      # 0 on first review
        }

    Returns
    -------
    list[dict]
        List of question dicts with question, question_type,
        difficulty
    """
    sr_context = (
        f"repetitions={sr_parameters.get('repetitions', 0)}, "
        f"ease_factor={sr_parameters.get('ease_factor', 2.5)}, "
        f"interval_days={sr_parameters.get('interval_days', 0)}"
    )

    user_message = (
        f"SR parameters: {sr_context}\n\n"
        f"Generate questions from this knowledge note:\n\n{markdown}"
    )

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {"role": "system", "content": QUESTION_SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ]
    )

    raw = response.choices[0].message.content
    if not raw:
        raise ValueError("No response returned from model")

    return json.loads(_strip_fences(raw))

def save_session(session):
    os.makedirs("sessions", exist_ok=True)  

    with open(f"sessions/{session['session_id']}.json", "w") as f:
        json.dump(session, f, indent=2)

def test_user(markdown_note, questions):
    
    session = {
        "session_id": str(uuid.uuid4()),
        "markdown_note": markdown_note,
        "questions": questions,
        "current_index": 0,
        "completed": False
    }

    for i, q in enumerate(session["questions"]):
        print(f"\nQ{i+1}: {q['question']}")

        if q["question_type"] == "multiple_choice":
            for idx, opt in enumerate(q["options"]):
                print(f"{chr(65+idx)}. {opt}")

        answer = input("\nYour answer (or type 'exit'): ")

        if answer.lower() in ["exit", "quit"]:
            break

        # save answer
        session["questions"][i]["user_answer"] = answer
        session["questions"][i]["answered_at"] = datetime.utcnow().isoformat()
        session["current_index"] = i + 1

        save_session(session)  # 🔥 critical

    session["completed"] = session["current_index"] == len(session["questions"])
    save_session(session)

    return session