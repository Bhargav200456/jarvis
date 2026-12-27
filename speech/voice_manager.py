"""Picks a different installed voice for each persona."""


def select_voice(engine, mode="jarvis"):
    wanted = ("zira", "female") if mode == "friday" else ("david", "male")
    voices = engine.getProperty("voices")

    for name in wanted:
        for voice in voices:
            words = voice.name.lower().split()
            if name in words:
                engine.setProperty("voice", voice.id)
                return
