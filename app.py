from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import sqlite3
from datetime import datetime, date
import os
import hashlib

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

def get_db_connection():
    conn = sqlite3.connect('DigitalHealthRecord.db')
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Home page - Role selection
@app.route('/')
def index():
    return render_template('index.html')

# Login route for all roles
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        
        hashed_password = hash_password(password)
        
        conn = get_db_connection()
        
        if role == 'admin':
            if username == 'admin' and password == 'admin123':  # Keep plain text for demo
                session['user_role'] = 'admin'
                session['admin_logged_in'] = True
                session['username'] = 'admin'
                conn.close()
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid admin credentials!', 'error')
        
        elif role == 'doctor':
            doctor = conn.execute('SELECT * FROM Doctors WHERE username = ? AND password = ?', 
                                (username, hashed_password)).fetchone()
            if doctor:
                session['user_role'] = 'doctor'
                session['doctor_logged_in'] = True
                session['doctor_id'] = doctor['id']
                session['username'] = doctor['username']
                session['doctor_name'] = f"{doctor['firstName']} {doctor['lastName']}"
                conn.close()
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid doctor username or password!', 'error')
        
        elif role == 'migrant':
            migrant = conn.execute('SELECT * FROM MigrantWorkers WHERE username = ? AND password = ?', 
                                 (username, hashed_password)).fetchone()
            if migrant:
                session['user_role'] = 'migrant'
                session['migrant_logged_in'] = True
                session['migrant_id'] = migrant['id']
                session['username'] = migrant['username']
                session['migrant_name'] = f"{migrant['firstName']} {migrant['lastName']}"
                conn.close()
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid migrant username or password!', 'error')
        
        conn.close()
    
    return render_template('login.html')

