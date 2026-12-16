
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(BASE_DIR / "nlp"))
sys.path.insert(0, str(BASE_DIR / "ocr"))
sys.path.insert(0, str(BASE_DIR / "summarization"))
sys.path.insert(0, str(BASE_DIR / "voice_module"))

from multilingual_ocr import extract_text
from translator import translate_to_english
from medical_extraction import extract_medical_info
from medical_summary import generate_medical_summary


def run_complete_pipeline(image_path, language):

    image_path = Path(image_path)

    if not image_path.exists():
        print("Image not found:", image_path)
        return

    # Step 1: Multilingual OCR
    print("\n--- Step 1: OCR ---")

    ocr_text = extract_text(str(image_path), language)

    if not ocr_text:
        print("No text extracted from image.")
        return

    print(ocr_text)

    # Step 2: Translation
    print("\n--- Step 2: Translation ---")

    if language == "english":
        english_text = ocr_text
    elif language == "kannada":
        english_text = translate_to_english(ocr_text, "kn-IN")
    elif language == "hindi":
        english_text = translate_to_english(ocr_text, "hi-IN")
    else:
        print("Unsupported language.")
        return

    if not english_text:
        print("Translation failed.")
        return

    print(english_text)

    # Step 3: NLP extraction
    print("\n--- Step 3: NLP Extraction ---")

    medical_info = extract_medical_info(english_text)

    for key, value in medical_info.items():
        print(f"{key}: {value}")

    # Step 4: Medical summary draft
    print("\n--- Step 4: Medical Summary Draft ---")

    summary = generate_medical_summary(medical_info)

    print(summary)

    return {
        "ocr_text": ocr_text,
        "english_text": english_text,
        "medical_info": medical_info,
        "summary": summary
    }


if __name__ == "__main__":

    image_path = BASE_DIR / "ocr" / "sample_report.png"

    run_complete_pipeline(image_path, "english")
