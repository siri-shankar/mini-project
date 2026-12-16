from datetime import date
import re
from functools import wraps
from flask import Flask, request, jsonify, send_from_directory, session
from werkzeug.security import generate_password_hash, check_password_hash
import os
import uuid
from werkzeug.utils import secure_filename
from flask_cors import CORS
import database
from ai_module import ai_processor
from ai_module.ocr.multilingual_ocr import extract_text
from ai_module.document_extraction import extract_document_text
from ai_module.voice_module.translator import translate_to_english
from ai_module.audio_processor import process_audio
from ai_module.nlp.medical_extraction import extract_medical_info
from ai_module.summarization.medical_summary import generate_medical_summary

app = Flask(__name__)
# Doctor demo login configuration
app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "medikiosk-development-secret-change-before-deployment"
)

DOCTOR_EMAIL = "doctor@medikiosk.com"

DOCTOR_PASSWORD_HASH = "pbkdf2:sha256:260000$AxS6MiaVWjZDQ6Ql$06eea1e4830a20f2786f48d0b6b8d8bd63ba262e04615e3732d5ab0c518b8b97"# DOCTOR SESSION AUTHENTICATION
# ======================================

def doctor_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):

        if not session.get("doctor_email"):
            return jsonify({
                "error": "Unauthorized. Please login as a doctor."
            }), 401

        return func(*args, **kwargs)

    return wrapper

# Medical document upload settings
UPLOAD_FOLDER = os.path.join("uploads", "medical_documents")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "doc", "docx"}
# ======================================
# FRONTEND PAGE ROUTES
# ======================================

@app.route("/")
def home():
    return send_from_directory("frontend", "dashboard.html")


@app.route("/<path:filename>")
def frontend_pages(filename):

    protected_pages = [
        "doctor-dashboard.html",
        "doctor-review.html"
    ]

    if filename in protected_pages:
        if not session.get("doctor_email"):
            return send_from_directory(
                "frontend",
                "doctor-login.html"
            )

    return send_from_directory("frontend", filename)

CORS(app)
# Create database table
database.create_table()


# Backend Status API
@app.route("/api/status", methods=["GET"])
def backend_status():
    return jsonify({
        "message": "Patient Management Backend Running"
    }), 200

# Register patient API
@app.route("/api/patients", methods=["POST"])
def register_patient():

    data = request.get_json(silent=True) or {}
    print("RECEIVED DATA:", data)
    print("RECEIVED DOB:", repr(data.get("dob")))
    name = data.get("name")
    dob = data.get("dob")
    gender = data.get("gender")
    phone = data.get("phone")
    email = data.get("email") or None
    language = data.get("language")
    address = data.get("address") or None
    consent = data.get("consent")

    # Validate name
    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Name is required"}), 400

    # Validate date of birth and calculate age
    try:
        birth_date = date.fromisoformat(dob)

        if birth_date >= date.today():
            raise ValueError()

        age = date.today().year - birth_date.year
        if (date.today().month, date.today().day) < (
            birth_date.month, birth_date.day
        ):
            age -= 1

        if age > 130:
            raise ValueError()

    except (ValueError, TypeError):
        return jsonify({"error": "Enter a valid date of birth"}), 400

    # Validate gender
    if gender not in ["Male", "Female", "Other", "Prefer not to say"]:
        return jsonify({"error": "Select a valid gender"}), 400

    # Validate phone
    if not isinstance(phone, str) or not re.fullmatch(r"[6-9]\d{9}", phone):
        return jsonify({"error": "Enter a valid 10-digit mobile number"}), 400

    # Validate email if provided
    if email is not None:
        if not isinstance(email, str) or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", email
        ):
            return jsonify({"error": "Enter a valid email address"}), 400

    # Validate preferred language
    if language not in ["English", "Kannada", "Hindi"]:
        return jsonify({"error": "Select a preferred language"}), 400

    # Validate consent
    if consent is not True:
        return jsonify({"error": "Patient consent is required"}), 400

    # Save patient
    patient_id = database.add_patient(
        name.strip(),
        dob,
        age,
        gender,
        phone,
        email,
        language,
        address,
        consent
    )

    return jsonify({
        "message": "Patient registered successfully",
        "patient_id": patient_id,
        "name": name.strip(),
        "age": age
    }), 201

