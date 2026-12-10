
import sqlite3

# Connect to the database
def connect_db():
    connection = sqlite3.connect("database/patients.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# Create database tables
def create_tables():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            contact TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Medical_History (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            chief_complaint TEXT,
            symptoms TEXT,
            previous_illnesses TEXT,
            medications TEXT,
            allergies TEXT,
            family_history TEXT,
            personal_history TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES Patients(patient_id)
        )
    """)

    # Medical Documents table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Medical_Documents (
            document_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            file_name TEXT NOT NULL,
            document_type TEXT,
            file_path TEXT,
            extracted_text TEXT,
            document_date DATE,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES Patients(patient_id)
        )
    """)
    # AI Summaries table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS AI_Summaries (
            summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            history_id INTEGER,
            summary_text TEXT NOT NULL,
            generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            review_status TEXT DEFAULT 'Pending',
            FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
            FOREIGN KEY (history_id) REFERENCES Medical_History(history_id)
        )
    """)
        # Consent Records table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Consent_Records (
            consent_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            consent_type TEXT,
            consent_status TEXT NOT NULL,
            consent_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES Patients(patient_id)
        )
    """)

    # Triage Alerts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Triage_Alerts (
            alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            history_id INTEGER,
            alert_description TEXT,
            priority TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
            FOREIGN KEY (history_id) REFERENCES Medical_History(history_id)
        )
    """)

    # Doctor Reviews table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Doctor_Reviews (
            review_id INTEGER PRIMARY KEY AUTOINCREMENT,
            summary_id INTEGER NOT NULL,
            review_status TEXT DEFAULT 'Pending',
            doctor_comments TEXT,
            reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (summary_id) REFERENCES AI_Summaries(summary_id)
        )
    """)
        # Doctors table - for doctor login
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Doctors (
            doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    connection.commit()
    connection.close()
    print("Database tables created successfully!")


# Add a new patient
def add_patient(name, age, gender, contact):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO Patients (name, age, gender, contact)
        VALUES (?, ?, ?, ?)
    """, (name, age, gender, contact))

    connection.commit()
    patient_id = cursor.lastrowid
    connection.close()

    print("Patient added successfully! Patient ID:", patient_id)
    return patient_id


# Display all patients
def view_patients():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM Patients")
    patients = cursor.fetchall()

    for patient in patients:
        print(patient)

    connection.close()


# Add medical history
def add_medical_history(patient_id, complaint, symptoms,
                        illnesses, medications, allergies,
                        family_history, personal_history):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO Medical_History (
            patient_id, chief_complaint, symptoms,
            previous_illnesses, medications, allergies,
            family_history, personal_history
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (patient_id, complaint, symptoms, illnesses,
          medications, allergies, family_history, personal_history))

    connection.commit()
    connection.close()

    print("Medical history added successfully!")

# View medical history of a patient
def view_medical_history(patient_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM Medical_History
        WHERE patient_id = ?
    """, (patient_id,))

    histories = cursor.fetchall()

    for history in histories:
        print(history)

    connection.close()

# Update patient information
def update_patient(patient_id, name, age, gender, contact):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE Patients
        SET name = ?, age = ?, gender = ?, contact = ?
        WHERE patient_id = ?
    """, (name, age, gender, contact, patient_id))

    connection.commit()

    if cursor.rowcount > 0:
        print("Patient information updated successfully!")
    else:
        print("Patient not found!")

    connection.close()


# Delete a patient and their medical history
def delete_patient(patient_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM Medical_History WHERE patient_id = ?",
        (patient_id,)
    )

    cursor.execute(
        "DELETE FROM Patients WHERE patient_id = ?",
        (patient_id,)
    )

    connection.commit()
    connection.close()

    print("Patient record deleted successfully!")


# Add medical document
def add_medical_document(patient_id, file_name, document_type=None,
                         file_path=None, extracted_text=None,
                         document_date=None):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO Medical_Documents
        (patient_id, file_name, document_type, file_path,
         extracted_text, document_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (patient_id, file_name, document_type, file_path,
          extracted_text, document_date))

    document_id = cursor.lastrowid

    connection.commit()
    connection.close()

    print("Medical document added successfully! Document ID:", document_id)

    return document_id
# View medical documents of a patient
def view_medical_documents(patient_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM Medical_Documents
        WHERE patient_id = ?
    """, (patient_id,))

    documents = cursor.fetchall()

    for document in documents:
        print(document)

    connection.close()
# Add AI summary
def add_ai_summary(patient_id, history_id, summary_text):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO AI_Summaries
        (patient_id, history_id, summary_text)
        VALUES (?, ?, ?)
    """, (patient_id, history_id, summary_text))

    summary_id = cursor.lastrowid

    connection.commit()
    connection.close()

    print("AI summary added successfully! Summary ID:", summary_id)

    return summary_id
# View AI summaries of a patient
def view_ai_summaries(patient_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM AI_Summaries
        WHERE patient_id = ?
    """, (patient_id,))

    summaries = cursor.fetchall()

    for summary in summaries:
        print(summary)

    connection.close()
    # Add patient consent
def add_consent(patient_id, consent_type, consent_status):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO Consent_Records
        (patient_id, consent_type, consent_status)
        VALUES (?, ?, ?)
    """, (patient_id, consent_type, consent_status))

    connection.commit()
    print("Consent record added successfully!")

    connection.close()


# View patient consent records
def view_consent_records(patient_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM Consent_Records
        WHERE patient_id = ?
    """, (patient_id,))

    records = cursor.fetchall()

    for record in records:
        print(record)

    connection.close()
    # Add a triage alert
def add_triage_alert(patient_id, history_id, alert_description, priority):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO Triage_Alerts
        (patient_id, history_id, alert_description, priority)
        VALUES (?, ?, ?, ?)
    """, (patient_id, history_id, alert_description, priority))

    connection.commit()
    print("Triage alert added successfully!")

    connection.close()


# View patient triage alerts
def view_triage_alerts(patient_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM Triage_Alerts
        WHERE patient_id = ?
    """, (patient_id,))

    alerts = cursor.fetchall()

    for alert in alerts:
        print(alert)

    connection.close()
    # Add doctor review
def add_doctor_review(summary_id, review_status, doctor_comments):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO Doctor_Reviews
        (summary_id, review_status, doctor_comments)
        VALUES (?, ?, ?)
    """, (summary_id, review_status, doctor_comments))

    connection.commit()
    print("Doctor review added successfully!")

    connection.close()


# View doctor reviews
def view_doctor_reviews(summary_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM Doctor_Reviews
        WHERE summary_id = ?
    """, (summary_id,))

    reviews = cursor.fetchall()

    for review in reviews:
        print(review)

    connection.close()
    # Main program
if __name__ == "__main__":
    create_tables()
    view_patients()