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
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from io import BytesIO
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import io

app = Flask(__name__)
app.secret_key = 'palma_progress_shipyard_2024_secure_key_change_in_production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['RAW_UPLOAD_FOLDER'] = 'uploads/raw_files'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RAW_UPLOAD_FOLDER'], exist_ok=True)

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
        conn = sqlite3.connect(self.db_path, timeout=20)
        cursor = conn.cursor()

        # Improve concurrency for SQLite and avoid database locked
        try:
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.execute("PRAGMA busy_timeout=20000;")
        except Exception:
            pass
        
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
            CREATE TABLE IF NOT EXISTS history_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                start_date TEXT,
                end_date TEXT,
                original_filename TEXT,
                file_path TEXT,
                record_count INTEGER,
                employee_name TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Migration: ensure employee_name exists in history_files for old databases
        try:
            cursor.execute("PRAGMA table_info(history_files)")
            hcols = [row[1] for row in cursor.fetchall()]
            if 'employee_name' not in hcols:
                cursor.execute("ALTER TABLE history_files ADD COLUMN employee_name TEXT")
        except Exception:
            pass
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS absensi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                history_file_id INTEGER,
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
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (history_file_id) REFERENCES history_files (id)
            )
        ''')

        # Migration: ensure 'history_file_id' exists in absensi for old databases
        try:
            cursor.execute("PRAGMA table_info(absensi)")
            cols = [row[1] for row in cursor.fetchall()]
            if 'history_file_id' not in cols:
                cursor.execute("ALTER TABLE absensi ADD COLUMN history_file_id INTEGER")
        except Exception:
            pass
        
        conn.commit()
        conn.close()
    
    def setup_master_tables(self):
        """Setup master tables with predefined data"""
        conn = sqlite3.connect(self.db_path, timeout=20)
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
    
    def detect_day_and_shift_type(self, tanggal_str, hari_str=None):
        """Auto-detect day and shift type from date or day name"""
        try:
            # If hari_str is provided directly
            if hari_str:
                hari_indo = hari_str.strip()
            else:
                # Parse date to get day
                date_formats = ["%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"]
                dt = None
                for fmt in date_formats:
                    try:
                        dt = datetime.strptime(str(tanggal_str), fmt)
                        break
                    except:
                        continue
                
                if not dt:
                    return "NP", "Senin"  # Default
                
                # Map English day to Indonesian
                day_map = {
                    'Monday': 'Senin', 
                    'Tuesday': 'Selasa', 
                    'Wednesday': 'Rabu', 
                    'Thursday': 'Kamis',
                    'Friday': 'Jum\'at', 
                    'Saturday': 'Sabtu', 
                    'Sunday': 'Minggu'
                }
                hari_indo = day_map.get(dt.strftime("%A"), "Senin")
            
            # Determine shift type based on day
            hari_lower = hari_indo.lower()
            if any(h in hari_lower for h in ['senin', 'selasa', 'rabu', 'kamis']):
                return "NP", hari_indo
            elif any(h in hari_lower for h in ['jum', 'jumat']):
                return "NJP", hari_indo
            elif any(h in hari_lower for h in ['sabtu', 'minggu']):
                return "LP", hari_indo
            else:
                return "NP", hari_indo  # Default
                
        except Exception as e:
            print(f"Error detecting day: {e}")
            return "NP", "Senin"
    
    def convert_time_format(self, time_value):
        """Convert various time formats to HH:MM:SS"""
        try:
            if pd.isna(time_value) or time_value == '' or time_value is None:
                return ''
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
            return str(time_value) if time_value else ''
    
    def adjust_jam_masuk(self, jam_masuk, patokan="08:00"):
        """
        Adjust jam masuk dengan logika:
        - Jika dalam rentang 06:01-08:00 → 08:00
        - Jika tepat atau lebih awal (≤06:00) → 06:00
        - Jika lewat patokan (08:01+) → bulatkan ke jam berikutnya
        """
        try:
            # Parse jam masuk
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    jm = datetime.strptime(jam_masuk, fmt)
                    break
                except Exception:
                    continue
            else:
                return jam_masuk
            
            # Get patokan time (default 08:00)
            patokan_time = datetime.strptime(patokan, "%H:%M")
            
            # Set batas bawah ke 06:00
            batas_bawah = datetime.strptime("06:00", "%H:%M")
            
            # Jika masuk dalam range (06:01 sampai 08:00)
            # Contoh: 06:01 - 08:00 → 08:00
            batas_bawah_plus_1min = batas_bawah + timedelta(minutes=1)
            if batas_bawah_plus_1min <= jm <= patokan_time:
                return patokan_time.strftime("%H:%M")
            
            # Jika masuk <= 06:00 → tetap 06:00
            if jm <= batas_bawah:
                return batas_bawah.strftime("%H:%M")
            
            # Jika masuk > patokan (contoh: 08:01+)
            # Bulatkan ke jam berikutnya
            if jm > patokan_time:
                jam_atas = (jm + timedelta(hours=1)).replace(minute=0, second=0)
                return jam_atas.strftime("%H:%M")
            
            return patokan_time.strftime("%H:%M")
            
        except Exception as e:
            print(f"Error adjust jam masuk: {e}")
            return jam_masuk
    
    def adjust_jam_pulang(self, jam_pulang, jam_masuk=None):
        """
        Adjust jam pulang dengan logika:
        - Jika pulang XX:01 - XX:59 → XX:00 (bulatkan ke bawah)
        - Jika pulang XX:00 → XX:00 (tetap)
        - Exception untuk menit 59: cek kode khusus
        """
        try:
            # Parse jam pulang
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    jp = datetime.strptime(jam_pulang, fmt)
                    break
                except Exception:
                    continue
            else:
                return jam_pulang
            
            # Special case: jika menit = 59
            if jp.minute == 59:
                # Kode khusus dengan .59: 109, 111, 208, 210, 305, 309, 311, 313
                # Corresponding to: 15.59, 16.59, 15.59, 16.59, 11.59, 14.59, 15.59, 16.59
                special_hours_59 = [15, 16, 11, 14]  # jam yang punya kode .59
                
                if jp.hour in special_hours_59:
                    # Return dengan .59 untuk dicek nanti di find_master_code
                    return jp.strftime("%H:%M")
            
            # Default: bulatkan ke jam (hilangkan menit & detik)
            jp_adjusted = jp.replace(minute=0, second=0)
            return jp_adjusted.strftime("%H:%M")
            
        except Exception as e:
            print(f"Error adjust jam pulang: {e}")
            return jam_pulang
    
    def find_master_code_by_jam_pulang(self, jam_masuk, jam_pulang, tipe_kode, no_break=0):
        """Find kode based on jam pulang dengan logic khusus untuk .59"""
        try:
            conn = sqlite3.connect(self.db_path, timeout=20)
            cursor = conn.cursor()
            
            jam_masuk_adj = self.adjust_jam_masuk(jam_masuk)
            jam_pulang_adj = self.adjust_jam_pulang(jam_pulang, jam_masuk)
            
            # Parse jam pulang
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
            
            # Parse jam masuk untuk cek lembur pagi
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    jm = datetime.strptime(jam_masuk_adj, fmt)
                    jam_masuk_hour = jm.hour
                    break
                except Exception:
                    jam_masuk_hour = 8  # default
            
            # Hitung lembur pagi (jika masuk sebelum 08:00)
            lembur_pagi = max(0, 8 - jam_masuk_hour)
            
            # Total jam termasuk lembur pagi
            jam_pulang_total = jam_pulang_float + lembur_pagi
            
            # Auto no-break: jika pulang >= 18:00, otomatis no break 1 jam
            if jam_pulang_float >= 18.0:
                jam_pulang_total += 1
            
            # Add no_break if any (manual adjustment)
            if no_break and isinstance(no_break, (int, float)):
                jam_pulang_total += no_break
            
            # Determine table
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
            
            # Cari kode yang cocok
            best = None
            best_val = -999
            
            for kode_angka, kode_tilde in rows:
                try:
                    jam_tilde_str = kode_tilde.split("~")[1]
                    jam_tilde_float = float(jam_tilde_str)
                    
                    # Exact match untuk .59
                    if jp.minute == 59 and jam_tilde_str.endswith(".59"):
                        # Jika ada lembur pagi, cek apakah total jam cocok
                        if abs(jam_tilde_float - jam_pulang_total) < 0.1:
                            best = (kode_angka, kode_tilde)
                            break
                        elif lembur_pagi == 0 and abs(jam_tilde_float - jam_pulang_float) < 0.1:
                            best = (kode_angka, kode_tilde)
                            break
                    
                    # Regular matching (untuk non-.59)
                    if jam_pulang_total >= jam_tilde_float and jam_tilde_float > best_val:
                        best = (kode_angka, kode_tilde)
                        best_val = jam_tilde_float
                except Exception:
                    continue
            
            # Fallback: cari yang paling dekat
            if not best:
                min_diff = float('inf')
                for kode_angka, kode_tilde in rows:
                    try:
                        jam_tilde_str = kode_tilde.split("~")[1]
                        jam_tilde_float = float(jam_tilde_str)
                        diff = abs(jam_pulang_total - jam_tilde_float)
                        if diff < min_diff and not jam_tilde_str.endswith(".59"):
                            best = (kode_angka, kode_tilde)
                            min_diff = diff
                    except Exception:
                        continue
            
            conn.close()
            return best if best else (None, None)
            
        except Exception as e:
            print(f"Error mapping kode: {e}")
            import traceback
            traceback.print_exc()
            return None, None
    
    def get_master_values(self, kode_angka, tipe_kode):
        """Get values from master table"""
        try:
            conn = sqlite3.connect(self.db_path, timeout=20)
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
        """Process attendance data with auto-detection of shift type based on date/day"""
        results = []
        
        for idx, row in df.iterrows():
            try:
                nama = row.get('Nama', '')
                
                # Handle different CSV formats
                # Format 1: Jam_Masuk, Jam_Keluar (underscore)
                # Format 2: Jam Masuk, Jam Pulang (space)
                jam_masuk = ''
                jam_keluar = ''
                
                if 'Jam_Masuk' in row:
                    jam_masuk = self.convert_time_format(row['Jam_Masuk'])
                elif 'Jam Masuk' in row:
                    jam_masuk = self.convert_time_format(row['Jam Masuk'])
                
                if 'Jam_Keluar' in row:
                    jam_keluar = self.convert_time_format(row['Jam_Keluar'])
                elif 'Jam Keluar' in row:
                    jam_keluar = self.convert_time_format(row['Jam Keluar'])
                elif 'Jam Pulang' in row:
                    jam_keluar = self.convert_time_format(row['Jam Pulang'])
                
                # Check if this is a special status (H = Hari Libur, C = Cuti, A = Alpa, I = Izin, SKI = SK Istirahat, OFF = Tidak Bekerja)
                kode_nomor_raw = row.get('Kode Nomor', '')
                special_statuses = ['H', 'C', 'A', 'I', 'SKI', 'OFF']
                if pd.notna(kode_nomor_raw) and str(kode_nomor_raw).strip() in special_statuses:
                    # Special case: Holiday, Leave, Absent, Permission, Medical Leave, Off Duty
                    kode_tidle_raw = row.get('Kode Tidle', str(kode_nomor_raw).strip())

                    # Map status codes to descriptions
                    status_descriptions = {
                        'H': 'Hari Libur',
                        'C': 'Cuti',
                        'A': 'Alpa',
                        'I': 'Izin',
                        'SKI': 'Surat Keterangan Istirahat',
                        'OFF': 'Sedang Tidak Bekerja'
                    }

                    status_desc = status_descriptions.get(str(kode_nomor_raw).strip(), str(kode_nomor_raw).strip())

                    result = {
                        'Tanggal': row.get('Tanggal', ''),
                        'Hari': row.get('Hari', ''),
                        'Nama': nama,
                        'Jam Masuk': jam_masuk or '-',
                        'Jam Keluar': jam_keluar or '-',
                        'Tipe Kode': str(kode_nomor_raw).strip(),
                        'No Break': 0,
                        'Kode Angka': str(kode_nomor_raw).strip(),
                        'Kode Tilde': status_desc,
                        'Basic': 0.0,
                        'Lembur 1.5': 0.0,
                        'Lembur 2': 0.0,
                        'Lembur 3': 0.0,
                        'Lembur 4': 0.0
                    }
                    results.append(result)
                    continue
                
                # Auto-detect shift type based on Tanggal or Hari
                tipe_kode = tipe_kode_default
                hari = ''
                
                if 'Tanggal' in row or 'Hari' in row:
                    tanggal = row.get('Tanggal', '')
                    hari = row.get('Hari', '')
                    tipe_kode, hari = self.detect_day_and_shift_type(tanggal, hari)
                else:
                    # Use default or from Tipe_Kode column
                    tipe_kode = row.get('Tipe_Kode', tipe_kode_default)
                
                # Handle empty time data (keep row for warning/manual edit)
                if not jam_masuk or not jam_keluar:
                    # Keep the row but with placeholder values
                    result = {
                        'Tanggal': row.get('Tanggal', ''),
                        'Hari': hari or row.get('Hari', ''),
                        'Nama': nama,
                        'Jam Masuk': jam_masuk or '-',
                        'Jam Keluar': jam_keluar or '-',
                        'Tipe Kode': tipe_kode,
                        'No Break': 0,
                        'Kode Angka': 0,
                        'Kode Tilde': '-',
                        'Basic': 0.0,
                        'Lembur 1.5': 0.0,
                        'Lembur 2': 0.0,
                        'Lembur 3': 0.0,
                        'Lembur 4': 0.0
                    }
                    results.append(result)
                    continue
                
                # Get no_break value
                no_break = row.get('No_Break', no_break_default)
                
                # Find kode automatically
                kode_angka, kode_tilde = self.find_master_code_by_jam_pulang(
                    jam_masuk, jam_keluar, tipe_kode, no_break
                )
                
                # Get master values
                if kode_angka:
                    basic, lembur_1_5, lembur_2, lembur_3, lembur_4 = self.get_master_values(kode_angka, tipe_kode)
                else:
                    basic, lembur_1_5, lembur_2, lembur_3, lembur_4 = 0.0, 0.0, 0.0, 0.0, 0.0
                
                result = {
                    'Tanggal': row.get('Tanggal', ''),
                    'Hari': hari or row.get('Hari', ''),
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
                import traceback
                traceback.print_exc()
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
        conn = sqlite3.connect(processor.db_path, timeout=20)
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
    conn = sqlite3.connect(processor.db_path, timeout=20)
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
        conn = sqlite3.connect(processor.db_path, timeout=20)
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
        
        conn = sqlite3.connect(processor.db_path, timeout=20)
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
        
        conn = sqlite3.connect(processor.db_path, timeout=20)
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
    """View user's history of processed files"""
    role = session.get('role')
    user_id = session.get('user_id')
    
    conn = sqlite3.connect(processor.db_path, timeout=20)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    if role == 'admin':
        cursor.execute("SELECT id, username, processed_at, start_date, end_date, original_filename, file_path, record_count, employee_name FROM history_files ORDER BY processed_at DESC")
    else:
        cursor.execute("SELECT id, username, processed_at, start_date, end_date, original_filename, file_path, record_count, employee_name FROM history_files WHERE user_id = ? ORDER BY processed_at DESC", (user_id,))
        
    files = cursor.fetchall()
    conn.close()
    
    return render_template('history.html', files=files, is_admin=(role == 'admin'))

@app.route('/history/<int:file_id>')
@login_required
def history_detail(file_id):
    """View details of a specific history file"""
    role = session.get('role')
    user_id = session.get('user_id')
    
    conn = sqlite3.connect(processor.db_path, timeout=20)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get file info
    if role == 'admin':
        cursor.execute("SELECT id, username, processed_at, start_date, end_date, original_filename, file_path, record_count, employee_name FROM history_files WHERE id = ?", (file_id,))
    else:
        cursor.execute("SELECT id, username, processed_at, start_date, end_date, original_filename, file_path, record_count, employee_name FROM history_files WHERE id = ? AND user_id = ?", (file_id, user_id))
        
    file_info = cursor.fetchone()
    
    if not file_info:
        flash('File history tidak ditemukan atau Anda tidak memiliki akses.', 'error')
        return redirect(url_for('history'))
        
    # Get all records for this file with explicit column order
    cursor.execute('''
        SELECT nama, jam_masuk, jam_keluar, tipe_kode, no_break, kode_angka, kode_tilde,
               basic, lembur_1_5, lembur_2, lembur_3, lembur_4, created_at
        FROM absensi
        WHERE history_file_id = ?
        ORDER BY id ASC
    ''', (file_id,))
    records = cursor.fetchall()
    
    conn.close()
    
    return render_template('history_detail.html', file_info=file_info, records=records)

@app.route('/download_original/<int:file_id>')
@login_required
def download_original_file(file_id):
    """Download the original uploaded file for a history record"""
    role = session.get('role')
    user_id = session.get('user_id')
    
    conn = sqlite3.connect(processor.db_path, timeout=20)
    cursor = conn.cursor()
    
    if role == 'admin':
        cursor.execute("SELECT file_path, original_filename FROM history_files WHERE id = ?", (file_id,))
    else:
        cursor.execute("SELECT file_path, original_filename FROM history_files WHERE id = ? AND user_id = ?", (file_id, user_id))
        
    file_info = cursor.fetchone()
    conn.close()
    
    if not file_info or not os.path.exists(file_info[0]):
        flash('File tidak ditemukan atau Anda tidak memiliki akses.', 'error')
        return redirect(url_for('history'))
        
    return send_file(file_info[0], as_attachment=True, download_name=file_info[1])


@app.route('/history/delete/<int:record_id>', methods=['POST'])
@login_required
def delete_history_record(record_id):
    """Delete a history record"""
    user_id = session.get('user_id')
    role = session.get('role')
    
    conn = sqlite3.connect(processor.db_path, timeout=20)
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
    
    conn = sqlite3.connect(processor.db_path, timeout=20)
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
    """Upload and process CSV/Excel file with auto-detection"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save the original file permanently for audit trail
        original_filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        unique_filename = f"{timestamp}_{original_filename}"
        file_path = os.path.join(app.config['RAW_UPLOAD_FOLDER'], unique_filename)
        
        # We need to save the file content now, so we read it into a BytesIO object
        file_content = file.read()
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        # Rewind the file stream so pandas can read it
        file.stream.seek(0)
        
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
        
        # Validate columns - be flexible with column names
        required_nama = 'Nama' in df.columns
        has_jam_masuk = any(col in df.columns for col in ['Jam_Masuk', 'Jam Masuk'])
        has_jam_keluar = any(col in df.columns for col in ['Jam_Keluar', 'Jam Keluar', 'Jam Pulang'])
        
        if not required_nama:
            return jsonify({'error': 'Missing required column: Nama'}), 400
        
        if not has_jam_masuk or not has_jam_keluar:
            return jsonify({'error': 'Missing time columns. Need Jam Masuk and Jam Keluar/Pulang'}), 400
        
        # Process data with auto-detection
        results = processor.process_data(df, tipe_kode, no_break)
        
        # Compute date range and employee name from results safely
        def parse_date_safe(s):
            from datetime import datetime
            if not s or s == '-' or str(s).strip() == '':
                return None
            for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y"):
                try:
                    return datetime.strptime(str(s).strip(), fmt)
                except Exception:
                    continue
            return None
        dates = [parse_date_safe(row.get('Tanggal')) for row in results]
        dates = [d for d in dates if d is not None]
        start_date_val = min(dates).strftime('%d/%m/%Y') if dates else None
        end_date_val = max(dates).strftime('%d/%m/%Y') if dates else None
        # pick first non-empty employee name
        emp_name = ''
        for row in results:
            nm = row.get('Nama')
            if nm and str(nm).strip() != '':
                emp_name = str(nm).strip()
                break
        
        # Store processed data and file info in session
        session['processed_data'] = results
        session['original_file_info'] = {
            'file_path': file_path,
            'original_filename': original_filename,
            'start_date': start_date_val,
            'end_date': end_date_val,
            'record_count': len(results),
            'employee_name': emp_name
        }
        
        return jsonify({
            'success': True,
            'data': results,
            'count': len(results),
            'message': f'Successfully processed {len(results)} records with auto-detection'
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/update_code', methods=['POST'])
@login_required
def update_code_manual():
    """Update kode with adjustment (no break, lembur) or special status (H/C/A/I/SKI/OFF)"""
    try:
        data = request.json
        row_index = data.get('row_index')
        tipe_kode = data.get('tipe_kode')
        status = data.get('status', 'normal')

        if row_index is None:
            return jsonify({'error': 'Missing row_index'}), 400

        # Handle special status (H = Hari Libur, C = Cuti, A = Alpa, I = Izin, SKI = SK Istirahat, OFF = Tidak Bekerja)
        special_statuses = ['H', 'C', 'A', 'I', 'SKI', 'OFF']
        if status in special_statuses:
            # Map status codes to descriptions
            status_descriptions = {
                'H': 'Hari Libur',
                'C': 'Cuti',
                'A': 'Alpa',
                'I': 'Izin',
                'SKI': 'Surat Keterangan Istirahat',
                'OFF': 'Sedang Tidak Bekerja'
            }

            return jsonify({
                'success': True,
                'kode_angka': status,
                'kode_tilde': status_descriptions.get(status, status),
                'basic': 0.0,
                'lembur_1_5': 0.0,
                'lembur_2': 0.0,
                'lembur_3': 0.0,
                'lembur_4': 0.0
            })
        
        # Normal status: get adjusted code
        new_kode_angka = data.get('kode_angka')
        no_break = data.get('no_break', 0)
        pengurangan = data.get('pengurangan', 0)
        lembur = data.get('lembur', 0)

        if new_kode_angka is None:
            return jsonify({'error': 'Missing kode_angka'}), 400
        
        # Get master values for the new code
        basic, lembur_1_5, lembur_2, lembur_3, lembur_4 = processor.get_master_values(new_kode_angka, tipe_kode)
        
        # Get kode_tilde from master table
        conn = sqlite3.connect(processor.db_path, timeout=20)
        cursor = conn.cursor()
        
        if tipe_kode == "NP":
            cursor.execute("SELECT kode_tilde FROM master_np WHERE kode_angka = ?", (new_kode_angka,))
        elif tipe_kode == "NJP":
            cursor.execute("SELECT kode_tilde FROM master_njp WHERE kode_angka = ?", (new_kode_angka,))
        elif tipe_kode == "LP":
            cursor.execute("SELECT kode_tilde FROM master_lp WHERE kode_angka = ?", (new_kode_angka,))
        else:
            conn.close()
            return jsonify({'error': 'Invalid tipe_kode'}), 400
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return jsonify({'error': 'Kode angka not found in master table'}), 404
        
        kode_tilde = result[0]
        
        return jsonify({
            'success': True,
            'kode_angka': new_kode_angka,
            'kode_tilde': kode_tilde,
            'basic': basic,
            'lembur_1_5': lembur_1_5,
            'lembur_2': lembur_2,
            'lembur_3': lembur_3,
            'lembur_4': lembur_4,
            'no_break': no_break,
            'pengurangan': pengurangan,
            'lembur': lembur
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_available_codes', methods=['GET'])
@login_required
def get_available_codes():
    """Get all available codes for a specific shift type"""
    try:
        tipe_kode = request.args.get('tipe_kode', 'NP')
        
        conn = sqlite3.connect(processor.db_path, timeout=20)
        cursor = conn.cursor()
        
        if tipe_kode == "NP":
            cursor.execute("SELECT kode_angka, kode_tilde FROM master_np ORDER BY kode_angka")
        elif tipe_kode == "NJP":
            cursor.execute("SELECT kode_angka, kode_tilde FROM master_njp ORDER BY kode_angka")
        elif tipe_kode == "LP":
            cursor.execute("SELECT kode_angka, kode_tilde FROM master_lp ORDER BY kode_angka")
        else:
            conn.close()
            return jsonify({'error': 'Invalid tipe_kode'}), 400
        
        codes = cursor.fetchall()
        conn.close()
        
        result = [{'kode_angka': code[0], 'kode_tilde': code[1]} for code in codes]
        
        return jsonify({
            'success': True,
            'codes': result
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/save', methods=['POST'])
@login_required
def save_to_database():
    """Save data to database and create a history file record"""
    try:
        data = request.json.get('data', [])
        if not data:
            return jsonify({'error': 'No data to save'}), 400

        # Get file info from session
        file_info = session.get('original_file_info')
        if not file_info:
            return jsonify({'error': 'File information not found in session. Please re-upload the file.'}), 400
            
        conn = sqlite3.connect(processor.db_path, timeout=20)
        cursor = conn.cursor()
        
        # Get user info from session
        user_id = session.get('user_id')
        username = session.get('username')
        
        # 1. Create a record in history_files
        cursor.execute('''
            INSERT INTO history_files (user_id, username, start_date, end_date, original_filename, file_path, record_count, employee_name)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            username,
            file_info['start_date'],
            file_info['end_date'],
            file_info['original_filename'],
            file_info['file_path'],
            file_info['record_count'],
            file_info.get('employee_name','')
        ))
        history_file_id = cursor.lastrowid
        
        # 2. Insert new data into absensi table with the history_file_id
        for row in data:
            cursor.execute('''
                INSERT INTO absensi (history_file_id, user_id, username, nama, jam_masuk, jam_keluar, tipe_kode, no_break,
                                   kode_angka, kode_tilde, basic, lembur_1_5, lembur_2, lembur_3, lembur_4)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                history_file_id,
                user_id, 
                username, 
                row['Nama'], 
                row.get('Jam Masuk', ''), 
                row.get('Jam Keluar', ''), 
                row['Tipe Kode'],
                row.get('No Break', 0), 
                row.get('Kode Angka', ''), 
                row.get('Kode Tilde', ''),
                row.get('Basic', 0.0), 
                row.get('Lembur 1.5', 0.0), 
                row.get('Lembur 2', 0.0), 
                row.get('Lembur 3', 0.0), 
                row.get('Lembur 4', 0.0)
            ))
        
        conn.commit()
        conn.close()
        
        # Clear session data after saving
        session.pop('processed_data', None)
        session.pop('original_file_info', None)

        return jsonify({
            'success': True,
            'message': f'{len(data)} rows from {file_info["original_filename"]} saved to database.'
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/export', methods=['POST'])
@login_required
def export_to_excel():
    """Export data to Excel with proper column order"""
    try:
        data = request.json.get('data', [])

        if not data:
            return jsonify({'error': 'No data to export'}), 400

        # Create DataFrame with the requested column order
        column_order = [
            'Nama', 'Tanggal', 'Hari', 'Jam Masuk', 'Jam Keluar',
            'Kode Angka', 'Kode Tilde', 'Tipe Kode',
            'Basic', 'Lembur 1.5', 'Lembur 2', 'Lembur 3', 'Lembur 4',
            'No Break', 'Pengurangan', 'Lembur'
        ]

        # Create DataFrame with column order (only include columns that exist in data)
        df_data = {}
        for col in column_order:
            if col in data[0] if data else True:
                df_data[col] = [row.get(col, '') for row in data]

        df = pd.DataFrame(df_data)

        # Create Excel file with styling
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Data Absensi"

        # Define column widths
        column_widths = {
            'A': 20,  # Nama
            'B': 12,  # Tanggal
            'C': 10,  # Hari
            'D': 12,  # Jam Masuk
            'E': 12,  # Jam Keluar
            'F': 12,  # Kode Angka
            'G': 15,  # Kode Tilde
            'H': 12,  # Tipe Kode
            'I': 10,  # Basic
            'J': 12,  # Lembur 1.5
            'K': 10,  # Lembur 2
            'L': 10,  # Lembur 3
            'M': 10,  # Lembur 4
            'N': 15,  # No Break
            'O': 15,  # Pengurangan
            'P': 10   # Lembur
        }

        # Set column widths
        for col, width in column_widths.items():
            if col <= 'P':  # Only set width for columns that exist
                ws.column_dimensions[col].width = width

        # Add headers with styling
        headers = column_order[:len([col for col in column_order if col in df.columns])]

        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")

        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center')

        # Add data rows
        for row_num, (_, row) in enumerate(df.iterrows(), 2):
            for col_num, col_name in enumerate(df.columns, 1):
                value = row[col_name]
                # Handle empty values
                if pd.isna(value) or value == '':
                    value = ''
                elif isinstance(value, (int, float)):
                    value = value  # Keep numeric values as is
                else:
                    value = str(value)

                cell = ws.cell(row=row_num, column=col_num, value=value)
                cell.alignment = Alignment(horizontal='center', vertical='center')

        # Auto-adjust row height for better readability
        for row in ws.iter_rows():
            ws.row_dimensions[row[0].row].height = 18

        # Save to BytesIO
        excel_buffer = BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)

        return send_file(
            excel_buffer,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'absensi_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/template')
@login_required
def download_template():
    """Download XLSX template with Tanggal and Hari (auto-filled based on date range)"""
    try:
        # Get date range from query parameters
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')

        # Generate dates
        tanggal_list = []
        hari_list = []

        if start_date_str and end_date_str:
            # Parse dates
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d')

            # Generate all dates in range
            current_date = start_date
            day_map = {
                'Monday': 'Senin',
                'Tuesday': 'Selasa',
                'Wednesday': 'Rabu',
                'Thursday': 'Kamis',
                'Friday': 'Jum\'at',
                'Saturday': 'Sabtu',
                'Sunday': 'Minggu'
            }

            while current_date <= end_date:
                tanggal_list.append(current_date.strftime('%d/%m/%Y'))
                hari_indo = day_map.get(current_date.strftime('%A'), 'Senin')
                hari_list.append(hari_indo)
                current_date += timedelta(days=1)
        else:
            # Default: 4 sample rows
            tanggal_list = ['01/01/2025', '02/01/2025', '03/01/2025', '04/01/2025']
            hari_list = ['Rabu', 'Kamis', 'Jum\'at', 'Sabtu']

        # Create template data with basic columns only
        num_rows = len(tanggal_list)
        template_data = {
            'Tanggal': tanggal_list,
            'Hari': hari_list,
            'Nama': [''] * num_rows,
            'Jam Masuk': [''] * num_rows,
            'Jam Pulang': [''] * num_rows
        }

        # Create DataFrame
        df = pd.DataFrame(template_data)

        # Create Excel file with styling
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Template Absensi"

        # Define column widths for template (5 columns)
        column_widths = {
            'A': 12,  # Tanggal
            'B': 10,  # Hari
            'C': 20,  # Nama
            'D': 12,  # Jam Masuk
            'E': 12   # Jam Pulang
        }

        # Set column widths
        for col, width in column_widths.items():
            ws.column_dimensions[col].width = width

        # Add headers with styling (only 5 columns for template)
        headers = ['Tanggal', 'Hari', 'Nama', 'Jam Masuk', 'Jam Pulang']

        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")

        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center')

        # Add data rows
        for row_num, (_, row) in enumerate(df.iterrows(), 2):
            for col_num, col_name in enumerate(df.columns, 1):
                cell = ws.cell(row=row_num, column=col_num, value=row[col_name])
                cell.alignment = Alignment(horizontal='center', vertical='center')

        # Auto-adjust row height for better readability
        for row in ws.iter_rows():
            ws.row_dimensions[row[0].row].height = 18

        # Save to BytesIO
        excel_buffer = BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)

        return send_file(
            excel_buffer,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='template_absensi.xlsx'
        )

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.template_filter('utc7')
def utc7(value):
    try:
        if not value:
            return ''
        dt = None
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S.%f"):
            try:
                dt = datetime.strptime(str(value), fmt)
                break
            except Exception:
                continue
        if not dt:
            return str(value)
        return (dt + timedelta(hours=7)).strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        return str(value)

@app.route('/history/delete_file/<int:file_id>', methods=['POST'])
@login_required
def delete_history_file(file_id):
    """Delete a history file and all linked absensi rows"""
    role = session.get('role')
    user_id = session.get('user_id')

    conn = sqlite3.connect(processor.db_path, timeout=20)
    cursor = conn.cursor()

    # verify permission
    if role == 'admin':
        cursor.execute("SELECT id FROM history_files WHERE id = ?", (file_id,))
    else:
        cursor.execute("SELECT id FROM history_files WHERE id = ? AND user_id = ?", (file_id, user_id))
    row = cursor.fetchone()
    if not row:
        conn.close()
        flash('History tidak ditemukan atau akses ditolak.', 'error')
        return redirect(url_for('history'))

    cursor.execute("DELETE FROM absensi WHERE history_file_id = ?", (file_id,))
    cursor.execute("DELETE FROM history_files WHERE id = ?", (file_id,))
    conn.commit()
    conn.close()

    flash('History file berhasil dihapus.', 'success')
    return redirect(url_for('history'))


if __name__ == '__main__':
    print("Starting Aplikasi Absensi Web Server...")
    print("Open browser: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)

