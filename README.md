# Aplikasi Absensi Palma Progress Shipyard (Web-Based)

Aplikasi web berbasis Flask untuk otomatisasi penentuan kode jam kerja (NP/NJP/LP) dengan antarmuka modern, fitur edit manual, dan penyimpanan ke SQLite. Versi ini adalah port dari aplikasi desktop (Tkinter) ke web.

---

## ✨ Fitur Utama
- ✅ Upload CSV/XLSX/XLS (drag & drop)
- ✅ Auto-detection tipe shift (NP/NJP/LP) dari tanggal/hari
- ✅ Auto-generate Kode Angka & Kode Tilde dari jam pulang (logika built-in)
- ✅ Edit manual per baris: Status Khusus (H/C/A/I/SKI/OFF), No Break, Lembur (slider)
- ✅ Simpan ke database SQLite + History File (audit trail + unduh file asli)
- ✅ Export hasil ke CSV/Excel
- ✅ Login, peran admin (kelola user) & user
- ✅ UI modern, responsif

---

## 📦 Struktur Proyek (Web)
```
Aplikasi Absensi/
├── app.py                 # Aplikasi Flask (backend)
├── templates/             # HTML (Jinja)
├── static/                # CSS & JS
├── requirements.txt       # Dependensi Python
├── uploads/raw_files/     # Arsip file asli yang diunggah (audit)
├── absensi_advanced.db    # SQLite DB (dibuat otomatis)
└── README.md              # Dokumen ini
```

---

## 🖥️ Instalasi Lokal (On-Premise)
### 1) Prasyarat
- OS: Windows Server / Linux
- Python 3.10+ (disarankan 3.11)
- Port 5000 terbuka (atau sesuaikan)

### 2) Siapkan environment
```bash
# Masuk ke folder proyek
cd "Aplikasi Absensi"

# (Opsional) Buat virtualenv
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/macOS

# Install dependensi
python -m pip install -r requirements.txt
```

### 3) Jalankan server (development)
```bash
python app.py
```
Buka `http://localhost:5000`.

### 4) Jalankan sebagai service/production
Opsi 1 – Gunicorn (Linux):
```bash
pip install gunicorn
# Jalankan 4 worker pada port 5000
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Opsi 2 – Windows Service (NSSM/AlwaysUp) atau Task Scheduler:
- Target command: `python app.py`
- Start in: folder proyek
- Pastikan service berjalan dengan user yang memiliki akses ke folder proyek

Opsi 3 – Docker (opsional):
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### 5) Reverse Proxy (opsional)
Letakkan di belakang Nginx/Apache untuk HTTPS & domain internal:
- Proxy ke `http://127.0.0.1:5000`
- Aktifkan buffering & header X-Forwarded-* sesuai best practice

---

## 🔐 Keamanan
- Validasi ukuran & tipe file upload (maks 16MB)
- Folder `uploads/raw_files/` menyimpan arsip file asli (audit trail)
- Session secret key (ganti di `app.py` sebelum production)
- Mode database SQLite WAL + busy timeout untuk menghindari “database is locked”

---

## 🧠 Cara Pakai Singkat
1. Login (admin/user) → Upload CSV/XLSX/XLS
2. Periksa hasil auto-detection → Edit bila perlu (status khusus, no break, lembur)
3. Simpan ke database → Masuk ke menu History File (lihat detail/unduh file asli)
4. Export hasil ke CSV/Excel bila diperlukan

---

## 🔧 Tips Data Input
- Kolom minimal: `Nama`, `Jam_Masuk`/`Jam Masuk`, `Jam_Keluar`/`Jam Keluar`/`Jam Pulang`
- Dianjurkan menambahkan `Tanggal` & `Hari` untuk deteksi tipe shift otomatis
- Format waktu: HH:MM:SS atau HH:MM

---

## 🗂️ History File (Audit Trail)
- Setiap “Simpan ke Database” membuat satu entri file di halaman History
- Menyimpan: nama operator, rentang tanggal, waktu proses (UTC+7), jumlah record
- Tombol: Detail (lihat seluruh baris), Download (file mentah asli), Hapus (hapus file + data terkait)

---

## 🚀 Roadmap (Singkat)
- Role detail per user, multi-project
- Dashboard statistik
- Notifikasi & integrasi sistem absensi
- Backup & restore database

---

## 📞 Support
- Aplikasi: `app.py`
- Issues/feature request: buat issue di repository GitHub

Lisensi: Internal Use Only – Palma Progress Shipyard
