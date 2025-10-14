# Aplikasi Absensi Palma Progress Shipyard - Web Version

**Versi Beta 01: Karyawan Basic - Web-Based Application**

Aplikasi web berbasis Flask untuk otomatisasi penentuan kode jam kerja dengan interface modern dan minimalist.

---

## 🌐 Tentang Versi Web

Versi web ini adalah adaptasi dari aplikasi desktop (Tkinter) ke aplikasi web menggunakan Flask. Semua fitur dan logika perhitungan tetap sama, namun dengan interface yang lebih modern dan dapat diakses melalui browser.

### **Keunggulan Versi Web:**
- ✅ **Akses dari Browser**: Tidak perlu install aplikasi desktop
- ✅ **Cross-Platform**: Bisa diakses dari Windows, Mac, Linux, bahkan mobile
- ✅ **UI Modern**: Design minimalist ala Gumroad dengan warna pink aesthetic
- ✅ **Responsive**: Tampilan menyesuaikan dengan ukuran layar
- ✅ **Drag & Drop**: Upload file dengan drag and drop
- ✅ **Real-time Processing**: Proses data langsung di browser
- ✅ **Multi-User Ready**: Bisa dikembangkan untuk multi-user

---

## 🚀 Cara Menjalankan

### **1. Install Dependencies**
```bash
python -m pip install flask pandas openpyxl
```

### **2. Jalankan Server**
```bash
python app.py
```

### **3. Buka Browser**
```
http://localhost:5000
```

Server akan berjalan di port 5000. Aplikasi akan otomatis membuka di browser default Anda.

---

## 📱 Cara Menggunakan

### **1. Upload File**
- Klik area upload atau drag & drop file CSV/Excel
- Format file: CSV, XLSX, XLS (Max 16MB)
- Kolom yang diperlukan: `Nama`, `Jam_Masuk`, `Jam_Keluar`

### **2. Atur Pengaturan**
- **Tipe Kode Default**: Pilih NP, NJP, atau LP
- **No Break Options**: 
  - NP: No Break 1 jam
  - NJP: No Break 1 jam dan/atau 2 jam
  - LP: Tidak tersedia

### **3. Proses Data**
- Klik tombol **"🔄 Proses Data"**
- Aplikasi akan memproses data dan menampilkan hasil dalam tabel

### **4. Simpan atau Export**
- **💾 Simpan ke Database**: Simpan hasil ke SQLite database
- **📤 Export CSV**: Download hasil dalam format CSV
- **📋 Download Template**: Download template CSV kosong

---

## 🎨 Design & UI/UX

### **Color Scheme (Gumroad-inspired)**
- **Primary**: #FF90E8 (Pink) - untuk button utama dan aksen
- **Secondary**: #23A094 (Teal) - untuk elemen sekunder
- **Success**: #27ae60 (Green) - untuk status sukses
- **Background**: #f9fafb (Light Grey) - untuk background
- **Text**: #1a1a1a (Dark) - untuk teks utama

### **Typography**
- **Font**: System fonts (-apple-system, Segoe UI, Roboto)
- **Sizes**: 32px (heading), 20px (subheading), 14-16px (body)
- **Weight**: 400 (regular), 500 (medium), 600 (semibold), 700 (bold)

### **Components**
- **Cards**: White background dengan subtle shadow
- **Buttons**: Rounded corners (8px), hover effects
- **Table**: Striped rows dengan hover state
- **Upload Area**: Dashed border dengan drag & drop support
- **Loading**: Spinner animation dengan overlay

---

## 📁 Struktur Folder

```
Aplikasi Absensi/
├── app.py                       # Flask application (backend)
├── templates/
│   └── index.html              # HTML template (frontend)
├── static/
│   ├── style.css               # CSS styling
│   └── script.js               # JavaScript (interactivity)
├── uploads/                     # Folder untuk file upload (temporary)
├── absensi_advanced.db         # Database SQLite
├── absensi_advanced.py         # Desktop version (Tkinter)
├── requirements.txt            # Python dependencies
└── README_WEB.md              # Dokumentasi web version
```

---

## 🔧 API Endpoints

### **1. GET /**
- **Deskripsi**: Halaman utama aplikasi
- **Return**: HTML page

### **2. POST /api/upload**
- **Deskripsi**: Upload dan proses file CSV/Excel
- **Parameters**:
  - `file`: File CSV/Excel
  - `tipe_kode`: NP/NJP/LP
  - `no_break`: 0-3
