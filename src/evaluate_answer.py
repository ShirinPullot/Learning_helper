
import json
from src.client import client


def cleaned_session(session)->list[dict]:
    return [{'question':q['question'], 'question_type':q['question_type'], 'difficulty':q['difficulty'], 'options':q['options'], 'user_answer':q['user_answer']} for q in session['questions']]


def evaluate_answer_by_llm(markdown_note,session):
    user_answers = cleaned_session(session)

    prompt = f"""
                You are an evaluator.

                Evaluate the user's answers based on the reference material.

                Return ONLY valid JSON. No extra text.

                JSON format:
                {{
                "topic_scores": [
                    {{
                    "topic": string,
                    "score": integer (0-5)
                    }}
                ],
                "question_details": [
                    {{
                    "question": string,
                    "user_answer": string,
                    "score": integer (0-5),
                    "topics": [string],
                    "explanation": string
                    }}
                ],
                "overall_score": integer (0-5)
                }}

                Rules:
                - Score each question from 0-5:
                5 = perfect
                4 = correct with hesitation
                3 = correct with difficulty
                2 = incorrect but familiar
                1 = incorrect but close
                0 = blackout

                - Each question can map to ONE OR MORE topics

                - Topics must be:
                - lowercase
                - 1-3 words
                - use underscores (e.g., "tuple_unpacking")

                - Build "topic_scores":
                - Aggregate performance per topic
                - If a topic appears multiple times, average its scores and round

                - "overall_score":
                - Average across all questions (rounded)

                User answers:
                {json.dumps(user_answers, indent=2)}

                Reference:
                {markdown_note}
                """
    response = client.chat.completions.create(
            
                
                model="openrouter/free",
                messages=[
                        {"role": "system", "content": "You are an evaluator."},
                        {"role": "user", "content": prompt},
                        ]
                                            )

    return response.choices[0].message.content


