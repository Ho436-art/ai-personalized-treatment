import sqlite3
import random
import os
import json
from datetime import datetime, timedelta

def create_database(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Patients table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id TEXT PRIMARY KEY,
            name TEXT,
            age INTEGER,
            gender TEXT,
            ethnicity TEXT,
            admission_date TEXT,
            discharge_date TEXT,
            reason_for_admission TEXT,
            status TEXT
        )
    ''')

    # Lab Reports table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS lab_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT,
            test_name TEXT,
            value REAL,
            unit TEXT,
            reference_range TEXT,
            status TEXT,
            date TEXT,
            FOREIGN KEY(patient_id) REFERENCES patients(id)
        )
    ''')

    # Clinical Notes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clinical_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT,
            author TEXT,
            date TEXT,
            note_text TEXT,
            FOREIGN KEY(patient_id) REFERENCES patients(id)
        )
    ''')

    # Wearable Telemetry table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS wearable_telemetry (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT,
            timestamp TEXT,
            heart_rate INTEGER,
            spo2 INTEGER,
            systolic_bp INTEGER,
            diastolic_bp INTEGER,
            glucose_level INTEGER,
            FOREIGN KEY(patient_id) REFERENCES patients(id)
        )
    ''')

    # Imaging Meta table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS imaging_meta (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT,
            scan_type TEXT, -- MRI, CT, X-Ray
            scan_date TEXT,
            body_part TEXT,
            findings TEXT,
            severity_score INTEGER, -- 1-10
            image_path TEXT,
            FOREIGN KEY(patient_id) REFERENCES patients(id)
        )
    ''')

    conn.commit()
    conn.close()

def generate_mock_data(db_path):
    create_database(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Check if data already exists
    cursor.execute("SELECT COUNT(*) FROM patients")
    if cursor.fetchone()[0] > 0:
        print("Mock data already exists.")
        conn.close()
        return

    # Mock vocabulary
    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Elizabeth", "William", "Linda", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]
    ethnicities = ["Caucasian", "African American", "Hispanic", "Asian", "Native American", "Other"]
    genders = ["Male", "Female"]
    reasons = [
        "Cardiovascular failure assessment",
        "Respiratory distress and persistent cough",
        "Type 2 Diabetes Mellitus glycemic control",
        "Chronic kidney disease stage 3 follow-up",
        "Oncology staging and treatment pathway selection",
        "Acute appendicitis post-surgery recovery",
        "Severe hypertension and chest pain"
    ]

    # Generate 15 patients
    for i in range(1, 16):
        p_id = f"PAT-{1000 + i}"
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        age = random.randint(22, 85)
        gender = random.choice(genders)
        ethnicity = random.choice(ethnicities)
        status = "Admitted" if random.random() > 0.3 else "Discharged"
        
        adm_days_ago = random.randint(1, 15)
        adm_date = (datetime.now() - timedelta(days=adm_days_ago)).strftime("%Y-%m-%d %H:%M:%S")
        dis_date = "" if status == "Admitted" else (datetime.now() - timedelta(days=random.randint(0, adm_days_ago-1))).strftime("%Y-%m-%d %H:%M:%S")
        reason = random.choice(reasons)

        cursor.execute("INSERT INTO patients VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", 
                       (p_id, name, age, gender, ethnicity, adm_date, dis_date, reason, status))

        # Generate Lab Reports
        labs = [
            ("Hemoglobin", round(random.uniform(9.5, 16.5), 1), "g/dL", "12.0 - 16.0", "Normal"),
            ("White Blood Cells", round(random.uniform(3.5, 14.5), 1), "x10^3/uL", "4.5 - 11.0", "Normal"),
            ("Serum Creatinine", round(random.uniform(0.6, 2.8), 2), "mg/dL", "0.6 - 1.2", "Normal"),
            ("Blood Urea Nitrogen", random.randint(8, 45), "mg/dL", "7 - 20", "Normal"),
            ("HbA1c", round(random.uniform(5.0, 11.5), 1), "%", "4.0 - 5.6", "Normal"),
            ("Sodium", random.randint(130, 148), "mEq/L", "136 - 145", "Normal"),
            ("Potassium", round(random.uniform(3.2, 5.8), 1), "mEq/L", "3.5 - 5.1", "Normal")
        ]
        # Flag abnormal values
        for test, val, unit, ref, _ in labs:
            status_lab = "Normal"
            low_ref, high_ref = map(float, ref.split(" - "))
            if val < low_ref:
                status_lab = "Low"
            elif val > high_ref:
                status_lab = "High"
            
            cursor.execute("INSERT INTO lab_reports (patient_id, test_name, value, unit, reference_range, status, date) VALUES (?, ?, ?, ?, ?, ?, ?)",
                           (p_id, test, val, unit, ref, status_lab, (datetime.now() - timedelta(days=random.randint(1, adm_days_ago))).strftime("%Y-%m-%d")))

        # Generate Clinical Notes
        note_templates = [
            f"Patient is a {age}yo {gender} presenting with {reason.lower()}. Reports symptoms including short breath, fatigue, and chest discomfort. History of hypertension and type-2 diabetes. Current medications include Metformin 500mg BID and Lisinopril 10mg QD. Plan is to run CT scan, evaluate cardiac markers, and adjust blood pressure regimen.",
            f"Routine checkup for {name} ({p_id}). EHR files show elevated glucose levels and HbA1c at 9.2%. Patient reports mild neuropathy in bilateral lower extremities. Discussed treatment path with insulin glargine and dietary modifications. Advised active exercise regimen.",
            f"Post-admission assessment. Patient complains of moderate headache and blurred vision. Blood pressure readings are consistently high (160/95). Prescribed Amlodipine 5mg QD. Order an MRI of head to rule out micro-hemorrhages. Patient has had kidney function monitored due to elevated BUN."
        ]
        note_text = random.choice(note_templates)
        cursor.execute("INSERT INTO clinical_notes (patient_id, author, date, note_text) VALUES (?, ?, ?, ?)",
                       (p_id, "Dr. Sarah Jenkins", (datetime.now() - timedelta(hours=random.randint(4, 48))).strftime("%Y-%m-%d %H:%M:%S"), note_text))

        # Generate Imaging Meta
        scan_types = ["MRI", "CT", "X-Ray"]
        body_parts = ["Brain", "Chest", "Abdomen", "Spine"]
        scan_t = random.choice(scan_types)
        body_p = "Chest" if scan_t == "X-Ray" else random.choice(body_parts)
        findings = f"Scan shows moderate abnormalities in the {body_p.lower()} region, with signs of tissue thickening/inflammation. Clinical correlation is recommended."
        sev = random.randint(1, 9)
        cursor.execute("INSERT INTO imaging_meta (patient_id, scan_type, scan_date, body_part, findings, severity_score, image_path) VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (p_id, scan_t, (datetime.now() - timedelta(days=random.randint(1, 10))).strftime("%Y-%m-%d"), body_p, findings, sev, f"/mock_scans/{scan_t.lower()}_sample.png"))

        # Generate 20 records of Wearable Telemetry (simulating time-series data over past 20 hours)
        base_hr = random.randint(65, 85)
        base_spo2 = random.randint(94, 99)
        base_sbp = random.randint(115, 145)
        base_dbp = random.randint(75, 95)
        base_glu = random.randint(85, 180)
        
        for h in range(20):
            ts = (datetime.now() - timedelta(hours=20-h)).strftime("%Y-%m-%d %H:%M:%S")
            # Occasional anomaly spikes
            hr = base_hr + random.randint(-5, 5)
            spo2 = base_spo2 + random.randint(-2, 1)
            sbp = base_sbp + random.randint(-8, 8)
            dbp = base_dbp + random.randint(-5, 5)
            glu = base_glu + random.randint(-15, 15)
            
            # Induce a critical event for Patient PAT-1002 (e.g., severe hypoxemia and tachycardia)
            if p_id == "PAT-1002" and h >= 16:
                hr = 118 + random.randint(0, 8) # Tachycardia
                spo2 = 88 - random.randint(0, 3) # Hypoxemia
                sbp = 158 + random.randint(0, 10)
                
            cursor.execute("INSERT INTO wearable_telemetry (patient_id, timestamp, heart_rate, spo2, systolic_bp, diastolic_bp, glucose_level) VALUES (?, ?, ?, ?, ?, ?, ?)",
                           (p_id, ts, hr, min(spo2, 100), sbp, dbp, glu))

    conn.commit()
    conn.close()
    print("Mock data generated successfully.")

if __name__ == "__main__":
    db = os.path.join(os.path.dirname(__file__), "..", "data.db")
    generate_mock_data(db)
