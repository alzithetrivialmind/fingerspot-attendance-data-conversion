**Versi Beta 01: Karyawan Basic**

Aplikasi Python GUI untuk otomatisasi penentuan kode jam kerja berdasarkan sistem kode yang kompleks dengan tabel master yang telah ditentukan.

---

## 🎯 Fitur Utama

### **Sistem Kode Jam Kerja**
- **NP (Normal Pagi)**: Senin-Kamis, Shift I, Basic 8 Jam
- **NJP (Normal Jumat Pagi)**: Khusus hari Jumat, Shift I, Basic 8 Jam  
- **LP (Libur Pagi)**: Sabtu, Minggu, Hari Libur Nasional, Shift I

### **Jam Istirahat Otomatis**
- **NP (Senin-Kamis)**: 12:00-13:00 (1 jam)
- **NJP (Jumat)**: 11:30-13:30 (2 jam)
- **LP (Weekend/Libur)**: 12:00-13:00 (1 jam)

### **Fitur Aplikasi**
- ✅ Import data CSV/Excel dengan format sederhana
- ✅ Kalkulasi otomatis jam efektif dan jam setara
- ✅ Mapping ke tabel master untuk mendapatkan kode angka dan tilde
- ✅ Checkbox "No Break" untuk menambah jam kerja
- ✅ Edit manual tipe kode dan no break per baris
- ✅ Database SQLite untuk penyimpanan data
- ✅ Export hasil ke CSV dengan detail lengkap
- ✅ Template CSV untuk input data
- ✅ UI/UX modern, minimalis, dan user-friendly

---

## 🚀 Instalasi & Penggunaan

### **1. Install Dependensi**
   ```bash
python -m pip install pandas openpyxl
   ```

### **2. Jalankan Aplikasi**
   ```bash
python absensi_advanced.py
```

### **3. Cara Penggunaan**
1. **Import Data**: Klik "📂 Browse" → pilih file CSV/Excel → "📥 Load Data"
2. **Export Template**: Klik "📋 Export Template" untuk mendapatkan format input
3. **Set Default**: Pilih tipe kode default dan no break default
4. **Proses Otomatis**: Klik "🔄 Proses Otomatis" untuk kalkulasi
5. **Edit Manual**: Double-click kolom untuk edit tipe kode atau no break
6. **Simpan**: Klik "💾 Simpan ke Database" atau "📤 Export ke CSV"

---

## 📋 Format Data Input

File CSV/Excel harus memiliki kolom berikut:
```csv
Nama,Jam_Masuk,Jam_Keluar
ALZI,07:56:17,17:07:39
BUDI,08:01:59,17:05:53
SARI,07:55:05,12:09:03
```

**Format Waktu**: HH:MM:SS (24 jam) atau HH:MM  
**Format Excel**: Umum/General (akan dikonversi otomatis)  
**Format Nama**: Text bebas

**Opsional**: Bisa menambahkan kolom `Tanggal` dan `Hari` untuk deteksi otomatis tipe kode

---

## 🗄️ Tabel Master (Built-in)

### **Tabel NP (Normal Pagi - Senin-Kamis)**
26 kode (101-126) dengan range jam 8.00 - 7.00

Contoh:
```
Kode_Angka | Kode_Tilde | Jam_Efektif | Basic | Lembur_1.5 | Lembur_2 | Lembur_3 | Lembur_4
101        | NP~8.00    | 0           | 0.00  | 0.00       | 0.00     | 0.00     | 0.00
110        | NP~16.00   | 8           | 1.00  | 0.00       | 0.00     | 0.00     | 0.00
112        | NP~17.00   | 8           | 1.00  | 1.00       | 0.00     | 0.00     | 0.00
114        | NP~19.00   | 10          | 1.00  | 1.00       | 1.00     | 0.00     | 0.00
```

### **Tabel NJP (Normal Jumat Pagi)**
25 kode (201-225) dengan range jam 8.00 - 7.00

Contoh:
```
Kode_Angka | Kode_Tilde | Jam_Efektif | Basic | Lembur_1.5 | Lembur_2 | Lembur_3 | Lembur_4
201        | NJP~8.00   | 0           | 0.13  | 0.00       | 0.00     | 0.00     | 0.00
211        | NJP~17.00  | 8           | 1.00  | 0.00       | 0.00     | 0.00     | 0.00
213        | NJP~19.00  | 10          | 1.00  | 1.00       | 0.00     | 0.00     | 0.00
```

