from src.client import client
from src.save_conversation import save_transcript
import json

def llm_reply(model, messages, client=client):
    """Send messages to OpenRouter and stream the response back."""
    full = ""

    stream = client.chat.completions.create(
        model=model,
        messages=messages,
        stream=True,
    )

    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            print(delta, end="", flush=True)
            full += delta

    print()  # newline after each response
    return full


def learn():
    messages = [
        {
            "role": "system",
            "content": (
                "You are a clear, enthusiastic tutor. Answer the user's questions "
                "concisely and accurately. "
                "Build on previous answers in the conversation."
            ),
        }
    ]

    topic = input("What do you want to learn about?  ").strip()
    messages.append({"role": "user", "content": f"I want to learn about {topic}"})
    print("\nAssistant: ", end="", flush=True)  #



    response = llm_reply("openrouter/free", messages)
    messages.append({"role": "assistant", "content": response})

    try:
        while True:
            user_input = input("\nYou: ").strip()

            if user_input.lower() in ("quit", "exit"):
                break

            messages.append({"role": "user", "content": user_input})
            print("\nAssistant: ", end="", flush=True)
            response = llm_reply("openrouter/free", messages)
            messages.append({"role": "assistant", "content": response})

    except KeyboardInterrupt:
        print("\n\nSession interrupted.")

    notes_file = save_transcript(messages, topic)
    with open(notes_file, "r") as f:
        conversations = json.load(f)[0]
    return conversations

   