# Get all patients API
@app.route("/api/patients", methods=["GET"])
@doctor_required
def get_all_patients():
    patients = database.get_patients()

    return jsonify(patients)

@app.route("/api/patients/<int:patient_id>", methods=["GET"])
@doctor_required
def get_single_patient(patient_id):

    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    return jsonify(patient), 200

# Submit patient medical history
@app.route("/api/patients/<int:patient_id>/history",
           methods=["POST"])
@doctor_required
def submit_history(patient_id):

    # Check whether patient exists
    patients = database.get_patients()

    patient_exists = any(
        patient["id"] == patient_id
        for patient in patients
    )

    if not patient_exists:
        return jsonify({
            "error": "Patient not found"
        }), 404

    data = request.get_json(silent=True) or {}

    history_text = data.get("history_text")

    if not isinstance(history_text, str) or not history_text.strip():
        return jsonify({
            "error": "Medical history is required"
        }), 400

    # Save medical history
    history_id = database.add_history(
        patient_id,
        history_text.strip()
    )

    return jsonify({
        "message": "Medical history saved successfully",
        "history_id": history_id,
        "patient_id": patient_id
    }), 201


# Retrieve patient medical history
@app.route("/api/patients/<int:patient_id>/history",
           methods=["GET"])
@doctor_required
def retrieve_history(patient_id):

    patients = database.get_patients()

    patient_exists = any(
        patient["id"] == patient_id
        for patient in patients
    )

    if not patient_exists:
        return jsonify({
            "error": "Patient not found"
        }), 404

    histories = database.get_history(patient_id)

    return jsonify(histories), 200

# ==========================================
# AI PATIENT CASE HISTORY SUMMARY API
# ==========================================
# Save Doctor Review API
@app.route("/api/patients/<int:patient_id>/review", methods=["POST"])
@doctor_required
def save_patient_review(patient_id):

    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    data = request.get_json(silent=True) or {}

    summary_id = data.get("summary_id")
    doctor_notes = data.get("doctor_notes", "")

    if not isinstance(doctor_notes, str) or not doctor_notes.strip():
        return jsonify({"error": "Doctor notes are required"}), 400

    if summary_id is None:
        return jsonify({"error": "Summary ID is required"}), 400

    try:
        summary_id = int(summary_id)
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid summary ID"}), 400

    doctor_notes = doctor_notes.strip()

    saved = database.save_doctor_review(
        patient_id,
        summary_id,
        doctor_notes
    )

    if not saved:
        return jsonify({
            "error": "AI summary not found for this patient"
        }), 404

    return jsonify({
        "message": "Doctor review saved successfully",
        "patient_id": patient_id,
        "summary_id": summary_id,
        "doctor_notes": doctor_notes,
        "review_status": "Reviewed"
    }), 200

# Retrieve Doctor Review API
@app.route("/api/patients/<int:patient_id>/review", methods=["GET"])
@doctor_required
def get_patient_review(patient_id):

    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    review = database.get_doctor_review(patient_id)

    if review is None:
        return jsonify({
            "patient_id": patient_id,
            "doctor_notes": "",
            "review_status": "Pending Review",
            "reviewed_at": None
        }), 200

    return jsonify(review), 200

