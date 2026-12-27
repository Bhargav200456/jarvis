import speech_recognition as sr

from utils.logger import get_logger

log = get_logger("listener")

_recognizer = sr.Recognizer()
_recognizer.pause_threshold = 0.8
_recognizer.dynamic_energy_threshold = True
_calibrated = False


class MicrophoneError(RuntimeError):
    pass


def listen(timeout=5):
    """Return what was said in lower case, or '' if nothing was understood."""
    global _calibrated

    try:
        with sr.Microphone() as source:
            # Calibrating on every call adds delay and clips the first words.
            if not _calibrated:
                print("\nCalibrating microphone, stay quiet...")
                _recognizer.adjust_for_ambient_noise(source, duration=1)
                _calibrated = True

            print("\nListening...")
            audio = _recognizer.listen(
                source, timeout=timeout, phrase_time_limit=10
            )
    except sr.WaitTimeoutError:
        return ""
    except (OSError, AttributeError) as error:
        log.exception("Microphone unavailable")
        raise MicrophoneError(str(error)) from error

    try:
        text = _recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as error:
        log.error("Speech recognition failed: %s", error)
        print(f"\nSpeech service error: {error}")
        return ""

    print(f"\nRecognized: {text}")
    return text.lower()
