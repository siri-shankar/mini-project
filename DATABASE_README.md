# Database Module – Patient Case History Management System

## 1. Overview

The database module is developed using Python and SQLite3 to store and manage patient information, medical history, uploaded medical documents, AI-generated summaries, consent records, triage alerts and doctor reviews.

## 2. Technology Stack

- Programming Language: Python
- Database: SQLite3
- Database File: `database/patients.db`
- Database Implementation: `database.py`

## 3. Database Tables

The database consists of seven tables.

| Table | Purpose |
|---|---|
| Patients | Stores basic patient information. |
| Medical_History | Stores complaints, symptoms, previous illnesses, medications, allergies and personal history. |
| Medical_Documents | Stores document names, types, paths and extracted text. |
| AI_Summaries | Stores AI-generated summaries linked to patient history. |
| Consent_Records | Stores patient consent information. |
| Triage_Alerts | Stores medical alerts and their priority. |
| Doctor_Reviews | Stores doctor reviews of AI-generated summaries. |

## 4. Table Relationships

- One patient can have multiple medical history records.
- One patient can have multiple medical documents.
- One patient can have multiple AI summaries.
- One patient can have multiple consent records.
- One patient can have multiple triage alerts.
- AI summaries are linked to their corresponding medical history records.
- Doctor reviews are linked to AI summaries.

Primary keys and foreign keys maintain these relationships.

## 5. Database Functions

All database operations are implemented in `database.py`.

### A. Database initialization

- `connect_db()` – Establishes a database connection and enables foreign key constraints.
- `create_tables()` – Creates all seven database tables.

### B. Patient operations

- `add_patient(name, age, gender, contact)` – Adds a new patient.
- `view_patients()` – Displays all patient records.
- `update_patient(patient_id, name, age, gender, contact)` – Updates patient information.
- `delete_patient(patient_id)` – Deletes a patient and their medical history records.

### C. Medical history operations

- `add_medical_history(patient_id, complaint, symptoms, illnesses, medications, allergies, family_history, personal_history)` – Adds structured medical history.
- `view_medical_history(patient_id)` – Displays a patient's medical history.

### D. Medical document operations

- `add_medical_document(patient_id, file_name, document_type=None, file_path=None, extracted_text=None, document_date=None)` – Stores uploaded document information.
- `view_medical_documents(patient_id)` – Displays a patient's medical documents.

### E. AI summary operations

- `add_ai_summary(patient_id, history_id, summary_text)` – Stores an AI-generated summary.
- `view_ai_summaries(patient_id)` – Displays a patient's AI summaries.

### F. Consent operations

- `add_consent(patient_id, consent_type, consent_status)` – Adds a consent record.
- `view_consent_records(patient_id)` – Displays patient consent records.

### G. Triage operations

- `add_triage_alert(patient_id, history_id, alert_description, priority)` – Adds a triage alert.
- `view_triage_alerts(patient_id)` – Displays patient triage alerts.

### H. Doctor review operations

- `add_doctor_review(summary_id, review_status, doctor_comments)` – Stores a doctor's review of an AI summary.
- `view_doctor_reviews(summary_id)` – Displays reviews associated with a summary.
### I. Doctor login operations

- The `Doctors` table stores doctor IDs, names, unique email addresses, password hashes and account creation timestamps.
- Passwords must be securely hashed before storage. Plain-text passwords must never be stored.

## 6. Setup Instructions

### Requirements

- Python 3
- SQLite3 (included with Python)

### Initialization

1. Clone the repository.
2. Navigate to the project directory.
3. Ensure `database.py` is available.
4. Run:

```python
import database

database.create_tables()
```

This creates the database folder and initializes the seven tables.

## 7. Usage Example

```python
import database

# Initialize database
database.create_tables()

# Add a patient
database.add_patient(
    "Rahul Sharma",
    26,
    "Male",
    "9999999999"
)

# Display patient records
database.view_patients()
```

## 8. Backend Integration Notes

- Import the shared `database.py` module into the backend.
- Use the existing seven-table database structure.
- Adapt backend functions to match the database function names, parameters and schema.
- Most view functions currently print records instead of returning them. They may need to be adapted to return structured data for Flask API responses.
- The patient registration function currently accepts name, age, gender and contact. Additional fields such as DOB, email, language and address require an agreed schema update.
- Coordinate database schema changes with the database developer before modifying table structures.

## 9. Git and Database Storage

- `database/patients.db` is excluded from Git using `.gitignore`.
- Each team member generates their own local database by running `create_tables()`.
- The database schema and Python implementation are maintained in the repository.

**Development note:** Use fictional patient information for testing.