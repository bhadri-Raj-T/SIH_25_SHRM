import sqlite3
from datetime import datetime

conn = sqlite3.connect("DigitalHealthRecord.db")
cursor = conn.cursor()

# Insert Migrant Worker (simplified schema)
cursor.execute("""
INSERT INTO MigrantWorkers 
(aadhaarNumber, firstName, lastName, dateOfBirth, gender, phone, email, address, sector, workLocation, employerName, createdDate, lastUpdated)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    "123456789012", "Ravi", "Kumar", "1990-05-12", "Male", "9876543210", "ravi@example.com",
    "Room 12, Site Colony, Kochi", "Construction", "Kochi", "ABC Constructions",
    datetime.now().isoformat(), datetime.now().isoformat()
))
worker_id = cursor.lastrowid

# Insert Doctor (with password)
cursor.execute("""
INSERT INTO Doctors 
(firstName, lastName, email, password, licenseNumber, specialization, hospitalName, createdDate, lastUpdated)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    "Anjali", "Menon", "anjali.menon@hospital.com", "securepassword123",  # 🔑 password added
    "DOC12345", "General Medicine", "City Hospital",
    datetime.now().isoformat(), datetime.now().isoformat()
))
doctor_id = cursor.lastrowid

# Insert Medical Record
cursor.execute("""
INSERT INTO MedicalRecords 
(patientId, doctorId, visitDate, symptoms, diagnosis, prescriptions, followUpDate, createdDate)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", (
    worker_id, doctor_id, datetime.now().isoformat(),
    "Cough, Breathing Difficulty", "Asthma",
    "Inhaler - 200 mcg, 2 times/day, 30 days",
    "2025-10-10", datetime.now().isoformat()
))


# Insert Appointment
cursor.execute("""
INSERT INTO Appointments 
(patientId, doctorId, date, timeSlot, reason, status, createdDate)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", (
    worker_id, doctor_id, "2025-09-25", "10:00-10:30",
    "Follow-up for asthma", "Scheduled", datetime.now().isoformat()
))

conn.commit()
conn.close()
print("✅ Sample data inserted successfully into SQLite!")
