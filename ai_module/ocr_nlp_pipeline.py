
import sys
import re
import unicodedata
from pathlib import Path

BASE_FOLDER = Path(__file__).resolve().parent

sys.path.insert(0, str(BASE_FOLDER / "nlp"))
sys.path.insert(0, str(BASE_FOLDER / "voice_module"))

from medical_extraction import extract_medical_info
from ocr.multilingual_ocr import extract_text
from translator import translate_to_english


# ---------- MULTILINGUAL LABELS ----------

LABELS = {
    "kannada": {
        "patient_name": ["ರೋಗಿಯ ಹೆಸರು", "ಹೆಸರು"],
        "age": ["ವಯಸ್ಸು", "ವಯಸು"],
        "symptoms": ["ಲಕ್ಷಣಗಳು", "ಲಕ್ಷಣ"],
        "duration": ["ಅವಧಿ"],
        "medicine": ["ಔಷಧಿ", "ಔಷಧ"]
    },

    "hindi": {
        "patient_name": ["रोगी का नाम", "नाम"],
        "age": ["आयु", "उम्र", "अायु", "उमर"],
        "symptoms": ["लक्षण"],
        "duration": ["अवधि"],
        "medicine": ["दवा", "दवाई"]
    }
}


# ---------- NORMALIZE TEXT ----------

def normalize_text(text):

    text = unicodedata.normalize("NFKC", text)

    output = []

    for char in text:

        if char.isdecimal():
            output.append(
                str(unicodedata.decimal(char))
            )

        elif unicodedata.category(char) == "Cf":
            continue

        else:
            output.append(char)

    return "".join(output)


# ---------- MEDICAL EXTRACTION ----------

def extract_multilingual_info(text, language):

    text = normalize_text(text)

    if language == "english":

        text = re.sub(
            r"^Age\s*;",
            "Age:",
            text,
            flags=re.IGNORECASE | re.MULTILINE
        )

        return extract_medical_info(text)

    info = {
        "patient_name": None,
        "age": None,
        "symptoms": None,
        "duration": None,
        "medicine": None
    }

    lines = text.splitlines()

    for line in lines:

        line = line.strip()

        for key, labels in LABELS[language].items():

            for label in labels:

                label = normalize_text(label)

                pattern = (
                    r"^" + re.escape(label)
                    + r"(?=\s|[:：;]|$)"
                    + r"\s*[:：;]?\s*(.*)$"
                )

                match = re.match(pattern, line)

                if match:

                    value = match.group(1).strip()

                    if value:

                        if key == "age":

                            age = re.search(r"\d+", value)

                            if age:

                                number = int(age.group())

                                if 0 <= number <= 120:
                                    info[key] = str(number)

                        else:
                            info[key] = value

                    break

    # ---------- AGE FALLBACK ----------

    if info["age"] is None:

        if language == "hindi":

            age_pattern = (
                r"(?<!\d)(\d{1,3})"
                r"\s*(?:वर्ष|साल)"
            )

        else:

            age_pattern = (
                r"(?<!\d)(\d{1,3})"
                r"\s*(?:ವರ್ಷಗಳು|ವರ್ಷ|ವಯಸ್ಸು)"
            )

        candidates = []

        for line in lines:

            match = re.search(age_pattern, line)

            if match:

                age = int(match.group(1))

                if 0 <= age <= 120:
                    candidates.append(str(age))

        if len(candidates) == 1:
            info["age"] = candidates[0]

    return info


# ---------- TRANSLATE MEDICAL INFORMATION ----------

def translate_medical_info(info, language):

    if language == "english":
        return info.copy()

    language_codes = {
        "hindi": "hi-IN",
        "kannada": "kn-IN"
    }

    language_code = language_codes[language]

    translated_info = info.copy()

    fields = [
        "patient_name",
        "symptoms",
        "duration",
        "medicine"
    ]

    for field in fields:

        value = info.get(field)

        if value:

            print(f"Translating {field}...")

            translated = translate_to_english(
                str(value),
                language_code
            )

            if translated and translated.strip():

                translated_info[field] = translated.strip()

            else:

                translated_info[field] = (
                    f"[Translation failed] {value}"
                )

    return translated_info


# ---------- FORMAT MEDICAL REPORT ----------

def format_medical_report(info):

    labels = {
        "patient_name": "Patient Name",
        "age": "Age",
        "symptoms": "Symptoms",
        "duration": "Duration",
        "medicine": "Medicine"
    }

    report = []

    for key, label in labels.items():

        value = info.get(key)

        if value is None or value == "":
            value = "Not detected"

        report.append(f"{label}: {value}")

    return "\n".join(report)


# ---------- GENERATE MEDICAL SUMMARY ----------

