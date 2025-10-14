"""
Aplikasi Absensi Palma Progress Shipyard - Web Version
Flask-based web application for attendance code system
"""

from flask import Flask, render_template, request, jsonify, send_file, session, redirect, url_for, flash
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import os
import json
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import io

app = Flask(__name__)
app.secret_key = 'palma_progress_shipyard_2024_secure_key_change_in_production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

class AbsensiProcessor:
    def __init__(self):
        self.db_path = "absensi_advanced.db"
        self.setup_database()
        self.setup_master_tables()
    
    def setup_database(self):
        """Setup SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT,
                role TEXT DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create default admin user if not exists
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            admin_password = generate_password_hash('admin123')
            cursor.execute('''
                INSERT INTO users (username, password, full_name, role)
                VALUES (?, ?, ?, ?)
            ''', ('admin', admin_password, 'Administrator', 'admin'))
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS absensi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                nama TEXT,
                jam_masuk TEXT,
                jam_keluar TEXT,
                tipe_kode TEXT,
                no_break INTEGER,
                jam_efektif REAL,
                jam_setara REAL,
                kode_angka INTEGER,
                kode_tilde TEXT,
                basic REAL,
                lembur_1_5 REAL,
                lembur_2 REAL,
                lembur_3 REAL,
                lembur_4 REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Create master tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS master_np (
                kode_angka INTEGER PRIMARY KEY,
                kode_tilde TEXT,
                jam_efektif REAL,
                basic REAL,
                lembur_1_5 REAL,
                lembur_2 REAL,
                lembur_3 REAL,
                lembur_4 REAL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS master_njp (
                kode_angka INTEGER PRIMARY KEY,
                kode_tilde TEXT,
                jam_efektif REAL,
                basic REAL,
                lembur_1_5 REAL,
                lembur_2 REAL,
                lembur_3 REAL,
                lembur_4 REAL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS master_lp (
                kode_angka INTEGER PRIMARY KEY,
                kode_tilde TEXT,
                jam_efektif REAL,
                basic REAL,
                lembur_2 REAL,
                lembur_3 REAL,
                lembur_4 REAL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def setup_master_tables(self):
        """Setup master tables with predefined data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Master NP data
        np_data = [
            (101, 'NP~8.00', 0, 0.00, 0.00, 0.00, 0.00, 0.00),
            (102, 'NP~9.00', 1, 0.25, 0.00, 0.00, 0.00, 0.00),
            (103, 'NP~10.00', 2, 0.38, 0.00, 0.00, 0.00, 0.00),
            (104, 'NP~11.00', 3, 0.50, 0.00, 0.00, 0.00, 0.00),
            (105, 'NP~12.00', 4, 0.63, 0.00, 0.00, 0.00, 0.00),
            (106, 'NP~13.00', 4, 0.63, 0.00, 0.00, 0.00, 0.00),
            (107, 'NP~14.00', 5, 0.75, 0.00, 0.00, 0.00, 0.00),
            (108, 'NP~15.00', 6, 0.88, 0.00, 0.00, 0.00, 0.00),
            (109, 'NP~15.59', 7, 0.94, 0.00, 0.00, 0.00, 0.00),
            (110, 'NP~16.00', 8, 1.00, 0.00, 0.00, 0.00, 0.00),
            (111, 'NP~16.59', 8, 1.00, 0.50, 0.00, 0.00, 0.00),
            (112, 'NP~17.00', 8, 1.00, 1.00, 0.00, 0.00, 0.00),
            (113, 'NP~18.00', 9, 1.00, 1.00, 0.00, 0.00, 0.00),
            (114, 'NP~19.00', 10, 1.00, 1.00, 1.00, 0.00, 0.00),
            (115, 'NP~20.00', 11, 1.00, 1.00, 2.00, 0.00, 0.00),
            (116, 'NP~21.00', 12, 1.00, 1.00, 3.00, 0.00, 0.00),
            (117, 'NP~22.00', 13, 1.00, 1.00, 4.00, 1.00, 0.00),
            (118, 'NP~23.00', 13, 1.00, 1.00, 4.00, 0.00, 0.00),
            (119, 'NP~24.00', 14, 1.00, 1.00, 5.00, 0.00, 0.00),
            (120, 'NP~1.00', 15, 1.00, 1.00, 6.00, 0.00, 0.00),
            (121, 'NP~2.00', 16, 1.00, 1.00, 7.00, 0.00, 0.00),
            (122, 'NP~3.00', 17, 1.00, 1.00, 8.00, 0.00, 0.00),
            (123, 'NP~4.00', 17, 1.00, 1.00, 8.00, 0.00, 0.00),
            (124, 'NP~5.00', 18, 1.00, 1.00, 9.00, 0.00, 0.00),
            (125, 'NP~6.00', 19, 1.00, 1.00, 10.00, 0.00, 0.00),
            (126, 'NP~7.00', 20, 1.00, 1.00, 11.00, 0.00, 0.00)
        ]
        
        # Master NJP data
        njp_data = [
            (201, 'NJP~8.00', 0, 0.13, 0.00, 0.00, 0.00, 0.00),
            (202, 'NJP~9.00', 1, 0.25, 0.00, 0.00, 0.00, 0.00),
            (203, 'NJP~10.00', 2, 0.38, 0.00, 0.00, 0.00, 0.00),
            (204, 'NJP~11.00', 3, 0.50, 0.00, 0.00, 0.00, 0.00),
            (205, 'NJP~11.30', 3.5, 0.56, 0.00, 0.00, 0.00, 0.00),
            (206, 'NJP~13.30', 3.5, 0.56, 0.00, 0.00, 0.00, 0.00),
            (207, 'NJP~14.00', 4.5, 0.63, 0.00, 0.00, 0.00, 0.00),
            (208, 'NJP~15.00', 5.5, 0.75, 0.00, 0.00, 0.00, 0.00),
            (209, 'NJP~16.00', 6.5, 0.88, 0.00, 0.00, 0.00, 0.00),
            (210, 'NJP~16.59', 7.5, 0.94, 0.00, 0.00, 0.00, 0.00),
            (211, 'NJP~17.00', 8, 1.00, 0.00, 0.00, 0.00, 0.00),
            (212, 'NJP~18.00', 9, 1.00, 0.00, 0.00, 0.00, 0.00),
            (213, 'NJP~19.00', 10, 1.00, 1.00, 0.00, 0.00, 0.00),
            (214, 'NJP~20.00', 11, 1.00, 1.00, 1.00, 0.00, 0.00),
            (215, 'NJP~21.00', 12, 1.00, 1.00, 2.00, 0.00, 0.00),
            (216, 'NJP~22.00', 13, 1.00, 1.00, 3.00, 0.00, 0.00),
            (217, 'NJP~23.00', 13, 1.00, 1.00, 3.00, 0.00, 0.00),
            (218, 'NJP~24.00', 14, 1.00, 1.00, 4.00, 0.00, 0.00),
            (219, 'NJP~1.00', 15, 1.00, 1.00, 5.00, 0.00, 0.00),
            (220, 'NJP~2.00', 16, 1.00, 1.00, 6.00, 0.00, 0.00),
            (221, 'NJP~3.00', 17, 1.00, 1.00, 7.00, 0.00, 0.00),
            (222, 'NJP~4.00', 17, 1.00, 1.00, 7.00, 0.00, 0.00),
            (223, 'NJP~5.00', 18, 1.00, 1.00, 8.00, 0.00, 0.00),
            (224, 'NJP~6.00', 19, 1.00, 1.00, 9.00, 0.00, 0.00),
            (225, 'NJP~7.00', 20, 1.00, 1.00, 10.00, 0.00, 0.00)
        ]
        
        # Master LP data
        lp_data = [
            (301, 'LP~8.00', 0, 1.00, 0.00, 0.00, 0.00),
            (302, 'LP~9.00', 1, 1.00, 2.00, 0.00, 0.00),
            (303, 'LP~10.00', 2, 1.00, 3.00, 0.00, 0.00),
            (304, 'LP~11.00', 3, 1.00, 4.00, 0.00, 0.00),
            (305, 'LP~11.59', 3.98, 1.00, 5.50, 0.00, 0.00),
            (306, 'LP~12.00', 4, 1.00, 5.00, 0.00, 0.00),
            (307, 'LP~13.00', 4, 1.00, 5.00, 0.00, 0.00),
            (308, 'LP~14.00', 5, 1.00, 6.00, 0.00, 0.00),
            (309, 'LP~14.59', 5.98, 1.00, 6.50, 0.00, 0.00),
            (310, 'LP~15.00', 6, 1.00, 7.00, 0.00, 0.00),
            (311, 'LP~15.59', 6.98, 1.00, 7.50, 0.00, 0.00),
            (312, 'LP~16.00', 7, 1.00, 8.00, 0.00, 0.00),
            (313, 'LP~16.59', 7.98, 1.00, 8.00, 0.50, 0.00),
            (314, 'LP~17.00', 8, 1.00, 8.00, 1.00, 0.00),
            (315, 'LP~18.00', 9, 1.00, 8.00, 1.00, 1.00),
            (316, 'LP~19.00', 10, 1.00, 8.00, 1.00, 1.00),
            (317, 'LP~20.00', 11, 1.00, 8.00, 1.00, 2.00),
            (318, 'LP~21.00', 12, 1.00, 8.00, 1.00, 3.00),
            (319, 'LP~22.00', 13, 1.00, 8.00, 1.00, 4.00),
            (320, 'LP~23.00', 14, 1.00, 8.00, 1.00, 5.00),
            (321, 'LP~24.00', 15, 1.00, 8.00, 1.00, 6.00),
            (322, 'LP~1.00', 16, 1.00, 8.00, 1.00, 6.00),
            (323, 'LP~2.00', 17, 1.00, 8.00, 1.00, 7.00),
            (324, 'LP~3.00', 18, 1.00, 8.00, 1.00, 8.00),
            (325, 'LP~4.00', 19, 1.00, 8.00, 1.00, 9.00),
            (326, 'LP~5.00', 19, 1.00, 8.00, 1.00, 9.00),
            (327, 'LP~6.00', 20, 1.00, 8.00, 1.00, 10.00),
            (328, 'LP~7.00', 21, 1.00, 8.00, 1.00, 11.00)
        ]
        
        # Insert master data
        cursor.executemany('''
            INSERT OR REPLACE INTO master_np 
            (kode_angka, kode_tilde, jam_efektif, basic, lembur_1_5, lembur_2, lembur_3, lembur_4)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', np_data)
        
        cursor.executemany('''
            INSERT OR REPLACE INTO master_njp 
            (kode_angka, kode_tilde, jam_efektif, basic, lembur_1_5, lembur_2, lembur_3, lembur_4)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', njp_data)
        
        cursor.executemany('''
            INSERT OR REPLACE INTO master_lp 
            (kode_angka, kode_tilde, jam_efektif, basic, lembur_2, lembur_3, lembur_4)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', lp_data)
        
        conn.commit()
        conn.close()
    
    def convert_time_format(self, time_value):
        """Convert various time formats to HH:MM:SS"""
        try:
            if isinstance(time_value, str):
                return time_value.strip()
            elif hasattr(time_value, 'strftime'):
                return time_value.strftime("%H:%M:%S")
            elif isinstance(time_value, (int, float)):
                total_seconds = int(time_value * 24 * 3600)
                hours = total_seconds // 3600
                minutes = (total_seconds % 3600) // 60
                seconds = total_seconds % 60
                return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            else:
                return str(time_value)
        except Exception:
            return str(time_value)
    
    def adjust_jam_masuk(self, jam_masuk, jam_shift="07:00"):
        """Adjust jam masuk"""
        try:
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    jm = datetime.strptime(jam_masuk, fmt)
                    break
                except Exception:
                    continue
            else:
                return jam_masuk
            
            js = datetime.strptime(jam_shift, "%H:%M")
            
            if jm <= js:
                return js.strftime("%H:%M")
            else:
                jm_bulat = (jm + timedelta(hours=1)).replace(minute=0, second=0)
                return jm_bulat.strftime("%H:%M")
        except Exception:
            return jam_masuk
    
    def adjust_jam_pulang(self, jam_pulang):
        """Adjust jam pulang"""
        try:
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    jp = datetime.strptime(jam_pulang, fmt)
                    break
                except Exception:
                    continue
            else:
                return jam_pulang
            
            if jp.minute >= 30:
                jp_adjusted = (jp + timedelta(hours=1)).replace(minute=0, second=0)
            else:
                jp_adjusted = jp.replace(minute=0, second=0)
            
            return jp_adjusted.strftime("%H:%M")
        except Exception:
            return jam_pulang
    
    def find_master_code_by_jam_pulang(self, jam_masuk, jam_pulang, tipe_kode, no_break=0):
        """Find kode based on jam pulang"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            jam_masuk_adj = self.adjust_jam_masuk(jam_masuk)
            jam_pulang_adj = self.adjust_jam_pulang(jam_pulang)
            
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    jp = datetime.strptime(jam_pulang_adj, fmt)
                    jam_pulang_float = jp.hour + jp.minute / 60.0
                    break
                except Exception:
                    continue
            else:
                conn.close()
                return None, None
            
            if no_break and isinstance(no_break, (int, float)):
                jam_pulang_float += no_break
            
            if tipe_kode == "NP":
                table = "master_np"
            elif tipe_kode == "NJP":
                table = "master_njp"
            elif tipe_kode == "LP":
                table = "master_lp"
            else:
                conn.close()
                return None, None
            
            cursor.execute(f"SELECT kode_angka, kode_tilde FROM {table} ORDER BY kode_angka")
            rows = cursor.fetchall()
            
            best = None
            best_val = -999
            
            for kode_angka, kode_tilde in rows:
                try:
                    jam_tilde_str = kode_tilde.split("~")[1]
                    jam_tilde_float = float(jam_tilde_str)
                    
                    if jam_pulang_float >= jam_tilde_float and jam_tilde_float > best_val:
                        best = (kode_angka, kode_tilde)
                        best_val = jam_tilde_float
                except Exception:
                    continue
            
            if not best:
                min_diff = float('inf')
                for kode_angka, kode_tilde in rows:
                    try:
                        jam_tilde_str = kode_tilde.split("~")[1]
                        jam_tilde_float = float(jam_tilde_str)
                        diff = abs(jam_pulang_float - jam_tilde_float)
                        if diff < min_diff:
                            best = (kode_angka, kode_tilde)
                            min_diff = diff
                    except Exception:
                        continue
            
            conn.close()
            return best if best else (None, None)
            
        except Exception as e:
            print(f"Error mapping kode: {e}")
            return None, None
    
    def get_master_values(self, kode_angka, tipe_kode):
        """Get values from master table"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if tipe_kode == "NP":
                cursor.execute("SELECT basic, lembur_1_5, lembur_2, lembur_3, lembur_4 FROM master_np WHERE kode_angka = ?", (kode_angka,))
            elif tipe_kode == "NJP":
                cursor.execute("SELECT basic, lembur_1_5, lembur_2, lembur_3, lembur_4 FROM master_njp WHERE kode_angka = ?", (kode_angka,))
            elif tipe_kode == "LP":
                cursor.execute("SELECT basic, lembur_2, lembur_3, lembur_4 FROM master_lp WHERE kode_angka = ?", (kode_angka,))
                result = cursor.fetchone()
                conn.close()
                if result:
                    return result[0], 0.0, result[1], result[2], result[3]
                return 0.0, 0.0, 0.0, 0.0, 0.0
            
            result = cursor.fetchone()
            conn.close()
            if result:
                return result
            return 0.0, 0.0, 0.0, 0.0, 0.0
        except Exception:
            return 0.0, 0.0, 0.0, 0.0, 0.0
    
    def process_data(self, df, tipe_kode_default="NP", no_break_default=0):
        """Process attendance data"""
        results = []
        
        for idx, row in df.iterrows():
            try:
                nama = row['Nama']
                jam_masuk = self.convert_time_format(row['Jam_Masuk'])
                jam_keluar = self.convert_time_format(row['Jam_Keluar'])
                
                # Get tipe kode (from data or default)
                tipe_kode = row.get('Tipe_Kode', tipe_kode_default)
                no_break = row.get('No_Break', no_break_default)
                
                # Find kode
                kode_angka, kode_tilde = self.find_master_code_by_jam_pulang(
                    jam_masuk, jam_keluar, tipe_kode, no_break
                )
                
                # Get master values
                if kode_angka:
                    basic, lembur_1_5, lembur_2, lembur_3, lembur_4 = self.get_master_values(kode_angka, tipe_kode)
                else:
                    basic, lembur_1_5, lembur_2, lembur_3, lembur_4 = 0.0, 0.0, 0.0, 0.0, 0.0
                
                result = {
                    'Nama': nama,
                    'Jam Masuk': jam_masuk,
                    'Jam Keluar': jam_keluar,
                    'Tipe Kode': tipe_kode,
                    'No Break': no_break,
                    'Kode Angka': kode_angka or 0,
                    'Kode Tilde': kode_tilde or '',
                    'Basic': basic,
                    'Lembur 1.5': lembur_1_5,
                    'Lembur 2': lembur_2,
                    'Lembur 3': lembur_3,
                    'Lembur 4': lembur_4
                }
                
                results.append(result)
            except Exception as e:
                print(f"Error processing row {idx}: {e}")
                continue
        
        return results

# Initialize processor
processor = AbsensiProcessor()

@app.route('/')
@login_required
def index():
    """Main page"""
    user_name = session.get('user_name', 'User')
    return render_template('index.html', user_name=user_name)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('Username dan password harus diisi!', 'error')
            return render_template('login.html')
        
        # Check user in database
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, password, full_name, role FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user[2], password):
            # Login successful
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['user_name'] = user[3] or user[1]
            session['role'] = user[4]
            flash(f'Selamat datang, {session["user_name"]}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Username atau password salah!', 'error')
            return render_template('login.html')
    
    # GET request - show login form
    if 'user_id' in session:
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout"""
    session.clear()
    flash('Anda telah logout.', 'success')
    return redirect(url_for('login'))

@app.route('/admin/users')
@login_required
def admin_users():
    """Admin page for user management"""
    # Check if user is admin
    if session.get('role') != 'admin':
        flash('Anda tidak memiliki akses ke halaman ini.', 'error')
        return redirect(url_for('index'))
    
    # Get all users
    conn = sqlite3.connect(processor.db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, full_name, role, created_at FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()
    conn.close()
    
    return render_template('admin_users.html', users=users)

@app.route('/admin/users/add', methods=['POST'])
@login_required
def admin_add_user():
    """Add new user"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        username = request.form.get('username')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        role = request.form.get('role', 'user')
        
        # Validation
        if not username or not password:
            flash('Username dan password harus diisi!', 'error')
            return redirect(url_for('admin_users'))
        
        if len(username) < 3:
            flash('Username minimal 3 karakter!', 'error')
            return redirect(url_for('admin_users'))
        
        if len(password) < 6:
            flash('Password minimal 6 karakter!', 'error')
            return redirect(url_for('admin_users'))
        
        # Check if username exists
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (username,))
        if cursor.fetchone()[0] > 0:
            conn.close()
            flash('Username sudah digunakan!', 'error')
            return redirect(url_for('admin_users'))
        
        # Hash password and insert
        hashed_password = generate_password_hash(password)
        cursor.execute('''
            INSERT INTO users (username, password, full_name, role)
            VALUES (?, ?, ?, ?)
        ''', (username, hashed_password, full_name, role))
        conn.commit()
        conn.close()
        
        flash(f'User "{username}" berhasil ditambahkan!', 'success')
        return redirect(url_for('admin_users'))
    
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('admin_users'))

@app.route('/admin/users/delete/<int:user_id>', methods=['POST'])
@login_required
def admin_delete_user(user_id):
    """Delete user"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        # Prevent deleting own account
        if user_id == session.get('user_id'):
            flash('Anda tidak bisa menghapus akun sendiri!', 'error')
            return redirect(url_for('admin_users'))
        
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        
        # Get username before delete
        cursor.execute("SELECT username FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        
        if not user:
            flash('User tidak ditemukan!', 'error')
            return redirect(url_for('admin_users'))
        
        # Delete user
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        
        flash(f'User "{user[0]}" berhasil dihapus!', 'success')
        return redirect(url_for('admin_users'))
    
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('admin_users'))

@app.route('/admin/users/edit/<int:user_id>', methods=['POST'])
@login_required
def admin_edit_user(user_id):
    """Edit user"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        full_name = request.form.get('full_name')
        role = request.form.get('role')
        new_password = request.form.get('new_password')
        
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        
        # Update full name and role
        cursor.execute('''
            UPDATE users 
            SET full_name = ?, role = ?
            WHERE id = ?
        ''', (full_name, role, user_id))
        
        # Update password if provided
        if new_password and len(new_password) >= 6:
            hashed_password = generate_password_hash(new_password)
            cursor.execute("UPDATE users SET password = ? WHERE id = ?", (hashed_password, user_id))
        
        conn.commit()
        conn.close()
        
        flash('User berhasil diupdate!', 'success')
        return redirect(url_for('admin_users'))
    
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('admin_users'))

@app.route('/history')
@login_required
def history():
    """View user's history of processed data"""
    user_id = session.get('user_id')
    username = session.get('username')
    role = session.get('role')
    
    conn = sqlite3.connect(processor.db_path)
    cursor = conn.cursor()
    
    # If admin, show all data. If user, show only their data
    if role == 'admin':
        cursor.execute('''
            SELECT id, username, nama, jam_masuk, jam_keluar, tipe_kode, no_break,
                   kode_angka, kode_tilde, basic, lembur_1_5, lembur_2, lembur_3, lembur_4, created_at
            FROM absensi 
            ORDER BY created_at DESC
            LIMIT 1000
        ''')
    else:
        cursor.execute('''
            SELECT id, username, nama, jam_masuk, jam_keluar, tipe_kode, no_break,
                   kode_angka, kode_tilde, basic, lembur_1_5, lembur_2, lembur_3, lembur_4, created_at
            FROM absensi 
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 1000
        ''', (user_id,))
    
    records = cursor.fetchall()
    
    # Get statistics
    if role == 'admin':
        cursor.execute("SELECT COUNT(*), COUNT(DISTINCT username) FROM absensi")
        total_records, total_users = cursor.fetchone()
    else:
        cursor.execute("SELECT COUNT(*) FROM absensi WHERE user_id = ?", (user_id,))
        total_records = cursor.fetchone()[0]
        total_users = 1
    
    conn.close()
    
    return render_template('history.html', 
                         records=records, 
                         total_records=total_records,
                         total_users=total_users,
                         is_admin=(role == 'admin'))

@app.route('/history/delete/<int:record_id>', methods=['POST'])
@login_required
def delete_history_record(record_id):
    """Delete a history record"""
    user_id = session.get('user_id')
    role = session.get('role')
    
    conn = sqlite3.connect(processor.db_path)
    cursor = conn.cursor()
    
    # Check if user owns this record or is admin
    cursor.execute("SELECT user_id FROM absensi WHERE id = ?", (record_id,))
    record = cursor.fetchone()
    
    if not record:
        flash('Record tidak ditemukan!', 'error')
        return redirect(url_for('history'))
    
    if role != 'admin' and record[0] != user_id:
        flash('Anda tidak memiliki akses untuk menghapus record ini!', 'error')
        return redirect(url_for('history'))
    
    cursor.execute("DELETE FROM absensi WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
    
    flash('Record berhasil dihapus!', 'success')
    return redirect(url_for('history'))

@app.route('/history/export')
@login_required
def export_history():
    """Export user's history to CSV"""
    user_id = session.get('user_id')
    role = session.get('role')
    
    conn = sqlite3.connect(processor.db_path)
    cursor = conn.cursor()
    
    # If admin, export all. If user, export only their data
    if role == 'admin':
        cursor.execute('''
            SELECT username, nama, jam_masuk, jam_keluar, tipe_kode, no_break,
                   kode_angka, kode_tilde, basic, lembur_1_5, lembur_2, lembur_3, lembur_4, created_at
            FROM absensi 
            ORDER BY created_at DESC
        ''')
        columns = ['Username', 'Nama', 'Jam Masuk', 'Jam Keluar', 'Tipe Kode', 'No Break',
                  'Kode Angka', 'Kode Tilde', 'Basic', 'Lembur 1.5', 'Lembur 2', 'Lembur 3', 'Lembur 4', 'Tanggal']
    else:
        cursor.execute('''
            SELECT nama, jam_masuk, jam_keluar, tipe_kode, no_break,
                   kode_angka, kode_tilde, basic, lembur_1_5, lembur_2, lembur_3, lembur_4, created_at
            FROM absensi 
            WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (user_id,))
        columns = ['Nama', 'Jam Masuk', 'Jam Keluar', 'Tipe Kode', 'No Break',
                  'Kode Angka', 'Kode Tilde', 'Basic', 'Lembur 1.5', 'Lembur 2', 'Lembur 3', 'Lembur 4', 'Tanggal']
    
    records = cursor.fetchall()
    conn.close()
    
    # Create DataFrame
    df = pd.DataFrame(records, columns=columns)
    
    # Create CSV in memory
    output = io.StringIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    # Convert to bytes
    mem = io.BytesIO()
    mem.write(output.getvalue().encode('utf-8'))
    mem.seek(0)
    
    return send_file(
        mem,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'history_absensi_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

@app.route('/api/upload', methods=['POST'])
@login_required
def upload_file():
    """Upload and process CSV/Excel file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Get parameters
        tipe_kode = request.form.get('tipe_kode', 'NP')
        no_break = int(request.form.get('no_break', 0))
        
        # Read file
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file)
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file)
        else:
            return jsonify({'error': 'Invalid file format. Use CSV or Excel'}), 400
        
        # Validate columns
        required_columns = ['Nama', 'Jam_Masuk', 'Jam_Keluar']
        missing = [col for col in required_columns if col not in df.columns]
        if missing:
            return jsonify({'error': f'Missing columns: {", ".join(missing)}'}), 400
        
        # Process data
        results = processor.process_data(df, tipe_kode, no_break)
        
        # Store in session
        session['data'] = results
        
        return jsonify({
            'success': True,
            'data': results,
            'count': len(results)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/save', methods=['POST'])
@login_required
def save_to_database():
    """Save data to database"""
    try:
        data = request.json.get('data', [])
        
        if not data:
            return jsonify({'error': 'No data to save'}), 400
        
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        
        # Get user info from session
        user_id = session.get('user_id')
        username = session.get('username')
        
        # Insert new data with user tracking
        for row in data:
            cursor.execute('''
                INSERT INTO absensi (user_id, username, nama, jam_masuk, jam_keluar, tipe_kode, no_break,
                                   kode_angka, kode_tilde, basic, lembur_1_5, lembur_2, lembur_3, lembur_4)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id, username, row['Nama'], row['Jam Masuk'], row['Jam Keluar'], row['Tipe Kode'],
                row['No Break'], row['Kode Angka'], row['Kode Tilde'],
                row['Basic'], row['Lembur 1.5'], row['Lembur 2'], row['Lembur 3'], row['Lembur 4']
            ))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': f'{len(data)} rows saved to database'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export', methods=['POST'])
@login_required
def export_to_csv():
    """Export data to CSV"""
    try:
        data = request.json.get('data', [])
        
        if not data:
            return jsonify({'error': 'No data to export'}), 400
        
        # Create DataFrame
        df = pd.DataFrame(data)
        
        # Create CSV in memory
        output = io.StringIO()
        df.to_csv(output, index=False)
        output.seek(0)
        
        # Convert to bytes
        mem = io.BytesIO()
        mem.write(output.getvalue().encode('utf-8'))
        mem.seek(0)
        
        return send_file(
            mem,
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'absensi_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/template')
@login_required
def download_template():
    """Download CSV template"""
    try:
        template_data = {
            'Nama': ['ALZI', 'BUDI', 'SARI'],
            'Jam_Masuk': ['07:56:17', '08:01:59', '07:55:05'],
            'Jam_Keluar': ['17:07:39', '17:05:53', '12:09:03']
        }
        df = pd.DataFrame(template_data)
        
        output = io.StringIO()
        df.to_csv(output, index=False)
        output.seek(0)
        
        mem = io.BytesIO()
        mem.write(output.getvalue().encode('utf-8'))
        mem.seek(0)
        
        return send_file(
            mem,
            mimetype='text/csv',
            as_attachment=True,
            download_name='template_absensi.csv'
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Aplikasi Absensi Web Server...")
    print("📱 Open browser: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)

