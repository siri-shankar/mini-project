from pathlib import Path
import json
import subprocess
import tempfile
import os


# ---------- PATH CONFIGURATION ----------

OCR_FOLDER = Path(__file__).resolve().parent
PROJECT_ROOT = Path(__file__).resolve().parents[2]

SURYA_EXE = Path(os.environ.get(
    "SURYA_OCR_EXE",
    str(PROJECT_ROOT / ".venv-surya"
        / "Scripts" / "surya_ocr.exe")
))

readers = {}


# ---------- IMAGE PREPROCESSING ----------

def preprocess_image(image_path):
    import cv2

    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError("Unable to read image.")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    enlarged = cv2.resize(
        gray, None, fx=2, fy=2,
        interpolation=cv2.INTER_CUBIC
    )

    return cv2.threshold(
        enlarged, 0, 255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )[1]


# ---------- ENGLISH OCR ----------

def extract_english(image_path):
    import easyocr

    if "english" not in readers:
        readers["english"] = easyocr.Reader(
            ["en"], gpu=False
        )

    results = readers["english"].readtext(
        str(image_path),
        detail=1
    )

    lines = []

    for box, text, confidence in results:
        x = min(point[0] for point in box)
        y = sum(point[1] for point in box) / 4
        height = max(p[1] for p in box) - min(p[1] for p in box)

        lines.append((y, x, text, height))

    lines.sort(key=lambda item: item[0])

    grouped = []

    for y, x, text, height in lines:
        if grouped and abs(y - grouped[-1][0]) <= height * 0.5:
            grouped[-1][1].append((x, text))
        else:
            grouped.append((y, [(x, text)]))

    output = []

    for y, words in grouped:
        words.sort(key=lambda item: item[0])
        output.append(" ".join(word[1] for word in words))

    return "\n".join(output).strip()

# ---------- SURYA OCR ----------

def extract_surya(image_path):

    if not SURYA_EXE.is_file():
        raise FileNotFoundError(
            f"Surya OCR not found: {SURYA_EXE}"
        )

    image_path = Path(image_path).resolve()

    with tempfile.TemporaryDirectory() as output_dir:

        command = [
            str(SURYA_EXE),
            str(image_path),
            "--output_dir",
            output_dir
        ]

        result = subprocess.run(
            command,
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=600
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr or result.stdout
                or "Surya OCR failed."
            )

        json_files = list(
            Path(output_dir).rglob("results.json")
        )

        if not json_files:
            raise FileNotFoundError(
                "Surya OCR results not found."
            )

        with open(
            json_files[0], "r", encoding="utf-8"
        ) as file:
            data = json.load(file)

        lines = []

        for pages in data.values():
            for page in pages:
                for line in page.get("text_lines", []):
                    text = line.get("text", "").strip()

                    if text:
                        lines.append(text)

        return "\n".join(lines)


# ---------- KANNADA OCR ----------

def extract_kannada(image_path):
    return extract_surya(image_path)


# ---------- HINDI OCR ----------

def extract_hindi(image_path):
    return extract_surya(image_path)


# ---------- MULTILINGUAL OCR ----------

def extract_text(image_path, language="english"):

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    language = language.strip().lower()

    if language == "english":
        return extract_english(image_path)

    elif language == "kannada":
        return extract_kannada(image_path)

    elif language == "hindi":
        return extract_hindi(image_path)

    else:
        raise ValueError(
            "Choose English, Hindi or Kannada."
        )


# ---------- MAIN PROGRAM ----------

def main():

    print("\n===== MEDIKIOSK MULTILINGUAL OCR =====")

    print("\nSelect report language:")
    print("1. English")
    print("2. Hindi")
    print("3. Kannada")

    choice = input(
        "\nEnter choice (1/2/3): "
    ).strip()

    languages = {
        "1": "english",
        "2": "hindi",
        "3": "kannada"
    }

    language = languages.get(choice)

    if language is None:
        print("Invalid language choice.")
        return

    default_images = {
        "english": "sample_report.png",
        "hindi": "hindi_report.png",
        "kannada": "kannada_report.png"
    }

    default_name = default_images[language]

    print(f"\nDefault image: {default_name}")

    custom_path = input(
        "Enter image path "
        "(or press Enter for default): "
    ).strip().strip('"')

    if custom_path:
        image_path = Path(custom_path)

        if not image_path.is_absolute():
            image_path = PROJECT_ROOT / image_path
    else:
        image_path = OCR_FOLDER / default_name

    try:

        print("\nProcessing image...")
        print("Please wait...")

        text = extract_text(image_path, language)

        print("\n===== EXTRACTED MEDICAL REPORT =====")
        print(text or "No text detected.")

        print(
            "\nIMPORTANT: Verify extracted medical "
            "details against the original report."
        )

    except Exception as error:
        print(f"\nOCR failed: {error}")


if __name__ == "__main__":
    main()
