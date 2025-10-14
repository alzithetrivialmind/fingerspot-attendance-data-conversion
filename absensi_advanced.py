import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import os
import json
import calendar

class AplikasiAbsensiAdvanced:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Absensi Advanced - Sistem Kode Jam Kerja")
        self.root.geometry("1400x800")
        
        # Setup database
        self.setup_database()
        
        # Initialize master tables
        self.setup_master_tables()
        
        # Data storage
        self.data_absensi = []
        self.current_file = None
        
        # Create GUI
        self.create_widgets()
        
    def setup_database(self):
        """Setup SQLite database"""
        self.db_path = "absensi_advanced.db"
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        
        # Create tables
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS absensi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT,
                jam_masuk TEXT,
                jam_keluar TEXT,
                tipe_kode TEXT,
                no_break BOOLEAN,
                jam_efektif REAL,
                jam_setara REAL,
                kode_angka INTEGER,
                kode_tilde TEXT,
                basic REAL,
                lembur_1_5 REAL,
                lembur_2 REAL,
                lembur_3 REAL,
                lembur_4 REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create master tables
        self.cursor.execute('''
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
        
        self.cursor.execute('''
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
        
        self.cursor.execute('''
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
        
        self.conn.commit()
    
    def setup_master_tables(self):
        """Setup master tables with predefined data"""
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
        self.cursor.executemany('''
            INSERT OR REPLACE INTO master_np 
            (kode_angka, kode_tilde, jam_efektif, basic, lembur_1_5, lembur_2, lembur_3, lembur_4)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', np_data)
        
        self.cursor.executemany('''
            INSERT OR REPLACE INTO master_njp 
            (kode_angka, kode_tilde, jam_efektif, basic, lembur_1_5, lembur_2, lembur_3, lembur_4)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', njp_data)
        
        self.cursor.executemany('''
            INSERT OR REPLACE INTO master_lp 
            (kode_angka, kode_tilde, jam_efektif, basic, lembur_2, lembur_3, lembur_4)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', lp_data)
        
        self.conn.commit()
    
    def create_widgets(self):
        """Create GUI widgets"""
        # Configure main window
        self.root.title("Aplikasi Absensi Palma Progress Shipyard - Versi Beta 01: Karyawan Basic")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Main frame with padding
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # Title with better styling
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, columnspan=3, pady=(0, 20), sticky=(tk.W, tk.E))
        title_frame.columnconfigure(0, weight=1)
        
        title_label = ttk.Label(title_frame, 
                               text="Aplikasi Absensi Palma Progress Shipyard", 
                               font=("Segoe UI", 20, "bold"),
                               foreground="#2c3e50")
        title_label.grid(row=0, column=0, pady=(0, 5))
        
        subtitle_label = ttk.Label(title_frame, 
                                  text="Versi Beta 01: Karyawan Basic", 
                                  font=("Segoe UI", 12),
                                  foreground="#7f8c8d")
        subtitle_label.grid(row=1, column=0)
        
        # File selection frame with better styling
        file_frame = ttk.LabelFrame(main_frame, text="📁 Import Data", padding="12")
        file_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="File CSV/Excel:", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.file_path_var = tk.StringVar()
        self.file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, width=60, font=("Segoe UI", 9))
        self.file_entry.grid(row=0, column=1, padx=(0, 15), sticky=(tk.W, tk.E))
        
        # Buttons with better styling and larger size
        button_style = ttk.Style()
        button_style.configure('Action.TButton', font=('Segoe UI', 9, 'bold'), padding=(12, 6))
        
        ttk.Button(file_frame, text="📂 Browse", command=self.browse_file, style='Action.TButton').grid(row=0, column=2, padx=(0, 10))
        ttk.Button(file_frame, text="📥 Load Data", command=self.load_data, style='Action.TButton').grid(row=0, column=3, padx=(0, 10))
        ttk.Button(file_frame, text="📋 Export Template", command=self.export_template, style='Action.TButton').grid(row=0, column=4)
        
        # Settings frame with better layout
        settings_frame = ttk.LabelFrame(main_frame, text="⚙️ Pengaturan", padding="12")
        settings_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Left side - Tipe Kode
        tipe_frame = ttk.Frame(settings_frame)
        tipe_frame.grid(row=0, column=0, padx=(0, 30))
        
        ttk.Label(tipe_frame, text="Tipe Kode Default:", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.tipe_kode_var = tk.StringVar(value="NP")
        tipe_combo = ttk.Combobox(tipe_frame, textvariable=self.tipe_kode_var, 
                                 values=["NP", "NJP", "LP"], state="readonly", 
                                 width=12, font=("Segoe UI", 10))
        tipe_combo.grid(row=1, column=0, sticky=tk.W)
        tipe_combo.bind('<<ComboboxSelected>>', self.on_tipe_kode_change)
        
        # Right side - No Break Options
        self.no_break_frame = ttk.LabelFrame(settings_frame, text="⏰ No Break Options", padding="8")
        self.no_break_frame.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # No Break variables
        self.no_break_1jam_var = tk.BooleanVar(value=False)
        self.no_break_2jam_var = tk.BooleanVar(value=False)
        
        # Create no break checkboxes (will be updated based on tipe kode)
        self.no_break_1jam_cb = ttk.Checkbutton(self.no_break_frame, text="No Break 1 jam", 
                                               variable=self.no_break_1jam_var)
        self.no_break_2jam_cb = ttk.Checkbutton(self.no_break_frame, text="No Break 2 jam", 
                                               variable=self.no_break_2jam_var)
        
        # Initialize no break options
        self.update_no_break_options()
        
        # Status frame with better styling
        status_frame = ttk.LabelFrame(main_frame, text="📊 Status", padding="10")
        status_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.status_var = tk.StringVar(value="Silakan pilih file data absensi")
        status_label = ttk.Label(status_frame, textvariable=self.status_var, 
                                font=("Segoe UI", 10), foreground="#27ae60")
        status_label.grid(row=0, column=0, sticky=tk.W)
        
        # Data table frame with better styling
        table_frame = ttk.LabelFrame(main_frame, text="📋 Data Absensi", padding="10")
        table_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        
        # Create Treeview with better styling
        columns = ('Tanggal', 'Hari', 'Nama', 'Jam Masuk', 'Jam Keluar', 'Tipe Kode', 'No Break', 'Kode Angka', 'Kode Tilde')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=12)
        
        # Configure treeview style
        tree_style = ttk.Style()
        tree_style.configure("Treeview", font=("Segoe UI", 9), rowheight=25)
        tree_style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        
        # Define headings with better formatting
        for col in columns:
            self.tree.heading(col, text=col)
            # Adjust column widths based on content
            if col in ['Tanggal', 'Hari']:
                self.tree.column(col, width=100, minwidth=80)
            elif col in ['Nama']:
                self.tree.column(col, width=120, minwidth=100)
            elif col in ['Jam Masuk', 'Jam Keluar']:
                self.tree.column(col, width=100, minwidth=80)
            elif col in ['Tipe Kode']:
                self.tree.column(col, width=80, minwidth=70)
            elif col in ['No Break']:
                self.tree.column(col, width=80, minwidth=70)
            elif col in ['Kode Angka']:
                self.tree.column(col, width=90, minwidth=80)
            elif col in ['Kode Tilde']:
                self.tree.column(col, width=100, minwidth=90)
        
        # Scrollbars with better styling
        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout for treeview
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Bind double-click event for editing
        self.tree.bind('<Double-1>', self.on_double_click)
        
        # Buttons frame with better layout and larger buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=(10, 0))
        
        # Configure button style for action buttons
        action_button_style = ttk.Style()
        action_button_style.configure('Action.TButton', font=('Segoe UI', 10, 'bold'), padding=(15, 8))
        
        # Action buttons with icons and better spacing
        ttk.Button(button_frame, text="🔄 Proses Otomatis", command=self.process_automatically, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="💾 Simpan ke Database", command=self.save_to_database, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="📤 Export ke CSV", command=self.export_to_csv, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="🗑️ Clear Data", command=self.clear_data, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="❌ Keluar", command=self.root.quit, 
                  style='Action.TButton').pack(side=tk.LEFT)
        
        # Credit frame at the bottom
        credit_frame = ttk.Frame(main_frame)
        credit_frame.grid(row=6, column=0, columnspan=3, pady=(15, 0))
        credit_frame.columnconfigure(0, weight=1)
        
        credit_label = ttk.Label(credit_frame, text="Made By Alzi", 
                                font=("Segoe UI", 10, "italic"), 
                                foreground="#95a5a6")
        credit_label.grid(row=0, column=0)
    
    def browse_file(self):
        """Browse for CSV or Excel file"""
        filetypes = [
            ('CSV files', '*.csv'),
            ('Excel files', '*.xlsx *.xls'),
            ('All files', '*.*')
        ]
        filename = filedialog.askopenfilename(
            title="Pilih file data absensi",
            filetypes=filetypes
        )
        if filename:
            self.file_path_var.set(filename)
            self.current_file = filename
    
    def export_template(self):
        """Export template CSV file"""
        try:
            filename = filedialog.asksaveasfilename(
                title="Simpan template CSV",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if filename:
                template_data = {
                    'Tanggal': ['2023-01-01', '2023-01-02', '2023-01-03'],
                    'Hari': ['Senin', 'Selasa', 'Rabu'],
                    'Nama': ['ALZI', 'ALZI', 'ALZI'],
                    'Jam_Masuk': ['07:56:17', '08:01:59', '07:55:05'],
                    'Jam_Keluar': ['17:07:39', '17:05:53', '12:09:03']
                }
                df = pd.DataFrame(template_data)
                df.to_csv(filename, index=False)
                messagebox.showinfo("Sukses", f"Template berhasil disimpan ke: {filename}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mengexport template: {str(e)}")
    
    def get_hari_dan_tipe_kode(self, tanggal):
        """Return hari (Senin, Selasa, ...) dan tipe kode (NP/NJP/LP) berdasarkan tanggal"""
        try:
            if tanggal:
                # Support format DD-MM-YYYY or YYYY-MM-DD
                for fmt in ("%d-%m-%Y", "%Y-%m-%d"):
                    try:
                        dt = datetime.strptime(str(tanggal), fmt)
                        break
                    except Exception:
                        continue
                else:
                    return "", "NP"  # Default
                
                hari = dt.strftime("%A")
                hari_map = {
                    'Monday': 'Senin', 'Tuesday': 'Selasa', 'Wednesday': 'Rabu', 'Thursday': 'Kamis',
                    'Friday': 'Jumat', 'Saturday': 'Sabtu', 'Sunday': 'Minggu'
                }
                hari_indo = hari_map.get(hari, hari)
                
                # Tentukan tipe kode berdasarkan hari
                if hari_indo in ["Senin", "Selasa", "Rabu", "Kamis"]:
                    tipe = "NP"
                elif hari_indo == "Jumat":
                    tipe = "NJP"
                elif hari_indo in ["Sabtu", "Minggu"]:
                    tipe = "LP"
                else:
                    tipe = "NP"  # Default
                
                return hari_indo, tipe
            else:
                return "", "NP"
        except Exception:
            return "", "NP"

    def adjust_jam_masuk(self, jam_masuk, jam_shift="07:00"):
        """Adjust jam masuk: jika masuk sebelum jam shift, dianggap jam shift. Jika setelah jam shift, dibulatkan ke jam berikutnya."""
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
            
            # Jika masuk sebelum atau sama dengan jam shift, dianggap jam shift
            if jm <= js:
                return js.strftime("%H:%M")
            
            # Jika masuk setelah jam shift, dibulatkan ke jam berikutnya
            else:
                jm_bulat = (jm + timedelta(hours=1)).replace(minute=0, second=0)
                return jm_bulat.strftime("%H:%M")
                
        except Exception:
            return jam_masuk

    def adjust_jam_pulang(self, jam_pulang):
        """Adjust jam pulang: bulatkan ke jam terdekat (16:59 = 16:00, 17:00+ = 17:00)"""
        try:
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    jp = datetime.strptime(jam_pulang, fmt)
                    break
                except Exception:
                    continue
            else:
                return jam_pulang
            
            # Bulatkan ke jam terdekat
            if jp.minute >= 30:
                # Jika menit >= 30, bulatkan ke jam berikutnya
                jp_adjusted = (jp + timedelta(hours=1)).replace(minute=0, second=0)
            else:
                # Jika menit < 30, bulatkan ke jam sebelumnya
                jp_adjusted = jp.replace(minute=0, second=0)
            
            return jp_adjusted.strftime("%H:%M")
        except Exception:
            return jam_pulang

    def find_master_code_by_jam_setara(self, jam_masuk, jam_pulang, tipe_kode, no_break=False, jam_shift="07:00"):
        """Find kode angka dan tilde berdasarkan jam pulang yang sudah diadjust, bukan jam setara"""
        try:
            # Adjust jam masuk dan jam pulang
            jam_masuk_adj = self.adjust_jam_masuk(jam_masuk, jam_shift)
            jam_pulang_adj = self.adjust_jam_pulang(jam_pulang)
            
            # Konversi jam pulang ke float untuk perbandingan
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    jp = datetime.strptime(jam_pulang_adj, fmt)
                    jam_pulang_float = jp.hour + jp.minute / 60.0
                    break
                except Exception:
                    continue
            else:
                return None, None
            
            # Tambahkan jam no break ke jam pulang
            if no_break and isinstance(no_break, (int, float)):
                jam_pulang_float += no_break
                print(f"[DEBUG] Jam pulang setelah no break: {jam_pulang_float}")
            
            # Pilih tabel master berdasarkan tipe kode
            if tipe_kode == "NP":
                table = "master_np"
            elif tipe_kode == "NJP":
                table = "master_njp"
            elif tipe_kode == "LP":
                table = "master_lp"
            else:
                return None, None
            
            # Ambil semua kode dari tabel master
            self.cursor.execute(f"SELECT kode_angka, kode_tilde FROM {table} ORDER BY kode_angka")
            rows = self.cursor.fetchall()
            
            # Cari kode dengan jam_tilde terbesar yang tidak melebihi jam_pulang_float
            best = None
            best_val = -999
            
            for kode_angka, kode_tilde in rows:
                try:
                    # Extract jam dari kode_tilde (format: NP~17.00)
                    jam_tilde_str = kode_tilde.split("~")[1]
                    jam_tilde_float = float(jam_tilde_str)
                    
                    # Jika jam pulang >= jam tilde dan ini adalah yang terbesar sejauh ini
                    if jam_pulang_float >= jam_tilde_float and jam_tilde_float > best_val:
                        best = (kode_angka, kode_tilde)
                        best_val = jam_tilde_float
                except Exception:
                    continue
            
            # Fallback: jika tidak ada yang <= jam_pulang_float, ambil kode terdekat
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
            
            if not best:
                print(f"[DEBUG] Tidak ditemukan kode untuk jam_pulang={jam_pulang_float}, tipe={tipe_kode}")
            
            return best if best else (None, None)
            
        except Exception as e:
            print(f"[DEBUG] Error mapping kode by jam pulang: {e}")
            return None, None

    def load_data(self):
        """Load data from CSV/Excel file"""
        if not self.current_file:
            messagebox.showerror("Error", "Silakan pilih file terlebih dahulu!")
            return
        try:
            if self.current_file.endswith('.csv'):
                df = pd.read_csv(self.current_file)
            else:
                df = pd.read_excel(self.current_file)
            # Kolom tanggal opsional
            tanggal_col = None
            for col in df.columns:
                if col.lower() in ["tanggal", "date"]:
                    tanggal_col = col
            required_columns = ['Nama', 'Jam_Masuk', 'Jam_Keluar']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                messagebox.showerror("Error", f"Kolom yang diperlukan tidak ditemukan: {', '.join(missing_columns)}")
                return
            self.clear_treeview()
            self.data_absensi = []
            for idx, row in df.iterrows():
                tanggal = row[tanggal_col] if tanggal_col else None
                hari, tipe_kode = self.get_hari_dan_tipe_kode(tanggal)
                jam_masuk = self.convert_time_format(row['Jam_Masuk'])
                jam_keluar = self.convert_time_format(row['Jam_Keluar'])
                jam_masuk_adj = self.adjust_jam_masuk(jam_masuk)
                jam_keluar_adj = self.adjust_jam_pulang(jam_keluar)
                result = self.find_master_code_by_jam_setara(jam_masuk_adj, jam_keluar_adj, tipe_kode, self.get_no_break_value())
                if result is None:
                    kode_angka, kode_tilde = None, None
                else:
                    kode_angka, kode_tilde = result
                
                # Get additional values from master table
                basic, lembur_1_5, lembur_2, lembur_3, lembur_4 = 0.0, 0.0, 0.0, 0.0, 0.0
                if kode_angka:
                    if tipe_kode == "NP":
                        self.cursor.execute("SELECT basic, lembur_1_5, lembur_2, lembur_3, lembur_4 FROM master_np WHERE kode_angka = ?", (kode_angka,))
                    elif tipe_kode == "NJP":
                        self.cursor.execute("SELECT basic, lembur_1_5, lembur_2, lembur_3, lembur_4 FROM master_njp WHERE kode_angka = ?", (kode_angka,))
                    elif tipe_kode == "LP":
                        self.cursor.execute("SELECT basic, lembur_2, lembur_3, lembur_4 FROM master_lp WHERE kode_angka = ?", (kode_angka,))
                        result = self.cursor.fetchone()
                        if result:
                            basic, lembur_2, lembur_3, lembur_4 = result
                            lembur_1_5 = 0.0
                    else:
                        result = self.cursor.fetchone()
                        if result:
                            basic, lembur_1_5, lembur_2, lembur_3, lembur_4 = result
                
                # Update data
                data_row = {
                    'Tanggal': tanggal,
                    'Hari': hari,
                    'Nama': row['Nama'],
                    'Jam Masuk': jam_masuk,
                    'Jam Keluar': jam_keluar,
                    'Tipe Kode': tipe_kode,
                    'No Break': self.get_no_break_value(),
                    'Jam Efektif': 0.0, # Will be calculated
                    'Jam Setara': 0.0, # Will be calculated
                    'Kode Angka': kode_angka or 0,
                    'Kode Tilde': kode_tilde or '',
                    'Basic': basic or 0.0,
                    'Lembur 1.5': lembur_1_5 or 0.0,
                    'Lembur 2': lembur_2 or 0.0,
                    'Lembur 3': lembur_3 or 0.0,
                    'Lembur 4': lembur_4 or 0.0
                }
                self.data_absensi.append(data_row)
                
                # Insert into treeview
                self.tree.insert('', 'end', values=(
                    data_row['Tanggal'],
                    data_row['Hari'],
                    data_row['Nama'],
                    data_row['Jam Masuk'],
                    data_row['Jam Keluar'],
                    data_row['Tipe Kode'],
                    'Ya' if data_row['No Break'] > 0 else 'Tidak',
                    kode_angka or 0,
                    kode_tilde or ''
                ))
            self.status_var.set(f"Data berhasil dimuat: {len(self.data_absensi)} baris")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal memuat file: {str(e)}")
    
    def convert_time_format(self, time_value):
        """Convert various time formats to HH:MM:SS"""
        try:
            # If it's already a string, try to parse it
            if isinstance(time_value, str):
                # Remove any extra spaces
                time_value = time_value.strip()
                return time_value
            
            # If it's a datetime object (from Excel)
            elif hasattr(time_value, 'strftime'):
                return time_value.strftime("%H:%M:%S")
            
            # If it's a float (Excel time as decimal)
            elif isinstance(time_value, (int, float)):
                # Convert Excel time format (0.0 = 00:00:00, 0.5 = 12:00:00)
                total_seconds = int(time_value * 24 * 3600)
                hours = total_seconds // 3600
                minutes = (total_seconds % 3600) // 60
                seconds = total_seconds % 60
                return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            
            else:
                return str(time_value)
                
        except Exception as e:
            return str(time_value)
    
    def calculate_effective_hours(self, jam_masuk, jam_keluar, tipe_kode, no_break=False):
        """Calculate effective working hours based on break time rules"""
        try:
            # Parse time - support both HH:MM and HH:MM:SS formats
            time_formats = ["%H:%M:%S", "%H:%M"]
            jam_masuk_obj = None
            jam_keluar_obj = None
            
            for fmt in time_formats:
                try:
                    jam_masuk_obj = datetime.strptime(jam_masuk, fmt)
                    break
                except ValueError:
                    continue
            
            for fmt in time_formats:
                try:
                    jam_keluar_obj = datetime.strptime(jam_keluar, fmt)
                    break
                except ValueError:
                    continue
            
            if jam_masuk_obj is None or jam_keluar_obj is None:
                raise ValueError("Invalid time format")
            
            # Handle overnight work (jam keluar < jam masuk)
            if jam_keluar_obj < jam_masuk_obj:
                jam_keluar_obj += timedelta(days=1)
            
            # Calculate total hours
            total_hours = (jam_keluar_obj - jam_masuk_obj).total_seconds() / 3600
            
            # Determine break time based on tipe kode
            break_hours = 0
            if tipe_kode == "NP":
                # NP: 12:00-13:00 (1 jam)
                break_start = datetime.strptime("12:00", "%H:%M")
                break_end = datetime.strptime("13:00", "%H:%M")
                if jam_masuk_obj <= break_start and jam_keluar_obj >= break_end:
                    break_hours = 1.0
            elif tipe_kode == "NJP":
                # NJP: 11:30-13:30 (2 jam)
                break_start = datetime.strptime("11:30", "%H:%M")
                break_end = datetime.strptime("13:30", "%H:%M")
                if jam_masuk_obj <= break_start and jam_keluar_obj >= break_end:
                    break_hours = 2.0
            elif tipe_kode == "LP":
                # LP: 12:00-13:00 (1 jam)
                break_start = datetime.strptime("12:00", "%H:%M")
                break_end = datetime.strptime("13:00", "%H:%M")
                if jam_masuk_obj <= break_start and jam_keluar_obj >= break_end:
                    break_hours = 1.0
            
            # Calculate effective hours
            effective_hours = total_hours - break_hours
            
            # Add 1 hour if no break
            if no_break:
                effective_hours += 1
            
            # Calculate equivalent hours (jam setara)
            setara_hours = 8 + effective_hours
            
            return effective_hours, setara_hours
            
        except Exception as e:
            return 0.0, 0.0
    
    def find_master_code(self, jam_setara, tipe_kode):
        """Find master code based on equivalent hours and type"""
        try:
            if tipe_kode == "NP":
                table = "master_np"
            elif tipe_kode == "NJP":
                table = "master_njp"
            elif tipe_kode == "LP":
                table = "master_lp"
            else:
                return None, None, None, None, None, None, None
            
            # Find the closest match
            self.cursor.execute(f'''
                SELECT kode_angka, kode_tilde, basic, lembur_1_5, lembur_2, lembur_3, lembur_4
                FROM {table}
                WHERE jam_efektif <= ?
                ORDER BY jam_efektif DESC
                LIMIT 1
            ''', (jam_setara,))
            
            result = self.cursor.fetchone()
            if result:
                return result[0], result[1], result[2], result[3], result[4], result[5], result[6]
            else:
                return None, None, None, None, None, None, None
                
        except Exception as e:
            return None, None, None, None, None, None, None
    
    def process_automatically(self):
        """Process all data automatically"""
        if not self.data_absensi:
            messagebox.showwarning("Peringatan", "Tidak ada data untuk diproses!")
            return
        
        try:
            # Clear treeview
            self.clear_treeview()
            
            # Process each row
            for idx, data_row in enumerate(self.data_absensi):
                # Calculate effective hours
                jam_efektif, jam_setara = self.calculate_effective_hours(
                    data_row['Jam Masuk'], 
                    data_row['Jam Keluar'], 
                    data_row['Tipe Kode'], 
                    data_row['No Break']
                )
                
                # Find master code by jam pulang (adjusted)
                result = self.find_master_code_by_jam_setara(data_row['Jam Masuk'], data_row['Jam Keluar'], data_row['Tipe Kode'], data_row['No Break'])
                if result is None:
                    kode_angka, kode_tilde = None, None
                else:
                    kode_angka, kode_tilde = result
                
                # Get additional values from master table
                basic, lembur_1_5, lembur_2, lembur_3, lembur_4 = 0.0, 0.0, 0.0, 0.0, 0.0
                if kode_angka:
                    if data_row['Tipe Kode'] == "NP":
                        self.cursor.execute("SELECT basic, lembur_1_5, lembur_2, lembur_3, lembur_4 FROM master_np WHERE kode_angka = ?", (kode_angka,))
                    elif data_row['Tipe Kode'] == "NJP":
                        self.cursor.execute("SELECT basic, lembur_1_5, lembur_2, lembur_3, lembur_4 FROM master_njp WHERE kode_angka = ?", (kode_angka,))
                    elif data_row['Tipe Kode'] == "LP":
                        self.cursor.execute("SELECT basic, lembur_2, lembur_3, lembur_4 FROM master_lp WHERE kode_angka = ?", (kode_angka,))
                        result = self.cursor.fetchone()
                        if result:
                            basic, lembur_2, lembur_3, lembur_4 = result
                            lembur_1_5 = 0.0
                    else:
                        result = self.cursor.fetchone()
                        if result:
                            basic, lembur_1_5, lembur_2, lembur_3, lembur_4 = result
                
                # Update data
                data_row.update({
                    'Jam Efektif': jam_efektif,
                    'Jam Setara': jam_setara,
                    'Kode Angka': kode_angka or 0,
                    'Kode Tilde': kode_tilde or '',
                    'Basic': basic or 0.0,
                    'Lembur 1.5': lembur_1_5 or 0.0,
                    'Lembur 2': lembur_2 or 0.0,
                    'Lembur 3': lembur_3 or 0.0,
                    'Lembur 4': lembur_4 or 0.0
                })
                
                # Insert into treeview
                self.tree.insert('', 'end', values=(
                    data_row['Tanggal'],
                    data_row['Hari'],
                    data_row['Nama'],
                    data_row['Jam Masuk'],
                    data_row['Jam Keluar'],
                    data_row['Tipe Kode'],
                    'Ya' if data_row['No Break'] > 0 else 'Tidak',
                    kode_angka or 0,
                    kode_tilde or ''
                ))
            
            self.status_var.set(f"Data berhasil diproses: {len(self.data_absensi)} baris")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal memproses data: {str(e)}")
    
    def on_double_click(self, event):
        """Handle double-click on treeview item for editing"""
        try:
            item = self.tree.selection()[0]
            column = self.tree.identify_column(event.x)
            
            # Only allow editing specific columns
            editable_columns = ['#4', '#5']  # Tipe Kode and No Break columns
            
            if column in editable_columns:
                self.edit_cell(item, column)
        except IndexError:
            pass
    
    def edit_cell(self, item, column):
        """Edit cell in treeview"""
        # Get current value
        current_values = self.tree.item(item, 'values')
        col_index = int(column[1]) - 1
        
        # Create edit dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Data")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))
        
        if column == '#4':  # Tipe Kode column
            ttk.Label(dialog, text="Edit Tipe Kode:").pack(pady=10)
            var = tk.StringVar(value=current_values[col_index])
            combo = ttk.Combobox(dialog, textvariable=var, values=["NP", "NJP", "LP"], state="readonly")
            combo.pack(pady=10)
            
            def save_tipe_kode():
                tipe_kode = var.get()
                # Update data
                row_index = self.tree.index(item)
                self.data_absensi[row_index]['Tipe Kode'] = tipe_kode
                
                # Update treeview
                new_values = list(current_values)
                new_values[col_index] = tipe_kode
                self.tree.item(item, values=new_values)
                dialog.destroy()
            
            ttk.Button(dialog, text="Simpan", command=save_tipe_kode).pack(pady=10)
            
        elif column == '#5':  # No Break column
            ttk.Label(dialog, text="Edit No Break:").pack(pady=10)
            
            # Get current tipe kode for this row
            row_index = self.tree.index(item)
            current_tipe_kode = self.data_absensi[row_index]['Tipe Kode']
            
            # Create frame for checkboxes
            checkbox_frame = ttk.Frame(dialog)
            checkbox_frame.pack(pady=10)
            
            # Variables for checkboxes
            no_break_1jam_var = tk.BooleanVar(value=False)
            no_break_2jam_var = tk.BooleanVar(value=False)
            
            # Show appropriate checkboxes based on tipe kode
            if current_tipe_kode == "NP":
                ttk.Checkbutton(checkbox_frame, text="No Break 1 jam", 
                               variable=no_break_1jam_var).pack(anchor=tk.W)
            elif current_tipe_kode == "NJP":
                ttk.Checkbutton(checkbox_frame, text="No Break 1 jam", 
                               variable=no_break_1jam_var).pack(anchor=tk.W)
                ttk.Checkbutton(checkbox_frame, text="No Break 2 jam", 
                               variable=no_break_2jam_var).pack(anchor=tk.W)
            else:  # LP
                ttk.Label(checkbox_frame, text="Tidak tersedia untuk LP", 
                         foreground="gray").pack(anchor=tk.W)
            
            def save_no_break():
                # Calculate no break value based on tipe kode
                if current_tipe_kode == "NP":
                    no_break_value = 1 if no_break_1jam_var.get() else 0
                elif current_tipe_kode == "NJP":
                    no_break_1jam = 1 if no_break_1jam_var.get() else 0
                    no_break_2jam = 2 if no_break_2jam_var.get() else 0
                    no_break_value = no_break_1jam + no_break_2jam
                else:  # LP
                    no_break_value = 0
                
                # Update data
                self.data_absensi[row_index]['No Break'] = no_break_value
                
                # Update treeview
                new_values = list(current_values)
                new_values[col_index] = 'Ya' if no_break_value > 0 else 'Tidak'
                self.tree.item(item, values=new_values)
                dialog.destroy()
            
            ttk.Button(dialog, text="Simpan", command=save_no_break).pack(pady=10)
    
    def save_to_database(self):
        """Save data to SQLite database"""
        if not self.data_absensi:
            messagebox.showwarning("Peringatan", "Tidak ada data untuk disimpan!")
            return
        
        try:
            # Clear existing data
            self.cursor.execute("DELETE FROM absensi")
            
            # Insert new data
            for data_row in self.data_absensi:
                self.cursor.execute('''
                    INSERT INTO absensi (nama, jam_masuk, jam_keluar, tipe_kode, no_break, 
                                       jam_efektif, jam_setara, kode_angka, kode_tilde,
                                       basic, lembur_1_5, lembur_2, lembur_3, lembur_4)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    data_row['Nama'], data_row['Jam Masuk'], data_row['Jam Keluar'], data_row['Tipe Kode'],
                    data_row['No Break'], data_row['Jam Efektif'], data_row['Jam Setara'], data_row['Kode Angka'],
                    data_row['Kode Tilde'], data_row['Basic'], data_row['Lembur 1.5'], data_row['Lembur 2'],
                    data_row['Lembur 3'], data_row['Lembur 4']
                ))
            
            self.conn.commit()
            messagebox.showinfo("Sukses", f"Data berhasil disimpan ke database: {len(self.data_absensi)} baris")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menyimpan ke database: {str(e)}")
    
    def export_to_csv(self):
        """Export data to CSV file"""
        if not self.data_absensi:
            messagebox.showwarning("Peringatan", "Tidak ada data untuk diexport!")
            return
        
        try:
            filename = filedialog.asksaveasfilename(
                title="Simpan file CSV",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if filename:
                # Prepare export data
                export_data = []
                for data_row in self.data_absensi:
                    export_data.append({
                        'Tanggal': data_row['Tanggal'],
                        'Hari': data_row['Hari'],
                        'Nama': data_row['Nama'],
                        'Jam Masuk': data_row['Jam Masuk'],
                        'Jam Keluar': data_row['Jam Keluar'],
                        'Tipe Kode': data_row['Tipe Kode'],
                        'No Break': f"{data_row['No Break']} jam" if data_row['No Break'] > 0 else 'Tidak',
                        'Jam Efektif': f"{data_row['Jam Efektif']:.2f}",
                        'Jam Setara': f"{data_row['Jam Setara']:.2f}",
                        'Kode Angka': data_row['Kode Angka'],
                        'Kode Tilde': data_row['Kode Tilde'],
                        'Basic': f"{data_row['Basic']:.2f}",
                        'Lembur 1.5': f"{data_row['Lembur 1.5']:.2f}",
                        'Lembur 2': f"{data_row['Lembur 2']:.2f}",
                        'Lembur 3': f"{data_row['Lembur 3']:.2f}",
                        'Lembur 4': f"{data_row['Lembur 4']:.2f}"
                    })
                
                df = pd.DataFrame(export_data)
                df.to_csv(filename, index=False)
                messagebox.showinfo("Sukses", f"Data berhasil diexport ke: {filename}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mengexport data: {str(e)}")
    
    def clear_data(self):
        """Clear all data"""
        if messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus semua data?"):
            self.clear_treeview()
            self.data_absensi = []
            self.status_var.set("Data telah dihapus")
    
    def clear_treeview(self):
        """Clear treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)
    
    def update_no_break_options(self):
        """Update no break options based on selected tipe kode"""
        tipe_kode = self.tipe_kode_var.get()
        
        # Clear existing checkboxes
        for widget in self.no_break_frame.winfo_children():
            widget.destroy()
        
        if tipe_kode == "NP":
            # NP: Only No Break 1 jam
            ttk.Checkbutton(self.no_break_frame, text="No Break 1 jam", 
                           variable=self.no_break_1jam_var).pack(anchor=tk.W)
            self.no_break_2jam_var.set(False)  # Reset 2 jam option
            
        elif tipe_kode == "NJP":
            # NJP: Both No Break 1 jam and 2 jam
            ttk.Checkbutton(self.no_break_frame, text="No Break 1 jam", 
                           variable=self.no_break_1jam_var).pack(anchor=tk.W)
            ttk.Checkbutton(self.no_break_frame, text="No Break 2 jam", 
                           variable=self.no_break_2jam_var).pack(anchor=tk.W)
            
        elif tipe_kode == "LP":
            # LP: No no break options
            ttk.Label(self.no_break_frame, text="Tidak tersedia untuk LP", 
                     foreground="gray").pack(anchor=tk.W)
            self.no_break_1jam_var.set(False)  # Reset both options
            self.no_break_2jam_var.set(False)
    
    def on_tipe_kode_change(self, event=None):
        """Handle tipe kode change event"""
        self.update_no_break_options()
    
    def get_no_break_value(self):
        """Get no break value based on current selection"""
        tipe_kode = self.tipe_kode_var.get()
        
        if tipe_kode == "NP":
            # NP: Return 1 if checked, 0 if not
            return 1 if self.no_break_1jam_var.get() else 0
        elif tipe_kode == "NJP":
            # NJP: Return sum of both options
            no_break_1jam = 1 if self.no_break_1jam_var.get() else 0
            no_break_2jam = 2 if self.no_break_2jam_var.get() else 0
            return no_break_1jam + no_break_2jam
        else:  # LP
            return 0

    def __del__(self):
        """Cleanup database connection"""
        if hasattr(self, 'conn'):
            self.conn.close()

def main():
    root = tk.Tk()
    app = AplikasiAbsensiAdvanced(root)
    root.mainloop()

if __name__ == "__main__":
    main() 