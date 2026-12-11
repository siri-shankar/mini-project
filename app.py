from datetime import date
import re
from flask import Flask, request, jsonify, send_from_directory, session
from werkzeug.security import generate_password_hash, check_password_hash
import os
import uuid
from werkzeug.utils import secure_filename
from flask_cors import CORS
import database
import ai_processor

app = Flask(__name__)
# Doctor demo login configuration
app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "medikiosk-development-secret-change-before-deployment"
)

DOCTOR_EMAIL = "doctor@medikiosk.com"

DOCTOR_PASSWORD_HASH = "pbkdf2:sha256:260000$HGbE543VHwnnrVIv$d40589cb5fc46105bde10e38bfb716310e4f91d452d8d753f1b76b51c7c3d3fb"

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
def get_all_patients():

    patients = database.get_patients()

    return jsonify(patients)

@app.route("/api/patients/<int:patient_id>", methods=["GET"])
def get_single_patient(patient_id):

    patient = database.get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    return jsonify(patient), 200

# Submit patient medical history
@app.route("/api/patients/<int:patient_id>/history",
           methods=["POST"])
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

    # Create unique filename
    stored_name = f"{uuid.uuid4().hex}_{safe_name}"

    file_path = os.path.join(UPLOAD_FOLDER, stored_name)

    # Save file
    file.save(file_path)

    try:
        # Save document details in database
        document_type = request.form.get("document_type") or None
        document_date = request.form.get("document_date") or None

        document_id = database.add_medical_document(
            patient_id,
            safe_name,
            document_type,
            file_path,
            None,
            document_date
        )

        return jsonify({
            "message": "Medical document uploaded successfully",
            "document_id": document_id,
            "patient_id": patient_id,
            "file_name": safe_name
        }), 201

    except Exception:
        # Remove uploaded file if database saving fails
        if os.path.exists(file_path):
            os.remove(file_path)

        app.logger.exception("Medical document upload failed")

        return jsonify({
            "error": "Unable to save medical document"
        }), 500


# ======================================
# GET PATIENT MEDICAL DOCUMENTS API
# ======================================

@app.route(
    "/api/patients/<int:patient_id>/documents",
    methods=["GET"]
)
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
# SAVE PATIENT CONSENT API
# ======================================

@app.route(
    "/api/patients/<int:patient_id>/consent",
    methods=["POST"]
)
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
if __name__ == "__main__":
    app.run(debug=True)

