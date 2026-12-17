# Patient History Management System – Database

## Overview
This module manages patient records, medical history, uploaded documents, AI-generated summaries, consent records, triage alerts, and doctor reviews.

**Database:** SQLite
**Language:** Python
**Module:** `database.py`

## Database Tables

The database contains seven tables:

1. **Patients** – Stores patient details, including name, date of birth, age, gender, phone, email, language, address, and consent status.
2. **Medical_History** – Stores patient medical history, including structured information and history text.
3. **Medical_Documents** – Stores uploaded medical document details and extracted text.
4. **AI_Summaries** – Stores AI-generated summaries linked to patients and medical history.
5. **Consent_Records** – Stores patient consent records.
6. **Triage_Alerts** – Stores triage alerts and their priority levels.
7. **Doctor_Reviews** – Stores doctor notes linked to patients and AI summaries.

## Important Database Relationships

- Medical_History is linked to Patients.
- Medical_Documents is linked to Patients.
- AI_Summaries is linked to Patients and Medical_History.
- Consent_Records is linked to Patients.
- Triage_Alerts is linked to Patients and Medical_History.
- Doctor_Reviews is linked to Patients and AI_Summaries.

## Main Database Functions

### Connection and Setup
- `get_connection()` – Connects to the SQLite database.
- `create_table()` – Creates the required database tables.

### Patient Management
- `add_patient(name, dob, age, gender, phone, email, language, address, consent)`
- `get_patients()`
- `get_patient(patient_id)`

### Medical History
- `add_history(patient_id, history_text)`
- `get_history(patient_id)`

### AI Summaries
- `save_ai_summary(patient_id, history_id, summary_text)`
- `get_ai_summaries(patient_id)`

### Medical Documents
- `add_medical_document(patient_id, file_name, document_type, file_path, extracted_text=None, document_date=None)`
- `get_medical_documents(patient_id)`

### Consent Records
- `add_consent_record(patient_id, consent_type, consent_status)`
- `get_consent_records(patient_id)`

### Triage Alerts
- `add_triage_alert(patient_id, history_id, alert_description, priority)`
- `get_triage_alerts(patient_id)`

### Doctor Reviews
- `save_doctor_review(patient_id, summary_id, doctor_notes)`
- `get_doctor_review(patient_id)`

## Database Migration

To migrate an existing database to the updated schema, run:

```bash
python3 migrate_database.py database/patients.db
