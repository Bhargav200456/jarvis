import pyttsx3

from config.settings import VOICE_RATE, VOICE_VOLUME
from speech.voice_manager import select_voice
from utils.logger import get_logger

log = get_logger("speaker")


def speak(text, mode="jarvis"):
    print(f"\n{mode.upper()}: {text}\n")

    try:
        # A fresh engine each time avoids pyttsx3 going silent on Windows.
        engine = pyttsx3.init()
        engine.setProperty("rate", VOICE_RATE)
        engine.setProperty("volume", VOICE_VOLUME)
        select_voice(engine, mode)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as error:
        log.exception("Speech output failed")
        print(f"Speaker Error: {error}")
