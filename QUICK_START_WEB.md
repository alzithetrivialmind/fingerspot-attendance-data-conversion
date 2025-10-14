# 🚀 Quick Start - Aplikasi Absensi Web

## Langkah Cepat (5 Menit)

### 1️⃣ Install Dependencies
```bash
python -m pip install flask pandas openpyxl
```

### 2️⃣ Jalankan Server
```bash
python app.py
```

### 3️⃣ Buka Browser
```
http://localhost:5000
```

### 4️⃣ Upload & Proses
1. Klik "Download Template" untuk mendapatkan format CSV
2. Isi data karyawan (Nama, Jam_Masuk, Jam_Keluar)
3. Upload file CSV/Excel
4. Pilih Tipe Kode (NP/NJP/LP) dan No Break
5. Klik "Proses Data"
6. Simpan ke Database atau Export CSV

---

## 📸 Screenshot Fitur

### Upload Area
- Drag & drop file atau klik untuk browse
- Support CSV, XLSX, XLS (max 16MB)
- Validasi otomatis format file

### Pengaturan
- Tipe Kode: NP (Senin-Kamis), NJP (Jumat), LP (Weekend)
- No Break: Dinamis berdasarkan tipe kode
  - NP: 0 atau 1 jam
  - NJP: 0, 1, 2, atau 3 jam
  - LP: Tidak tersedia

### Hasil
- Tabel interaktif dengan semua data
- Kode Angka & Kode Tilde otomatis
- Nilai Basic & Lembur (1.5x, 2x, 3x, 4x)
- Export ke CSV atau Simpan ke Database

---

## 🎨 Design Highlights

### Warna (Gumroad-inspired)
- **Pink (#FF90E8)**: Button utama, aksen
- **Teal (#23A094)**: Elemen sekunder
- **Green (#27ae60)**: Status sukses
- **Grey (#f9fafb)**: Background

### Typography
- **Font**: System fonts (Segoe UI, Roboto)
- **Clean & Readable**: 14-16px body text
- **Bold Headings**: 20-32px

### Interactions
- **Hover Effects**: Semua button & links
- **Smooth Animations**: Fade in, slide up
- **Loading States**: Spinner overlay
- **Drag & Drop**: Upload file

---

## ⚡ Tips Cepat

### Format Data
```csv
Nama,Jam_Masuk,Jam_Keluar
ALZI,07:56:17,17:07:39
BUDI,08:01:59,17:05:53
SARI,07:55:05,12:09:03
```

### Keyboard Shortcuts
- `Ctrl + Click` file area: Browse file
- `F5`: Refresh page
- `F12`: Open DevTools (debugging)

### Best Practices
1. Gunakan template CSV untuk format yang benar
2. Simpan ke database secara berkala
3. Export hasil sebelum close browser
4. Cek status message untuk error

---

## 🐛 Troubleshooting Cepat

### Port sudah digunakan?
Ganti port di `app.py`:
```python
app.run(debug=True, port=8000)
```

### File upload gagal?
- Cek ukuran (max 16MB)
- Cek format (CSV, XLSX, XLS)
- Cek kolom: Nama, Jam_Masuk, Jam_Keluar

### Data tidak muncul?
- Refresh page (F5)
- Cek browser console (F12)
- Cek format jam (HH:MM:SS atau HH:MM)

---

## 📱 Akses dari Device Lain

### Dari Komputer Lain (Same Network)
1. Cek IP address komputer server:
   ```bash
   ipconfig  # Windows
   ifconfig  # Mac/Linux
   ```
2. Akses dari browser device lain:
   ```
   http://[IP_ADDRESS]:5000
   ```
   Contoh: `http://192.168.1.100:5000`

### Dari HP/Tablet
- Connect ke WiFi yang sama
- Buka browser
- Masukkan `http://[IP_ADDRESS]:5000`
- Interface responsive, cocok untuk mobile

---

## 🎯 Perbedaan Desktop vs Web

| | Desktop | Web |
|---|---------|-----|
| **Install** | Perlu Python | Cukup browser |
| **Platform** | Windows | Semua OS |
| **Mobile** | ❌ | ✅ |
| **Multi-user** | ❌ | ✅ |
| **UI** | Native | Modern web |
| **Speed** | Sangat cepat | Cepat |
| **Offline** | ✅ | ❌ |

---

## 🚀 Next Steps

1. ✅ **Coba aplikasi**: Upload file dan proses data
2. ✅ **Simpan hasil**: Ke database atau export CSV
3. ✅ **Baca dokumentasi**: `README_WEB.md` untuk detail lengkap
4. ✅ **Customize**: Edit `style.css` untuk ubah warna/font
5. ✅ **Deploy**: Ke cloud untuk akses dari mana saja

---

**Selamat menggunakan! 🎉**

Made by Alzi