# Doctor Registration
@app.route('/register/doctor', methods=['GET', 'POST'])
def register_doctor():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirmPassword')
        first_name = request.form.get('firstName')
        last_name = request.form.get('lastName')
        email = request.form.get('email')
        license_num = request.form.get('licenseNumber')
        specialization = request.form.get('specialization')
        hospital = request.form.get('hospitalName')
        now = datetime.now().isoformat()
        
        # Validate passwords match
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return render_template('register_doctor.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long!', 'error')
            return render_template('register_doctor.html')
        
        hashed_password = hash_password(password)
        
        conn = get_db_connection()
        try:
            conn.execute('''
                INSERT INTO Doctors 
                (username, password, firstName, lastName, email, licenseNumber, specialization, hospitalName, createdDate, lastUpdated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (username, hashed_password, first_name, last_name, email, license_num, specialization, hospital, now, now))
            conn.commit()
            flash('Doctor registration successful! You can now login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists!', 'error')
        finally:
            conn.close()
    
    return render_template('register_doctor.html')

# Migrant Registration
@app.route('/register/migrant', methods=['GET', 'POST'])
def register_migrant():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirmPassword')
        aadhaar = request.form.get('aadhaarNumber')
        first_name = request.form.get('firstName')
        last_name = request.form.get('lastName')
        dob = request.form.get('dateOfBirth')
        gender = request.form.get('gender')
        phone = request.form.get('phone')
        email = request.form.get('email')
        address = request.form.get('address')
        sector = request.form.get('sector')
        work_location = request.form.get('workLocation')
        employer = request.form.get('employerName')
        now = datetime.now().isoformat()
        
        # Validate passwords match
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return render_template('register_migrant.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long!', 'error')
            return render_template('register_migrant.html')
        
        hashed_password = hash_password(password)
        
        conn = get_db_connection()
        try:
            conn.execute('''
                INSERT INTO MigrantWorkers 
                (username, password, aadhaarNumber, firstName, lastName, dateOfBirth, gender, phone, email, 
                 address, sector, workLocation, employerName, createdDate, lastUpdated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (username, hashed_password, aadhaar, first_name, last_name, dob, gender, phone, email, 
                  address, sector, work_location, employer, now, now))
            conn.commit()
            flash('Migrant worker registration successful! You can now login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or Aadhaar number already exists!', 'error')
        finally:
            conn.close()
    
    return render_template('register_migrant.html', today=date.today().isoformat())

# Dynamic Dashboard based on role
@app.route('/dashboard')
def dashboard():
    if not session.get('user_role'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    
    if session['user_role'] == 'admin':
        migrant_count = conn.execute('SELECT COUNT(*) FROM MigrantWorkers').fetchone()[0]
        doctor_count = conn.execute('SELECT COUNT(*) FROM Doctors').fetchone()[0]
        appointment_count = conn.execute('SELECT COUNT(*) FROM Appointments').fetchone()[0]
        record_count = conn.execute('SELECT COUNT(*) FROM MedicalRecords').fetchone()[0]
        
        recent_appointments = conn.execute('''
            SELECT a.*, m.firstName, m.lastName, d.firstName as docFirstName, d.lastName as docLastName
            FROM Appointments a
            JOIN MigrantWorkers m ON a.patientId = m.id
            JOIN Doctors d ON a.doctorId = d.id
            ORDER BY a.createdDate DESC LIMIT 5
        ''').fetchall()
        
        conn.close()
        return render_template('dashboard.html', 
                             migrant_count=migrant_count,
                             doctor_count=doctor_count,
                             appointment_count=appointment_count,
                             record_count=record_count,
                             appointments=recent_appointments)
    
    elif session['user_role'] == 'doctor':
        doctor_id = session.get('doctor_id')
        
        appointments = conn.execute('''
            SELECT a.*, m.firstName, m.lastName 
            FROM Appointments a
            JOIN MigrantWorkers m ON a.patientId = m.id
            WHERE a.doctorId = ? AND a.date >= date('now')
            ORDER BY a.date, a.timeSlot
        ''', (doctor_id,)).fetchall()
        
        today_count = conn.execute('''
            SELECT COUNT(*) FROM Appointments 
            WHERE doctorId = ? AND date = date('now')
        ''', (doctor_id,)).fetchone()[0]
        
        patients_count = conn.execute('''
            SELECT COUNT(DISTINCT patientId) FROM MedicalRecords 
            WHERE doctorId = ?
        ''', (doctor_id,)).fetchone()[0]
        
        conn.close()
        return render_template('dashboard.html', 
                             appointments=appointments,
                             today_count=today_count,
                             patients_count=patients_count)
    
    elif session['user_role'] == 'migrant':
        migrant_id = session.get('migrant_id')
        
        appointments = conn.execute('''
            SELECT a.*, d.firstName, d.lastName, d.specialization
            FROM Appointments a
            JOIN Doctors d ON a.doctorId = d.id
            WHERE a.patientId = ? AND a.date >= date('now')
            ORDER BY a.date, a.timeSlot
        ''', (migrant_id,)).fetchall()
        
        records = conn.execute('''
            SELECT m.*, d.firstName, d.lastName
            FROM MedicalRecords m
            JOIN Doctors d ON m.doctorId = d.id
            WHERE m.patientId = ?
            ORDER BY m.visitDate DESC LIMIT 3
        ''', (migrant_id,)).fetchall()
        
        conn.close()
        return render_template('dashboard.html', 
                             appointments=appointments,
                             records=records)

# Dynamic Appointments Page
@app.route('/appointments')
def appointments():
    if not session.get('user_role'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    
    if session['user_role'] == 'admin':
        appointments = conn.execute('''
            SELECT a.*, m.firstName, m.lastName, d.firstName as docFirstName, d.lastName as docLastName
            FROM Appointments a
            JOIN MigrantWorkers m ON a.patientId = m.id
            JOIN Doctors d ON a.doctorId = d.id
            ORDER BY a.date DESC, a.timeSlot DESC
        ''').fetchall()
        
    elif session['user_role'] == 'doctor':
        doctor_id = session.get('doctor_id')
        appointments = conn.execute('''
            SELECT a.*, m.firstName, m.lastName, m.phone
            FROM Appointments a
            JOIN MigrantWorkers m ON a.patientId = m.id
            WHERE a.doctorId = ?
            ORDER BY a.date DESC, a.timeSlot DESC
        ''', (doctor_id,)).fetchall()
        
    elif session['user_role'] == 'migrant':
        migrant_id = session.get('migrant_id')
        appointments = conn.execute('''
            SELECT a.*, d.firstName, d.lastName, d.specialization, d.hospitalName
            FROM Appointments a
            JOIN Doctors d ON a.doctorId = d.id
            WHERE a.patientId = ?
            ORDER BY a.date DESC, a.timeSlot DESC
        ''', (migrant_id,)).fetchall()
    
    conn.close()
    return render_template('appointments.html', appointments=appointments)

# Dynamic Medical Records Page
@app.route('/records')
def medical_records():
    if not session.get('user_role'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    
    if session['user_role'] == 'admin':
        records = conn.execute('''
            SELECT m.*, p.firstName, p.lastName as patientName, d.firstName as docFirstName, d.lastName as docLastName
            FROM MedicalRecords m
            JOIN MigrantWorkers p ON m.patientId = p.id
            JOIN Doctors d ON m.doctorId = d.id
            ORDER BY m.visitDate DESC
        ''').fetchall()
        
    elif session['user_role'] == 'doctor':
        doctor_id = session.get('doctor_id')
        records = conn.execute('''
            SELECT m.*, p.firstName, p.lastName
            FROM MedicalRecords m
            JOIN MigrantWorkers p ON m.patientId = p.id
            WHERE m.doctorId = ?
            ORDER BY m.visitDate DESC
        ''', (doctor_id,)).fetchall()
        
    elif session['user_role'] == 'migrant':
        migrant_id = session.get('migrant_id')
        records = conn.execute('''
            SELECT m.*, d.firstName, d.lastName, d.specialization
            FROM MedicalRecords m
            JOIN Doctors d ON m.doctorId = d.id
            WHERE m.patientId = ?
            ORDER BY m.visitDate DESC
        ''', (migrant_id,)).fetchall()
    
    conn.close()
    return render_template('records.html', records=records)

# Profile Page (Dynamic)
@app.route('/profile')
def profile():
    if not session.get('user_role'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    
    if session['user_role'] == 'doctor':
        doctor_id = session.get('doctor_id')
        user_data = conn.execute('SELECT * FROM Doctors WHERE id = ?', (doctor_id,)).fetchone()
    elif session['user_role'] == 'migrant':
        migrant_id = session.get('migrant_id')
        user_data = conn.execute('SELECT * FROM MigrantWorkers WHERE id = ?', (migrant_id,)).fetchone()
    else:
        user_data = None
    
    conn.close()
    return render_template('profile.html', user_data=user_data)

# Admin Routes
@app.route('/admin/migrants')
def admin_migrants():
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    migrants = conn.execute('SELECT * FROM MigrantWorkers ORDER BY createdDate DESC').fetchall()
    conn.close()
    return render_template('migrants.html', migrants=migrants)

@app.route('/admin/migrant/add', methods=['GET', 'POST'])
def add_migrant():
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        aadhaar = request.form.get('aadhaarNumber')
        first_name = request.form.get('firstName')
        last_name = request.form.get('lastName')
        dob = request.form.get('dateOfBirth')
        gender = request.form.get('gender')
        phone = request.form.get('phone')
        email = request.form.get('email')
        address = request.form.get('address')
        sector = request.form.get('sector')
        work_location = request.form.get('workLocation')
        employer = request.form.get('employerName')
        now = datetime.now().isoformat()
        
        hashed_password = hash_password(password)
        
        conn = get_db_connection()
        try:
            conn.execute('''
                INSERT INTO MigrantWorkers 
                (username, password, aadhaarNumber, firstName, lastName, dateOfBirth, gender, phone, email, 
                 address, sector, workLocation, employerName, createdDate, lastUpdated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (username, hashed_password, aadhaar, first_name, last_name, dob, gender, phone, email, 
                  address, sector, work_location, employer, now, now))
            conn.commit()
            flash('Migrant worker added successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Username or Aadhaar number already exists!', 'error')
        finally:
            conn.close()
        
        return redirect(url_for('admin_migrants'))
    
    return render_template('add_migrant.html')

@app.route('/admin/migrant/edit/<int:id>', methods=['GET', 'POST'])
def edit_migrant(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    migrant = conn.execute('SELECT * FROM MigrantWorkers WHERE id = ?', (id,)).fetchone()
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        aadhaar = request.form.get('aadhaarNumber')
        first_name = request.form.get('firstName')
        last_name = request.form.get('lastName')
        dob = request.form.get('dateOfBirth')
        gender = request.form.get('gender')
        phone = request.form.get('phone')
        email = request.form.get('email')
        address = request.form.get('address')
        sector = request.form.get('sector')
        work_location = request.form.get('workLocation')
        employer = request.form.get('employerName')
        now = datetime.now().isoformat()
        
        conn = get_db_connection()
        try:
            if password:
                hashed_password = hash_password(password)
                conn.execute('''
                    UPDATE MigrantWorkers 
                    SET username=?, password=?, aadhaarNumber=?, firstName=?, lastName=?, dateOfBirth=?, gender=?, 
                        phone=?, email=?, address=?, sector=?, workLocation=?, employerName=?, lastUpdated=?
                    WHERE id=?
                ''', (username, hashed_password, aadhaar, first_name, last_name, dob, gender, phone, email, 
                      address, sector, work_location, employer, now, id))
            else:
                conn.execute('''
                    UPDATE MigrantWorkers 
                    SET username=?, aadhaarNumber=?, firstName=?, lastName=?, dateOfBirth=?, gender=?, 
                        phone=?, email=?, address=?, sector=?, workLocation=?, employerName=?, lastUpdated=?
                    WHERE id=?
                ''', (username, aadhaar, first_name, last_name, dob, gender, phone, email, 
                      address, sector, work_location, employer, now, id))
            conn.commit()
            flash('Migrant worker updated successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Username or Aadhaar number already exists!', 'error')
        finally:
            conn.close()
        
        return redirect(url_for('admin_migrants'))
    
    conn.close()
    return render_template('edit_migrant.html', migrant=migrant)

@app.route('/admin/migrant/delete/<int:id>')
def delete_migrant(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    conn.execute('DELETE FROM MigrantWorkers WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Migrant worker deleted successfully!', 'success')
    return redirect(url_for('admin_migrants'))

@app.route('/admin/doctors')
def admin_doctors():
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    doctors = conn.execute('SELECT * FROM Doctors ORDER BY createdDate DESC').fetchall()
    conn.close()
    
    return render_template('doctors.html', doctors=doctors)

@app.route('/admin/doctor/add', methods=['GET', 'POST'])
def add_doctor():
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        first_name = request.form.get('firstName')
        last_name = request.form.get('lastName')
        email = request.form.get('email')
        license_num = request.form.get('licenseNumber')
        specialization = request.form.get('specialization')
        hospital = request.form.get('hospitalName')
        now = datetime.now().isoformat()
        
        hashed_password = hash_password(password)
        
        conn = get_db_connection()
        try:
            conn.execute('''
                INSERT INTO Doctors 
                (username, password, firstName, lastName, email, licenseNumber, specialization, hospitalName, createdDate, lastUpdated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (username, hashed_password, first_name, last_name, email, license_num, specialization, hospital, now, now))
            conn.commit()
            flash('Doctor added successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Username or email already exists!', 'error')
        finally:
            conn.close()
        
        return redirect(url_for('admin_doctors'))
    
    return render_template('add_doctor.html')

@app.route('/admin/doctor/edit/<int:id>', methods=['GET', 'POST'])
def edit_doctor(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    doctor = conn.execute('SELECT * FROM Doctors WHERE id = ?', (id,)).fetchone()
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        first_name = request.form.get('firstName')
        last_name = request.form.get('lastName')
        email = request.form.get('email')
        license_num = request.form.get('licenseNumber')
        specialization = request.form.get('specialization')
        hospital = request.form.get('hospitalName')
        now = datetime.now().isoformat()
        
        conn = get_db_connection()
        try:
            if password:
                hashed_password = hash_password(password)
                conn.execute('''
                    UPDATE Doctors 
                    SET username=?, password=?, firstName=?, lastName=?, email=?, licenseNumber=?, 
                        specialization=?, hospitalName=?, lastUpdated=?
                    WHERE id=?
                ''', (username, hashed_password, first_name, last_name, email, license_num, specialization, hospital, now, id))
            else:
                conn.execute('''
                    UPDATE Doctors 
                    SET username=?, firstName=?, lastName=?, email=?, licenseNumber=?, 
                        specialization=?, hospitalName=?, lastUpdated=?
                    WHERE id=?
                ''', (username, first_name, last_name, email, license_num, specialization, hospital, now, id))
            conn.commit()
            flash('Doctor updated successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Username or email already exists!', 'error')
        finally:
            conn.close()
        
        return redirect(url_for('admin_doctors'))
    
    conn.close()
    return render_template('edit_doctor.html', doctor=doctor)

@app.route('/admin/doctor/delete/<int:id>')
def delete_doctor(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    conn.execute('DELETE FROM Doctors WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Doctor deleted successfully!', 'success')
    return redirect(url_for('admin_doctors'))

@app.route('/admin/appointment/add', methods=['GET', 'POST'])
def add_appointment():
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    
    if request.method == 'POST':
        patient_id = request.form.get('patientId')
        doctor_id = request.form.get('doctorId')
        date = request.form.get('date')
        time_slot = request.form.get('timeSlot')
        reason = request.form.get('reason')
        status = request.form.get('status')
        now = datetime.now().isoformat()
        
        conn.execute('''
            INSERT INTO Appointments 
            (patientId, doctorId, date, timeSlot, reason, status, createdDate)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (patient_id, doctor_id, date, time_slot, reason, status, now))
        conn.commit()
        conn.close()
        
        flash('Appointment added successfully!', 'success')
        return redirect(url_for('appointments'))
    
    migrants = conn.execute('SELECT id, firstName, lastName FROM MigrantWorkers').fetchall()
    doctors = conn.execute('SELECT id, firstName, lastName FROM Doctors').fetchall()
    conn.close()
    
    return render_template('add_appointment.html', migrants=migrants, doctors=doctors)

@app.route('/admin/appointment/edit/<int:id>', methods=['GET', 'POST'])
def edit_appointment(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    appointment = conn.execute('''
        SELECT a.*, m.firstName, m.lastName, d.firstName as docFirstName, d.lastName as docLastName
        FROM Appointments a
        JOIN MigrantWorkers m ON a.patientId = m.id
        JOIN Doctors d ON a.doctorId = d.id
        WHERE a.id = ?
    ''', (id,)).fetchone()
    
    if request.method == 'POST':
        patient_id = request.form.get('patientId')
        doctor_id = request.form.get('doctorId')
        date = request.form.get('date')
        time_slot = request.form.get('timeSlot')
        reason = request.form.get('reason')
        status = request.form.get('status')
        
        conn.execute('''
            UPDATE Appointments 
            SET patientId=?, doctorId=?, date=?, timeSlot=?, reason=?, status=?
            WHERE id=?
        ''', (patient_id, doctor_id, date, time_slot, reason, status, id))
        conn.commit()
        conn.close()
        
        flash('Appointment updated successfully!', 'success')
        return redirect(url_for('appointments'))
    
    migrants = conn.execute('SELECT id, firstName, lastName FROM MigrantWorkers').fetchall()
    doctors = conn.execute('SELECT id, firstName, lastName FROM Doctors').fetchall()
    conn.close()
    
    return render_template('edit_appointment.html', 
                          appointment=appointment, 
                          migrants=migrants, 
                          doctors=doctors)

@app.route('/admin/appointment/delete/<int:id>')
def delete_appointment(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    conn.execute('DELETE FROM Appointments WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Appointment deleted successfully!', 'success')
    return redirect(url_for('appointments'))

@app.route('/admin/record/delete/<int:id>')
def delete_medical_record(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    conn.execute('DELETE FROM MedicalRecords WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Medical record deleted successfully!', 'success')
    return redirect(url_for('medical_records'))

@app.route('/admin/record/view/<int:id>')
def view_record(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    record = conn.execute('''
        SELECT m.*, p.firstName, p.lastName as patientName, d.firstName as docFirstName, d.lastName as docLastName
        FROM MedicalRecords m
        JOIN MigrantWorkers p ON m.patientId = p.id
        JOIN Doctors d ON m.doctorId = d.id
        WHERE m.id = ?
    ''', (id,)).fetchone()
    conn.close()
    
    return render_template('view_record.html', record=record)

# Migrant-specific functionality
@app.route('/book_appointment', methods=['GET', 'POST'])
def book_appointment():
    if not session.get('migrant_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    
    if request.method == 'POST':
        doctor_id = request.form.get('doctorId')
        date = request.form.get('date')
        time_slot = request.form.get('timeSlot')
        reason = request.form.get('reason')
        now = datetime.now().isoformat()
        
        conn.execute('''
            INSERT INTO Appointments 
            (patientId, doctorId, date, timeSlot, reason, status, createdDate)
            VALUES (?, ?, ?, ?, ?, 'Scheduled', ?)
        ''', (session.get('migrant_id'), doctor_id, date, time_slot, reason, now))
        conn.commit()
        conn.close()
        
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('appointments'))
    
    doctors = conn.execute('SELECT id, firstName, lastName, specialization FROM Doctors').fetchall()
    conn.close()
    return render_template('book_appointment.html', doctors=doctors)

# Doctor-specific functionality
@app.route('/add_record', methods=['GET', 'POST'])
def add_record():
    if not session.get('doctor_logged_in'):
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    
    if request.method == 'POST':
        patient_id = request.form.get('patientId')
        visit_date = request.form.get('visitDate')
        symptoms = request.form.get('symptoms')
        diagnosis = request.form.get('diagnosis')
        prescriptions = request.form.get('prescriptions')
        follow_up = request.form.get('followUpDate')
        now = datetime.now().isoformat()
        
        conn.execute('''
            INSERT INTO MedicalRecords 
            (patientId, doctorId, visitDate, symptoms, diagnosis, prescriptions, followUpDate, createdDate)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (patient_id, session.get('doctor_id'), visit_date, symptoms, diagnosis, prescriptions, follow_up, now))
        conn.commit()
        conn.close()
        
        flash('Medical record added successfully!', 'success')
        return redirect(url_for('medical_records'))
    
    patients = conn.execute('''
        SELECT DISTINCT m.id, m.firstName, m.lastName 
        FROM MigrantWorkers m
        JOIN Appointments a ON m.id = a.patientId
        WHERE a.doctorId = ?
    ''', (session.get('doctor_id'),)).fetchall()
    
    conn.close()
    return render_template('add_record.html', patients=patients)

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Create database if it doesn't exist
    if not os.path.exists('DigitalHealthRecord.db'):
        conn = sqlite3.connect('DigitalHealthRecord.db')
        cursor = conn.cursor()

        # Create Migrant Workers Table with username/password
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS MigrantWorkers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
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

        # Create Doctors Table with username/password
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            firstName TEXT,
            lastName TEXT,
            email TEXT UNIQUE,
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
        print("✅ Database created successfully!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)