def create_summary(info):

    name = info.get("patient_name") or "The patient"
    age = info.get("age")
    symptoms = info.get("symptoms")
    duration = info.get("duration")
    medicine = info.get("medicine")

    summary = name

    if age is not None and age != "":
        summary += f", aged {age}"

    if symptoms:

        summary += f", reports {symptoms}"

        if duration:
            summary += f" for {duration}"

    else:

        summary += ", symptoms not detected"

    summary += "."

    if medicine:
        summary += f" Reported medicine: {medicine}."

    return summary


# ---------- CORRECT PATIENT INFORMATION ----------

def correct_information(info):

    fields = {
        "1": ("patient_name", "Patient Name"),
        "2": ("age", "Age"),
        "3": ("symptoms", "Symptoms"),
        "4": ("duration", "Duration"),
        "5": ("medicine", "Medicine")
    }

    while True:

        print("\n--- Correct Patient Information ---")

        print("1. Patient Name")
        print("2. Age")
        print("3. Symptoms")
        print("4. Duration")
        print("5. Medicine")
        print("6. Finish correction")

        choice = input(
            "\nEnter your choice (1-6): "
        ).strip()

        if choice == "6":
            return info

        if choice not in fields:
            print("Invalid choice. Select 1-6.")
            continue

        key, label = fields[choice]

        value = input(
            f"Enter correct {label} in English: "
        ).strip()

        if not value:
            print("Value cannot be empty.")
            continue

        if key == "age":

            if not value.isdecimal():
                print("Enter a valid numeric age.")
                continue

            age = int(value)

            if not 0 <= age <= 120:
                print("Age must be between 0 and 120.")
                continue

            value = str(age)

        info[key] = value

        print(f"{label} updated successfully!")


# ---------- MAIN PROGRAM ----------

def main():

    print("\n================================")
    print("   MEDIKIOSK OCR + NLP + AI")
    print("================================")

    print("1. English")
    print("2. Hindi")
    print("3. Kannada")

    choice = input(
        "\nSelect language: "
    ).strip()

    languages = {
        "1": "english",
        "2": "hindi",
        "3": "kannada"
    }

    language = languages.get(choice)

    if language is None:
        print("Invalid choice.")
        return

    images = {
        "english": "new_report.png",
        "hindi": "hindi_report.png",
        "kannada": "kannada_report.png"
    }

    default_name = images[language]

    print(f"\nDefault image: {default_name}")

    custom_path = input(
        "Enter image path or press Enter: "
    ).strip().strip('"')

    if custom_path:

        image_path = Path(custom_path)

        if not image_path.is_absolute():
            image_path = BASE_FOLDER.parent / image_path

    else:

        image_path = BASE_FOLDER / "ocr" / default_name

    if not image_path.is_file():
        print("Image not found:", image_path)
        return

    try:

        print("\nProcessing report...")
        print("Please wait...")

        # Step 1: OCR extraction

        text = extract_text(
            image_path,
            language
        )

        if not text or not text.strip():
            print("No text detected.")
            return

        print("\n--- OCR EXTRACTED TEXT ---\n")
        print(text)

        # Step 2: Medical information extraction

        medical_info = extract_multilingual_info(
            text,
            language
        )

        if not isinstance(medical_info, dict):
            print("Medical extraction failed.")
            return

        print("\n--- ORIGINAL MEDICAL INFORMATION ---\n")
        print(format_medical_report(medical_info))

        # Step 3: English translation

        print("\nProcessing English translation...")

        english_info = translate_medical_info(
            medical_info,
            language
        )

        # Stop if translation failed

        if any(
            str(value).startswith("[Translation failed]")
            for value in english_info.values()
        ):

            print("\n--- INCOMPLETE TRANSLATION ---")
            print(format_medical_report(english_info))

            print("\nTranslation incomplete.")
            print("Manual review required.")
            return

        # Step 4: Patient review and correction

        while True:

            print("\n--- ENGLISH MEDICAL REPORT ---\n")
            print(format_medical_report(english_info))

            summary = create_summary(english_info)

            print("\n--- MEDICAL SUMMARY ---\n")
            print(summary)

            print(
                "\nIMPORTANT: Verify medical details "
                "against the original report."
            )

            confirmation = input(
                "\nIs the information correct? (yes/no): "
            ).strip().lower()

            if confirmation in ["yes", "y"]:

                print("\nPatient information confirmed!")

                print("\n--- FINAL MEDICAL REPORT ---\n")
                print(format_medical_report(english_info))

                print("\n--- FINAL MEDICAL SUMMARY ---\n")
                print(summary)

                print("\nReady for backend integration.")

                break

            elif confirmation in ["no", "n"]:

                english_info = correct_information(
                    english_info
                )

            else:

                print("Please enter yes or no.")

    except Exception as error:

        print("\nError:", error)


if __name__ == "__main__":
    main()
