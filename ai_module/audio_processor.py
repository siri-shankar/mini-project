import speech_recognition as sr

LANGUAGES = {
    "english": "en-IN",
    "kannada": "kn-IN",
    "hindi": "hi-IN"
}


def process_audio(audio_path, language="english"):

    language = language.lower()

    if language not in LANGUAGES:
        raise ValueError("Unsupported language")

    recognizer = sr.Recognizer()

    with sr.AudioFile(audio_path) as source:
        audio = recognizer.record(source)

    try:
        text = recognizer.recognize_google(
            audio,
            language=LANGUAGES[language]
        )

        return {
            "extracted_text": text,
            "language": language,
            "review_required": True
        }

    except sr.UnknownValueError:
        raise ValueError("Could not understand speech")

    except sr.RequestError:
        raise RuntimeError("Speech recognition service unavailable")