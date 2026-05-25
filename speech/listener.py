import speech_recognition as sr


def listen():

    recognizer = sr.Recognizer()

    recognizer.pause_threshold = 1.2
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True

    try:

        with sr.Microphone() as source:

            print("\nListening...")

            recognizer.adjust_for_ambient_noise(
                source,
                duration=1
            )

            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=8
            )

        text = recognizer.recognize_google(
            audio
        )

        print(
            f"\nRecognized: {text}"
        )

        return text.lower()

    except sr.WaitTimeoutError:

        print(
            "\nNo speech detected."
        )

        return ""

    except sr.UnknownValueError:

        print(
            "\nCould not understand audio"
        )

        return ""

    except Exception as e:

        print(
            f"\nError: {e}"
        )

        return ""