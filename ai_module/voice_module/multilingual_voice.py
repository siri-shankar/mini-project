import speech_recognition as sr


def recognize_multilingual_voice():

    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 2.5

    print("\nSelect Language")
    print("1. English")
    print("2. Kannada")
    print("3. Hindi")

    choice = input("Enter choice: ").strip()

    languages = {
        "1": "en-IN",
        "2": "kn-IN",
        "3": "hi-IN"
    }

    language = languages.get(choice)

    if language is None:
        print("Invalid choice")
        return None, None

    try:
        with sr.Microphone() as source:

            print("Adjusting microphone...")
            recognizer.adjust_for_ambient_noise(source)

            print("Speak now...")
            audio = recognizer.listen(source)

        print("Processing speech...")

        text = recognizer.recognize_google(
            audio, language=language
        )

        print("\nRecognized Text:")
        print(text)

        return text, language

    except sr.UnknownValueError:
        print("Could not understand speech.")
        return None, language

    except sr.RequestError as e:
        print("Recognition service error:", e)
        return None, language


if __name__ == "__main__":

    text, language = recognize_multilingual_voice()

    if text:
        with open(
            "voice_output.txt", "w", encoding="utf-8"
        ) as f:
            f.write(text)

        print("\nText saved successfully.")
        print("Selected language:", language)