### **Tabel LP (Libur Pagi - Weekend/Libur Nasional)**
28 kode (301-328) dengan range jam 8.00 - 7.00

Contoh:
```
Kode_Angka | Kode_Tilde | Jam_Efektif | Basic | Lembur_2 | Lembur_3 | Lembur_4
301        | LP~8.00    | 0           | 1.00  | 0.00     | 0.00     | 0.00
312        | LP~16.00   | 7           | 1.00  | 8.00     | 0.00     | 0.00
314        | LP~17.00   | 8           | 1.00  | 8.00     | 1.00     | 0.00
```

**Catatan**: LP tidak memiliki Lembur 1.5x

---

## 📊 Output Data

Setelah diproses, aplikasi akan menghasilkan:

| Kolom | Deskripsi |
|-------|-----------|
| Tanggal | Tanggal absensi (opsional) |
| Hari | Hari kerja (opsional) |
| Nama | Nama karyawan |
| Jam Masuk | Jam masuk kerja |
| Jam Keluar | Jam keluar kerja |
| Tipe Kode | NP/NJP/LP |
| No Break | Ya/Tidak (1-3 jam) |
| Jam Efektif | Jam kerja efektif (setelah dikurangi istirahat) |
| Jam Setara | 8 + Jam Efektif |
| Kode Angka | Nomor kode dari tabel master |
| Kode Tilde | Format kode (contoh: NP~16.00) |
| Basic | Nilai basic dari tabel master |
| Lembur 1.5 | Nilai lembur 1.5x |
| Lembur 2 | Nilai lembur 2x |
| Lembur 3 | Nilai lembur 3x |
| Lembur 4 | Nilai lembur 4x |

---

## 🔧 Logika Perhitungan

### **1. Penyesuaian Jam Masuk**
```
- Jika masuk ≤ jam shift (07:00) → dianggap 07:00
- Jika masuk > jam shift → dibulatkan ke jam berikutnya
- Contoh: 06:45 → 07:00, 07:30 → 08:00
```

### **2. Penyesuaian Jam Pulang**
```
- Jika menit ≥ 30 → bulatkan ke jam berikutnya
- Jika menit < 30 → bulatkan ke jam sebelumnya
- Contoh: 16:45 → 17:00, 16:15 → 16:00
```

### **3. Perhitungan Jam Efektif**
```
Total Jam = Jam Keluar - Jam Masuk
Jam Efektif = Total Jam - Jam Istirahat
Jam Setara = 8 + Jam Efektif
```

### **4. Mapping Kode**
```
Kode ditentukan berdasarkan jam pulang yang sudah diadjust
Ambil kode dengan jam_tilde terbesar yang ≤ jam_pulang
```

### **5. Contoh Perhitungan**
```
Input: ALZI, 07:56:17, 17:07:39, NP, No Break = Tidak

Langkah:
1. Adjust jam masuk: 07:56:17 → 08:00
2. Adjust jam pulang: 17:07:39 → 17:00
3. Total jam: 17:00 - 08:00 = 9 jam
4. Istirahat NP: 1 jam (12:00-13:00)
5. Jam efektif: 9 - 1 = 8 jam
6. Jam setara: 8 + 8 = 16 jam
7. Mapping: Cari di tabel NP dengan jam pulang 17:00
8. Hasil: Kode 112 (NP~17.00), Basic 1.00, Lembur 1.5: 1.00
```

---

## 💡 Fitur No Break

### **Opsi Berdasarkan Tipe Kode**

#### **NP (Normal - Senin-Kamis)**
- Opsi: No Break 1 jam
- Nilai: 0 atau 1

#### **NJP (Normal Jumat)**
- Opsi: No Break 1 jam dan/atau No Break 2 jam
- Nilai: 0, 1, 2, atau 3 (jika keduanya dicentang)

#### **LP (Libur - Sabtu/Minggu)**
- Opsi: Tidak tersedia
- Nilai: 0

### **Cara Kerja**
- Jika No Break dicentang, jam efektif akan ditambah sesuai nilai yang dipilih
- Nilai disimpan dalam database dan diexport ke CSV
- Opsi no break berubah otomatis sesuai tipe kode yang dipilih

---

## 🗃️ Database

