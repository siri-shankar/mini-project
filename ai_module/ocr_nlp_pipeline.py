import sys
import re
import unicodedata
from pathlib import Path

BASE_FOLDER = Path(__file__).resolve().parent

sys.path.insert(0, str(BASE_FOLDER / "nlp"))

from medical_extraction import extract_medical_info
from ocr.multilingual_ocr import extract_text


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

                            age = re.search(
                                r"\d+", value
                            )

                            if age:
                                info[key] = age.group()

                        else:
                            info[key] = value

                    break

    # ---------- AGE FALLBACK ----------

    # Detect age using number and age unit
    # if the OCR label contains spelling errors.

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

        # Avoid guessing when multiple ages exist
        if len(candidates) == 1:
            info["age"] = candidates[0]

    return info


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


# ---------- MAIN PROGRAM ----------

def main():

    print("\n===== MEDIKIOSK OCR + NLP =====")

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
        "english": "sample_report.png",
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

        image_path = (
            BASE_FOLDER / "ocr" / default_name
        )

    if not image_path.is_file():
        print("Image not found:", image_path)
        return

    try:

        print("\nProcessing report...")
        print("Please wait...")

        text = extract_text(
            image_path,
            language
        )

        if not text.strip():
            print("No text detected.")
            return

        print("\n--- OCR EXTRACTED TEXT ---\n")
        print(text)

        medical_info = extract_multilingual_info(
            text,
            language
        )

        print("\n--- FINAL MEDICAL REPORT ---\n")

        print(
            format_medical_report(medical_info)
        )

        print(
            "\nIMPORTANT: Verify medical details "
            "against the original report."
        )

    except Exception as error:

        print("\nError:", error)


if __name__ == "__main__":
    main()
