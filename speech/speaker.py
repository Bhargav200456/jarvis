import pyttsx3

from config.settings import (
    VOICE_RATE,
    VOICE_VOLUME
)


def speak(text):

    print(f"\nJARVIS: {text}\n")

    try:

        engine = pyttsx3.init()

        engine.setProperty(
            "rate",
            VOICE_RATE
        )

        engine.setProperty(
            "volume",
            VOICE_VOLUME
        )

        engine.say(text)

        engine.runAndWait()

        engine.stop()

    except Exception as e:

        print(
            f"Speaker Error: {e}"
        )