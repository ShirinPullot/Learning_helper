from datetime import datetime, timedelta

def sm2_update(card, quality):
    ef = card.get("ease_factor", 2.5)
    rep = card.get("repetitions", 0)
    interval = card.get("interval", 0)

    if quality < 3:
        rep = 0
        interval = 1
    else:
        if rep == 0:
            interval = 1
        elif rep == 1:
            interval = 6
        else:
            interval = round(interval * ef)

        rep += 1

    # update ease factor
    ef = ef + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    ef = max(1.3, ef)

    due_date = datetime.now() + timedelta(days=interval)

    return {
        "repetitions": rep,
        "interval": interval,
        "ease_factor": ef,
        "due_date": due_date.strftime("%Y-%m-%d")
    }

def update_sm2(sm2_state, topic_scores):
    for item in topic_scores:
        topic = item["topic"]
        quality = item["score"]

        current_card = sm2_state.get(topic, {})

        sm2_state[topic] = sm2_update(current_card, quality)

    return sm2_state