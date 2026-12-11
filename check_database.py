import sqlite3

conn = sqlite3.connect("database/patients.db")

tables = ["patients", "histories", "doctor_reviews"]

for table in tables:
    print("\nTABLE:", table)

    columns = conn.execute(
        f"PRAGMA table_info({table})"
    ).fetchall()

    print("COLUMNS:", [column[1] for column in columns])

    count = conn.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print("RECORDS:", count)

conn.close()