import os
from src.read_md import load_markdown
from src.evaluate_answer import evaluate_answer_by_llm
from data.test_conversation import conversations
from src.generate_note import conversation_to_markdown
from src.generate_questions import generate_questions, save_session, test_user
from src.learn import learn


def main():

    # 1. start learning
    messages = learn()
    print(messages)
    #Generate markdown note from conversation
    markdown = conversation_to_markdown(messages)



     # 🔹 Step 2: generate questions
    print("\n--- Generating Questions ---")
    sr_params = {
        "repetitions": 0,
        "ease_factor": 2.5,
        "interval_days": 0
    }
    questions = generate_questions(markdown, sr_params)

    # 3. Run quiz
    session = test_user(markdown, questions)

    # 4. Save session
    save_session(session)

    evaluated_score = evaluate_answer_by_llm(markdown,session)
    print(evaluated_score)



if __name__ == "__main__":
    main()