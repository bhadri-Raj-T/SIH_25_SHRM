import sqlite3

# Connect to SQLite database
conn = sqlite3.connect("DigitalHealthRecord.db")
cursor = conn.cursor()

# Create Migrant Workers Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS MigrantWorkers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    aadhaarNumber TEXT UNIQUE,
    firstName TEXT,
    lastName TEXT,
    dateOfBirth TEXT,
    gender TEXT,
    phone TEXT,
    email TEXT,
    address TEXT,
    sector TEXT,
    workLocation TEXT,
    employerName TEXT,
    createdDate TEXT,
    lastUpdated TEXT
);
""")

# Create Doctors Table (with login)
cursor.execute("""
CREATE TABLE IF NOT EXISTS Doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    firstName TEXT,
    lastName TEXT,
    email TEXT UNIQUE,
    password TEXT,            -- added for login
    licenseNumber TEXT UNIQUE,
    specialization TEXT,
    hospitalName TEXT,
    createdDate TEXT,
    lastUpdated TEXT
);
""")

# Create Medical Records Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS MedicalRecords (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patientId INTEGER,
    doctorId INTEGER,
    visitDate TEXT,
    symptoms TEXT,
    diagnosis TEXT,
    prescriptions TEXT,
    followUpDate TEXT,
    createdDate TEXT,
    FOREIGN KEY (patientId) REFERENCES MigrantWorkers(id),
    FOREIGN KEY (doctorId) REFERENCES Doctors(id)
);
""")

# Create Appointments Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patientId INTEGER,
    doctorId INTEGER,
    date TEXT,
    timeSlot TEXT,
    reason TEXT,
    status TEXT,
    createdDate TEXT,
    FOREIGN KEY (patientId) REFERENCES MigrantWorkers(id),
    FOREIGN KEY (doctorId) REFERENCES Doctors(id)
);
""")

conn.commit()
conn.close()
print("Simplified SQLite database schema created successfully!")