@app.route(
    "/api/patients/<int:patient_id>/generate-summary",
    methods=["POST"]
)
@doctor_required
def generate_patient_summary(patient_id):

    # Check whether patient exists
    patients = database.get_patients()

    patient_exists = any(
        patient["id"] == patient_id
        for patient in patients
    )

    if not patient_exists:
        return jsonify({
            "error": "Patient not found"
        }), 404

    # Retrieve patient's medical histories
    histories = database.get_history(patient_id)

    if not histories:
        return jsonify({
            "error": "No medical history available for this patient"
        }), 400

    # Combine all medical history entries
    history_text = "\n".join(
        history["history_text"]
        for history in reversed(histories)
        if history.get("history_text")
    )

    if not history_text.strip():
        return jsonify({
            "error": "Medical history is empty"
        }), 400

    # Generate AI summary
    try:
        summary = ai_processor.generate_summary(history_text)

        # Get the latest medical history ID
        history_id = histories[0]["history_id"]

        # Save AI summary in database
        summary_id = database.save_ai_summary(
            patient_id,
            history_id,
            summary
        )

        return jsonify({
            "message": "AI summary generated and saved successfully",
            "patient_id": patient_id,
            "summary_id": summary_id,
            "summary": summary,
            "review_status": "Pending doctor review"
        }), 200

    except Exception:
        app.logger.exception("AI summary generation failed")

        return jsonify({
            "error": "Unable to generate AI summary"
        }), 500
    # Get AI summaries for a patient
@app.route(
    "/api/patients/<int:patient_id>/summaries",
    methods=["GET"]
)
@doctor_required
def get_patient_summaries(patient_id):

    patient = database.get_patient(patient_id)

    if not patient:
        return jsonify({
            "error": "Patient not found"
        }), 404

    summaries = database.get_ai_summaries(patient_id)

    return jsonify({
        "patient_id": patient_id,
        "summaries": summaries
    }), 200
# ======================================
# MEDICAL DOCUMENT UPLOAD API
# ======================================

@app.route(
    "/api/patients/<int:patient_id>/documents",
    methods=["POST"]
)
@doctor_required

def upload_medical_document(patient_id):

    # Check whether patient exists
    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    # Check uploaded file
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    if not file or not file.filename:
        return jsonify({"error": "Please select a file"}), 400

    # Validate file extension
    safe_name = secure_filename(file.filename)

    if "." not in safe_name:
        return jsonify({"error": "Invalid file type"}), 400

    extension = safe_name.rsplit(".", 1)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "File type not allowed"}), 400

    # Get selected language
    language = request.form.get("language", "english").strip().lower()

    if language not in {"english", "kannada", "hindi"}:
        return jsonify({"error": "Unsupported report language"}), 400

    # Create unique filename
    stored_name = f"{uuid.uuid4().hex}_{safe_name}"
    file_path = os.path.join(UPLOAD_FOLDER, stored_name)

    # Save uploaded file
    file.save(file_path)

    try:
        extracted_text = None
        english_text = None
        medical_info = None
        summary = None

        # Run OCR only for supported image files
        # Step 1: Extract text from uploaded document

        if extension in {"png", "jpg", "jpeg"}:
            app.logger.info(
                "Starting %s OCR for %s",
                language,
                safe_name
            )
            extracted_text = extract_text(file_path, language)

        elif extension in {"pdf", "docx"}:
            app.logger.info(
                "Extracting text from %s",
                safe_name
            )
            extracted_text = extract_document_text(file_path)

        elif extension == "doc":
            raise ValueError(
                "Old .doc files are not supported yet. "
                "Please upload a PDF or DOCX file."
            )

        if not extracted_text or not extracted_text.strip():
            raise ValueError("No text found in uploaded document")

        # Step 2: Translate report into English

        if language == "english":
            english_text = extracted_text

        elif language == "kannada":
            english_text = translate_to_english(
                extracted_text, "kn-IN"
            )

        elif language == "hindi":
            english_text = translate_to_english(
                extracted_text, "hi-IN"
            )

        if not english_text:
            raise ValueError("Medical report translation failed")

        # Step 3: Extract medical information

        medical_info = extract_medical_info(english_text)

        # Step 4: Generate medical summary draft

        summary = generate_medical_summary(medical_info)

        # Save document details and original OCR text
        document_type = request.form.get("document_type") or None
        document_date = request.form.get("document_date") or None

        document_id = database.add_medical_document(
            patient_id,
            safe_name,
            document_type,
            file_path,
            extracted_text,
            document_date
        )

        return jsonify({
    "message": "Medical document uploaded successfully",
    "document_id": document_id,
    "patient_id": patient_id,
    "file_name": safe_name,
    "language": language,
    "extracted_text": extracted_text,
    "english_text": english_text if extracted_text else None,
    "medical_info": medical_info if extracted_text else None,
    "summary": summary if extracted_text else None,
    "review_status": "Pending doctor review"
}), 201

    except ValueError as error:
        if os.path.exists(file_path):
            os.remove(file_path)

        return jsonify({
            "error": str(error)
        }), 400

    except Exception:
        if os.path.exists(file_path):
            os.remove(file_path)

        app.logger.exception("Medical document upload failed")

        return jsonify({
            "error": "Unable to process or save medical document"
        }), 500
