# MediKiosk – Medical Management System

## 1. Project Overview

MediKiosk is a medical management system designed to manage patient information, medical history, medical documents, AI-generated medical summaries, consent records, triage alerts, and doctor reviews.

The backend is developed using Python and Flask. It also integrates AI-based NLP, OCR, document extraction, and multilingual voice processing.

## 2. Technologies Used

- Python 3.11
- Flask
- SQLite
- PyTorch (CPU)
- EasyOCR
- Surya OCR
- Transformers
- SpeechRecognition
- Python-docx
- pypdf

## 3. Main Features

- Patient registration and management
- Medical history management
- Medical document upload and text extraction
- English, Hindi, and Kannada OCR support
- AI-based medical information extraction
- AI-generated medical summaries
- Multilingual voice recognition and translation
- Patient consent management
- Triage alerts
- Doctor login and review management

**Note:** AI-generated information is for assistance only and requires doctor review.

## 4. Database Structure

The backend uses SQLite and expects these seven tables:

1. Patients
2. Medical_History
3. Medical_Documents
4. AI_Summaries
5. Consent_Records
6. Triage_Alerts
7. Doctor_Reviews

The database connection code checks whether the required tables exist. The database schema must be initialized separately.

## 5. Project Structure

```text
mini-project/
│
├── app.py
├── database.py
├── requirements.txt
├── requirements-ai.txt
├── README.md
│
├── ai_module/
│   ├── nlp/
│   ├── ocr/
│   ├── summarization/
│   └── voice_module/
│
├── database/
├── frontend/
├── uploads/
└── results/
```

## 6. Installation and Setup

### Step 1: Clone the repository

```bash
git clone -b backend https://github.com/siri-shankar/mini-project.git
cd mini-project
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv-ai
```

### Step 3: Activate the environment (Windows PowerShell)

```powershell
.\.venv-ai\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Install the AI dependencies using the project's AI dependency instructions and compatible CPU versions of PyTorch, EasyOCR, Transformers, SentencePiece, and Surya OCR.

### Step 5: Configure Surya OCR

After installing Surya OCR, configure its executable path:

```powershell
$env:SURYA_OCR_EXE = (Resolve-Path ".\.venv-ai\Scripts\surya_ocr.exe").Path
```

### Step 6: Configure the Flask secret key

Set a secure secret key before running the application:

```powershell
$env:FLASK_SECRET_KEY = "replace-with-a-long-random-secret"
```

## 7. Running the Application

Start the Flask backend:

```powershell
python app.py
```

Open the application:

```text
http://127.0.0.1:5000/
```

Check backend status:

```text
http://127.0.0.1:5000/api/status
```

## 8. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/status | Check backend status |
| POST | /api/patients | Register a patient |
| GET | /api/patients | Get patients |
| GET | /api/patients/{id} | Get patient details |
| POST | /api/patients/{id}/history | Add medical history |
| GET | /api/patients/{id}/history | Get medical history |
| POST | /api/patients/{id}/documents | Upload medical documents |
| GET | /api/patients/{id}/documents | Get patient documents |
| POST | /api/patients/{id}/generate-summary | Generate AI summary |
| GET | /api/patients/{id}/summaries | Get AI summaries |
| POST | /api/patients/{id}/review | Submit doctor review |
| GET | /api/patients/{id}/review | Get doctor reviews |
| POST | /api/patients/{id}/consent | Save consent |
| GET | /api/patients/{id}/consent | Get consent records |
| POST | /api/patients/{id}/alerts | Create triage alert |
| GET | /api/patients/{id}/alerts | Get triage alerts |
| POST | /api/patients/{id}/voice | Process voice input |
| POST | /api/doctor/login | Doctor login |
| POST | /api/doctor/logout | Doctor logout |

**Note:** Patient and medical-data endpoints are protected by doctor authentication where configured.

## 9. Medical Document Upload

Supported formats:

- PDF
- PNG
- JPG
- JPEG
- DOC
- DOCX

Maximum upload size: 10 MB.

## 10. Important Notes

- Python 3.11 is recommended for the AI environment.
- AI processing can take longer on CPU-only systems.
- A compatible, initialized SQLite database is required.
- Configure a secure Flask secret key before deployment.
- Doctor review is required for AI-generated medical information.
- Do not upload virtual environments, temporary files, or private database and patient data to GitHub.

## 11. Repository

GitHub repository:

https://github.com/siri-shankar/mini-project

Backend branch:

https://github.com/siri-shankar/mini-project/tree/backend