class SM2Card:
    def __init__(self, topic, repetitions=0, interval=0, ease_factor=2.5, due_date=None):
        self.topic = topic
        self.repetitions = repetitions
        self.interval = interval
        self.ease_factor = ease_factor
        self.due_date = due_date

    def to_dict(self):
        return self.__dict__