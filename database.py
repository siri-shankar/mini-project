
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


#Main program
if __name__ == "__main__":
    create_tables()

    test_id = add_patient(
        "Test Patient", 30, "Female", "9000000000"
    )

    delete_patient(test_id)

    print("\nRemaining patients:")
    view_patients()