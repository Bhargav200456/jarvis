import speech_recognition as sr


def listen():

    recognizer = sr.Recognizer()

    with sr.Microphone() as source:

        print("\nListening...")

        recognizer.adjust_for_ambient_noise(
            source,
            duration=1
        )

        audio = recognizer.listen(source)

    try:

        text = recognizer.recognize_google(audio)

        print(f"\nRecognized: {text}")

        return text.lower()

    except sr.UnknownValueError:

        print("\nCould not understand audio")

        return ""

    except Exception as e:

        print(f"\nError: {e}")

        return ""