Aplikasi menggunakan SQLite database (`absensi_advanced.db`) dengan struktur:

### **Tabel `absensi`** (Tabel Utama)
Menyimpan data absensi karyawan yang sudah diproses

**Kolom**:
- `id` - ID unik auto increment
- `nama` - Nama karyawan
- `jam_masuk` - Jam masuk (HH:MM:SS)
- `jam_keluar` - Jam keluar (HH:MM:SS)
- `tipe_kode` - Tipe kode (NP/NJP/LP)
- `no_break` - Flag untuk tidak ada istirahat
- `jam_efektif` - Jam kerja efektif
- `jam_setara` - Jam kerja setara
- `kode_angka` - Kode angka dari master table
- `kode_tilde` - Kode tilde (contoh: NP~17.00)
- `basic` - Nilai basic
- `lembur_1_5` - Nilai lembur 1.5x
- `lembur_2` - Nilai lembur 2x
- `lembur_3` - Nilai lembur 3x
- `lembur_4` - Nilai lembur 4x
- `created_at` - Waktu pembuatan record

### **Tabel Master**
- `master_np` - 26 kode untuk Senin-Kamis
- `master_njp` - 25 kode untuk Jumat
- `master_lp` - 28 kode untuk Weekend/Libur

---

## 🎨 UI/UX Design

### **Keunggulan Desain**
- ✅ **User-Friendly**: Button besar, spacing nyaman, font mudah dibaca
- ✅ **Minimalis**: Layout clean, warna soft, icon relevan
- ✅ **Padat**: Informasi terorganisir, efisien dalam penggunaan space
- ✅ **Rapi**: Alignment konsisten, grid layout terstruktur

### **Color Scheme**
- Primary: #2c3e50 (Dark Blue)
- Secondary: #7f8c8d (Grey)
- Success: #27ae60 (Green)
- Background: #f0f0f0 (Light Grey)

### **Typography**
- Font: Segoe UI
- Title: 20pt bold
- Subtitle: 12pt regular
- Content: 9-10pt regular

---

## ⚠️ Troubleshooting

### **Error "Module not found"**
```bash
python -m pip install pandas openpyxl
```

### **Error "Kolom tidak ditemukan"**
Pastikan file CSV memiliki kolom: `Nama`, `Jam_Masuk`, `Jam_Keluar`

### **Error format waktu**
- Gunakan format HH:MM:SS (contoh: 08:00:00, 17:30:45)
- Atau format HH:MM (contoh: 08:00, 17:30)
- Format Excel Umum/General akan dikonversi otomatis

### **Data tidak muncul setelah proses**
- Pastikan tipe kode sesuai (NP/NJP/LP)
- Cek apakah jam masuk/keluar valid
- Pastikan file CSV tidak kosong

### **Aplikasi tidak bisa dibuka**
```bash
# Cek versi Python
python --version

# Harus Python 3.7 atau lebih baru
# Jika error, install ulang Python
```

---

## 📁 Struktur File

```
Aplikasi Absensi/
├── absensi_advanced.py          # File utama aplikasi
├── absensi_advanced.db          # Database SQLite (dibuat otomatis)
├── requirements.txt             # Dependensi Python
├── README.md                    # Dokumentasi lengkap (file ini)
├── DATABASE_DOCUMENTATION.md    # Dokumentasi database detail
├── contoh_data_advanced.csv     # Contoh data untuk testing
└── [file CSV lainnya]           # File data absensi
```

---

## 🚀 Pengembangan Selanjutnya

Aplikasi ini dapat dikembangkan untuk:
- Menambah tipe kode lain (NMJ6, LMJ6, dll.)
- Integrasi dengan sistem absensi lain (fingerprint, face recognition)
- Laporan dan analisis data (grafik, statistik)
- Multi-user dan role management
- Backup dan restore database otomatis
- Validasi hari kerja dan hari libur nasional otomatis
- Perhitungan gaji berdasarkan kode
- Export ke format Excel dengan formatting
- Notifikasi dan reminder

---

## 📞 Support & Credit

**Made By Alzi**

Untuk pertanyaan, bug report, atau feature request, silakan hubungi developer.

---

## 📄 Lisensi

Aplikasi ini dibuat untuk **Palma Progress Shipyard** - Internal Use Only

---

**Aplikasi ini siap digunakan untuk sistem absensi dengan kode jam kerja yang kompleks!** 🎉
