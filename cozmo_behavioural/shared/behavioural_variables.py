class emotive_class:

    def __init__(self):

        self.rage = 10
        self.imatient = 10
        self.joy = 30
        self.fear = 25
        self.curiosity = 30
        self.boredom = 60
        self.tiredness = 0
        self.agitation = 20
        self.need_a_rest = 1
        self.suspicious = 10

        # previous state
        self.was_poked = False
        self.was_falling = False
        self.was_on_a_cliff = False
        self.had_wake_word = False
        self.was_button_pressed = False
        self.was_up = False
        self.had_stop_request = False
        self.had_transcription = False
        

    def limit(self, value):
        return max(1, min(100, value))

    def __str__(self):

        names = [
            "rage", "imatient", "joy", "fear", "curiosity",
            "boredom", "tiredness", "agitation", "need_a_rest", "suspicious",
        ]

        text = "--- ROBOT EMOTIONS ---\n"

        for name in names:
            value = getattr(self, name)

            # 20 characters, one every 5 points
            filled = int(value / 5)
            bar = "#" * filled + "." * (20 - filled)

            text += f"{name:<12} [{bar}] {value:5.1f}\n"

        return text

emotions = emotive_class()