# ======================================
# GET PATIENT MEDICAL DOCUMENTS API
# ======================================

@app.route(
    "/api/patients/<int:patient_id>/documents",
    methods=["GET"]
)
@doctor_required
def get_patient_documents(patient_id):

    # Check whether patient exists
    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    documents = database.get_medical_documents(patient_id)

    return jsonify({
        "patient_id": patient_id,
        "documents": documents
    }), 200

# ======================================
# VIEW / DOWNLOAD MEDICAL DOCUMENT
# ======================================

@app.route(
    "/api/documents/<int:document_id>/view",
    methods=["GET"]
)
@doctor_required
def view_medical_document(document_id):

    # Find document using its ID
    document = None

    patients = database.get_patients()

    for patient in patients:
        documents = database.get_medical_documents(
            patient["id"]
        )

        for item in documents:
            if item["document_id"] == document_id:
                document = item
                break

        if document:
            break

    if document is None:
        return jsonify({
            "error": "Document not found"
        }), 404

    file_path = document["file_path"]

    if not os.path.isfile(file_path):
        return jsonify({
            "error": "PDF file not found on server"
        }), 404

    return send_from_directory(
        os.path.dirname(file_path),
        os.path.basename(file_path),
        as_attachment=False
    )

# ======================================
# SAVE PATIENT CONSENT API
# ======================================

@app.route(
    "/api/patients/<int:patient_id>/consent",
    methods=["POST"]
)
@doctor_required
def save_patient_consent(patient_id):

    # Check whether patient exists
    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    data = request.get_json(silent=True) or {}

    consent_type = data.get("consent_type")
    consent_status = data.get("consent_status")

    # Validate consent type
    if not isinstance(consent_type, str) or not consent_type.strip():
        return jsonify({"error": "Consent type is required"}), 400

    # Validate consent status
    if consent_status not in ["Granted", "Denied", "Withdrawn"]:
        return jsonify({
            "error": "Consent status must be Granted, Denied, or Withdrawn"
        }), 400

    # Save consent record
    consent_id = database.add_consent_record(
        patient_id,
        consent_type.strip(),
        consent_status
    )

    return jsonify({
        "message": "Patient consent saved successfully",
        "consent_id": consent_id,
        "patient_id": patient_id,
        "consent_type": consent_type.strip(),
        "consent_status": consent_status
    }), 201


# ======================================
# GET PATIENT CONSENT RECORDS API
# ======================================

@app.route(
    "/api/patients/<int:patient_id>/consent",
    methods=["GET"]
)
@doctor_required
def get_patient_consent(patient_id):

    # Check whether patient exists
    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    records = database.get_consent_records(patient_id)

    return jsonify({
        "patient_id": patient_id,
        "consent_records": records
    }), 200
# ======================================
# SAVE PATIENT TRIAGE ALERT API
# ======================================

@app.route(
    "/api/patients/<int:patient_id>/alerts",
    methods=["POST"]
)
@doctor_required
def save_patient_alert(patient_id):

    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    data = request.get_json(silent=True) or {}

    history_id = data.get("history_id")
    alert_description = data.get("alert_description")
    priority = data.get("priority")

    if not isinstance(alert_description, str) or not alert_description.strip():
        return jsonify({"error": "Alert description is required"}), 400

    if priority not in ["Low", "Medium", "High", "Critical"]:
        return jsonify({"error": "Invalid alert priority"}), 400

    if history_id is not None:
        try:
            history_id = int(history_id)
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid history ID"}), 400

        histories = database.get_history(patient_id)

        if not any(h["history_id"] == history_id for h in histories):
            return jsonify({"error": "Medical history not found for this patient"}), 404

    alert_id = database.add_triage_alert(
        patient_id,
        history_id,
        alert_description.strip(),
        priority
    )

    return jsonify({
        "message": "Triage alert saved successfully",
        "alert_id": alert_id,
        "patient_id": patient_id,
        "history_id": history_id,
        "priority": priority
    }), 201