- **Return**: JSON dengan data hasil pemrosesan

### **3. POST /api/save**
- **Deskripsi**: Simpan data ke database
- **Body**: JSON array dengan data absensi
- **Return**: JSON dengan status sukses/error

### **4. POST /api/export**
- **Deskripsi**: Export data ke CSV
- **Body**: JSON array dengan data absensi
- **Return**: File CSV untuk download

### **5. GET /api/template**
- **Deskripsi**: Download template CSV
- **Return**: File CSV template

---

## 🔐 Security & Performance

### **Security**
- ✅ File size limit: 16MB
- ✅ File type validation: CSV, XLSX, XLS only
- ✅ Secret key untuk session
- ✅ Input sanitization

### **Performance**
- ✅ Async file upload dengan progress
- ✅ Client-side validation
- ✅ Efficient data processing
- ✅ Minimal database queries

---

## 🌍 Deployment

### **Local Development**
```bash
python app.py
```

### **Production (Gunicorn)**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### **Production (Docker)**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### **Cloud Deployment**
Aplikasi ini bisa di-deploy ke:
- **Heroku**: Gratis untuk hobby projects
- **Railway**: Modern cloud platform
- **PythonAnywhere**: Python-specific hosting
- **DigitalOcean**: VPS dengan kontrol penuh
- **AWS/GCP/Azure**: Enterprise-grade cloud

---

## 📊 Perbandingan Desktop vs Web

| Fitur | Desktop (Tkinter) | Web (Flask) |
|-------|-------------------|-------------|
| **Platform** | Windows only | Cross-platform |
| **Install** | Perlu install Python | Akses via browser |
| **UI/UX** | Native Windows | Modern web design |
| **Multi-user** | Single user | Multi-user ready |
| **Mobile** | ❌ | ✅ (Responsive) |
| **Update** | Manual | Auto (refresh page) |
| **Speed** | Very fast | Fast (network dependent) |
| **Offline** | ✅ | ❌ (Perlu server) |

---

## 🐛 Troubleshooting

### **Error "Address already in use"**
Port 5000 sudah digunakan. Ganti port:
```python
app.run(debug=True, host='0.0.0.0', port=8000)
```

### **Error "Module not found"**
Install dependencies:
```bash
python -m pip install flask pandas openpyxl
```

### **File upload gagal**
- Cek ukuran file (max 16MB)
- Cek format file (CSV, XLSX, XLS)
- Cek kolom yang diperlukan: Nama, Jam_Masuk, Jam_Keluar

### **Data tidak muncul**
- Refresh page (F5)
- Clear browser cache
- Cek console browser (F12) untuk error

---

## 🚀 Pengembangan Selanjutnya

### **Fitur yang Bisa Ditambahkan:**
- [ ] User authentication & authorization
- [ ] Role-based access control (Admin, User, Viewer)
- [ ] History & audit log
- [ ] Dashboard dengan grafik & statistik
- [ ] Export ke Excel dengan formatting
- [ ] Import dari multiple files sekaligus
- [ ] Real-time collaboration
- [ ] Email notification
- [ ] API untuk integrasi dengan sistem lain
- [ ] Dark mode toggle
- [ ] Multi-language support
- [ ] Advanced filtering & search
- [ ] Bulk edit data
- [ ] Backup & restore database
- [ ] Mobile app (React Native/Flutter)

---

## 💡 Tips & Tricks

### **Untuk Developer:**
1. Gunakan `debug=True` saat development untuk auto-reload
2. Gunakan browser DevTools (F12) untuk debugging
3. Cek Network tab untuk melihat API calls
4. Gunakan `print()` di backend untuk debugging

### **Untuk User:**
1. Gunakan template CSV untuk format yang benar
2. Pastikan jam dalam format HH:MM:SS atau HH:MM
3. Simpan ke database secara berkala
4. Export hasil sebelum close browser

---

## 📞 Support

**Made By Alzi**

Untuk pertanyaan, bug report, atau feature request:
- Desktop Version: `absensi_advanced.py`
- Web Version: `app.py`
- Documentation: `README.md` & `README_WEB.md`

---

## 📄 Lisensi

Aplikasi ini dibuat untuk **Palma Progress Shipyard** - Internal Use Only

---

**Aplikasi web siap digunakan! Akses di http://localhost:5000** 🎉

