# MediKiosk - AI Module Setup

## 1. Project Overview

MediKiosk is an AI-assisted patient registration
and medical history management system.

The AI module supports:

- English, Kannada and Hindi OCR
- Multilingual speech recognition
- Automatic English translation
- Medical information extraction
- Medical summary generation
- Patient confirmation and correction
- Flask backend integration interface

## 2. Technologies Used

- Python 3.11
- EasyOCR
- Surya OCR
- SpeechRecognition
- PyAudio
- Hugging Face Transformers
- NLLB Translation Model
- Regular Expressions (NLP)
- Flask
- SQLite

## 3. Clone the Repository

```powershell
git clone https://github.com/siri-shankar/mini-project.git
cd mini-project
git checkout feature/ai-nlp-ocr
```

## 4. Setup NLP Environment

Create the virtual environment:

```powershell
py -3.11 -m venv .venv-nlp
```

Activate the environment:

```powershell
.\.venv-nlp\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements_nlp_final.txt
```

## 5. Setup Surya OCR Environment

Create a separate virtual environment:

```powershell
py -3.11 -m venv .venv-surya
```

Install Surya dependencies:

```powershell
.\.venv-surya\Scripts\python.exe -m pip install -r requirements_surya_final.txt
```

Surya uses a separate environment to avoid
dependency conflicts with the NLP environment.

## 6. Run Multilingual OCR

Activate the NLP environment:

```powershell
.\.venv-nlp\Scripts\Activate.ps1
```

Run:

```powershell
python -u ai_module/ocr_nlp_pipeline.py
```

Select language:

1. English
2. Hindi
3. Kannada

Enter an image path or press Enter to use
the default sample report.

The system extracts medical information,
translates it into English and allows
the patient to confirm or correct the details.

## 7. Run Multilingual Voice Recognition

```powershell
python -u ai_module/hybrid_voice_pipeline.py
```

Select language:

1. English
2. Kannada
3. Hindi

Speak the patient information.

The system performs speech recognition,
English translation, medical information
extraction, summary generation and
patient confirmation.

## 8. Run AI Processor

```powershell
python -u ai_module/ai_processor.py
```

Example input:

Patient has fever and headache.
Allergic to dust.
Taking paracetamol 500 mg.
History of asthma.

Expected output:

PATIENT CASE HISTORY
--------------------
Symptoms: fever, headache
Allergies: Allergic to dust
Medications: Taking paracetamol 500 mg
Previous Illnesses: History of asthma

## 9. Backend Integration

The Flask backend can import the AI processor:

```python
from ai_module.ai_processor import generate_summary

history_text = "Patient has fever and headache."

summary = generate_summary(history_text)

print(summary)
```

Function name:

generate_summary(history_text)

Input:
Medical history as a Python string.

Output:
Structured medical summary as a Python string.

The backend can store the generated summary
in the SQLite database.

Run the backend with the project root available
on the Python import path.
### Additional AI Integration Functions

```python
from ai_module.audio_processor import process_audio
from ai_module.ocr.multilingual_ocr import extract_text
from ai_module.voice_module.translator import translate_to_english
```

- process_audio(): Converts recorded audio into text.
- extract_text(): Extracts text from medical report images.
- translate_to_english(): Translates Kannada and Hindi text into English.
- generate_summary(): Generates a structured medical history summary.

All AI-generated summaries require doctor review.

English, Kannada and Hindi OCR and voice integration
have been sample tested in the local Flask application.

Final team integration and fresh installation
verification are pending.

## 10. Important Notes

- Internet access may be required for speech
  recognition and initial model downloads.
- Initial model downloads may take time.
- A working microphone is required for voice input.
- Do not upload virtual environments to GitHub.
- Do not upload downloaded model files.
- Do not upload confidential patient information.
- Use fictional patient data for demonstrations.
- Medical summaries must be manually verified.
- The AI module does not provide medical diagnoses.
- Translation and extraction may contain errors.

## 11. Development Status

- English OCR: Sample tested
- Kannada OCR: Sample tested
- Hindi OCR: Sample tested
- Multilingual voice recognition: Sample tested
- English translation: Sample tested
- Medical information extraction: Sample tested
- Medical summary generation: Sample tested
- Patient correction: Sample tested
- AI processor import: Tested
- Flask AI integration: Locally sample tested
- English, Kannada and Hindi OCR API: Tested
- Multilingual voice API: Tested
- Translation API: Tested
- Patient history and summary generation: Sample tested
- Final team integration: Pending
- Fresh installation verification: Pending

## 12. Setup Verification

The requirements files must be checked for
machine-specific paths and unnecessary packages.

Installation on a new computer has not yet
been verified.

Review model licenses and privacy requirements
before any real-world clinical deployment.
## 13. Final AI Testing and Verification

All planned AI sample tests were successfully completed
on Windows using Python 3.11.9.

- Fresh NLP environment installation: Passed
- Fresh Surya environment installation: Passed
- Dependency and import checks: Passed
- English OCR: Passed
- Kannada OCR: Passed
- Hindi OCR: Passed
- English voice recognition: Passed
- Kannada voice recognition: Passed
- Hindi voice recognition: Passed
- Multilingual translation: Passed
- Medical information extraction: Passed
- Medical summary generation: Passed

Fresh virtual environments were tested on the
development laptop.

Installation on another computer and final team
integration are pending.

AI-generated medical information requires human
verification and doctor review.