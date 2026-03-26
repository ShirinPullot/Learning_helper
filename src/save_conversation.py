import json
from datetime import datetime
from pathlib import Path

def save_transcript(messages, topic, path="data/learning_conversations"):
    folder = Path(path)
    folder.mkdir(parents=True, exist_ok=True)  # creates the folder if it doesn't exist

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = folder / f"{timestamp}_{topic.replace(' ', '_')}.json"
    conversation = {
        "topic": topic,
        "messages": [
            {"role": msg["role"], "content": msg["content"]}
            for msg in messages
            if msg["role"] != "system"
        ]
    }

    with open(filename, "w") as f:
        json.dump([conversation], f, indent=2)

    print(f"\nTranscript saved to {filename}")

    return filename