# ======================================
# GET PATIENT TRIAGE ALERTS API
# ======================================

@app.route(
    "/api/patients/<int:patient_id>/alerts",
    methods=["GET"]
)
@doctor_required
def get_patient_alerts(patient_id):

    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    alerts = database.get_triage_alerts(patient_id)

    return jsonify({
        "patient_id": patient_id,
        "alerts": alerts
    }), 200

# ======================================
# MULTILINGUAL VOICE RECOGNITION API
# ======================================

@app.route(
    "/api/patients/<int:patient_id>/voice",
    methods=["POST"]
)
@doctor_required
def process_patient_voice(patient_id):

    # Check whether patient exists
    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    # Check uploaded audio
    if "file" not in request.files:
        return jsonify({"error": "No audio file uploaded"}), 400

    file = request.files["file"]

    if not file or not file.filename:
        return jsonify({"error": "Please select an audio file"}), 400

    safe_name = secure_filename(file.filename)

    if "." not in safe_name:
        return jsonify({"error": "Invalid audio file type"}), 400

    extension = safe_name.rsplit(".", 1)[1].lower()

    allowed_audio = {"wav", "flac", "aiff", "aif"}

    if extension not in allowed_audio:
        return jsonify({
            "error": "Only WAV, FLAC and AIFF audio files are supported"
        }), 400

    # Validate language
    language = request.form.get(
        "language", "english"
    ).strip().lower()

    if language not in {"english", "kannada", "hindi"}:
        return jsonify({"error": "Unsupported audio language"}), 400

    # Save audio temporarily
    stored_name = f"{uuid.uuid4().hex}_{safe_name}"
    file_path = os.path.join(UPLOAD_FOLDER, stored_name)

    file.save(file_path)

    try:
        # Step 1: Convert speech into text
        voice_result = process_audio(file_path, language)

        extracted_text = voice_result["extracted_text"]

        if not extracted_text or not extracted_text.strip():
            raise ValueError("No speech could be recognized")

        # Step 2: Translate into English
        if language == "english":
            english_text = extracted_text
        elif language == "kannada":
            english_text = translate_to_english(
                extracted_text, "kn-IN"
            )
        else:
            english_text = translate_to_english(
                extracted_text, "hi-IN"
            )

        if not english_text:
            raise ValueError("Voice translation failed")

        # Step 3: Extract medical information
        medical_info = extract_medical_info(english_text)

        # Step 4: Generate summary draft
        summary = generate_medical_summary(medical_info)

        return jsonify({
            "message": "Voice processed successfully",
            "patient_id": patient_id,
            "language": language,
            "extracted_text": extracted_text,
            "english_text": english_text,
            "medical_info": medical_info,
            "summary": summary,
            "review_status": "Pending doctor review"
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except RuntimeError as error:
        app.logger.exception("Voice recognition service failed")
        return jsonify({"error": str(error)}), 503

    except Exception:
        app.logger.exception("Voice processing failed")
        return jsonify({
            "error": "Unable to process audio file"
        }), 500

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


# ======================================

# ======================================
# DOCTOR LOGIN API
# ======================================

@app.route("/api/doctor/login", methods=["POST"])
def doctor_login():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "error": "Email and password are required"
        }), 400

    if (
        email != DOCTOR_EMAIL
        or not check_password_hash(DOCTOR_PASSWORD_HASH, password)
    ):
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    session["doctor_email"] = email

    return jsonify({
        "message": "Doctor login successful",
        "doctor": {
            "name": "Demo Doctor",
            "email": email
        }
    }), 200
@app.route("/api/doctor/logout", methods=["POST"])
@doctor_required
def doctor_logout():
    session.pop("doctor_email", None)

    return jsonify({
        "message": "Doctor logged out successfully"
    }), 200
if __name__ == "__main__":
    app.run(debug=True)

