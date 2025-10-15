# PANDUAN SISTEM AUTO-GENERATE KODE

## 🎯 Overview

Sistem ini secara otomatis menentukan **Kode Nomor** dan **Kode Tidle** berdasarkan:
1. **Hari kerja** (deteksi otomatis dari tanggal/hari)
2. **Jam masuk** dan **Jam pulang** karyawan
3. **Tipe shift** (NP, NJP, LP)

---

## 📋 Format CSV yang Didukung

Aplikasi mendukung 2 format CSV:

### Format 1: Basic (Manual Mode)
```csv
Nama,Jam_Masuk,Jam_Keluar
Roni,06:32:37,17:00:32
Fitriyono,06:47:28,21:01:35
```

**⚠️ PENTING - Mode Manual:**
- **TANPA** kolom `Tanggal` atau `Hari`
- Sistem menggunakan **"Tipe Kode Default"** yang dipilih di UI
- **Semua row** akan menggunakan tipe shift yang sama (NP/NJP/LP)
- ❌ **Tidak cocok** untuk data campuran shift
- ✅ **Cocok** untuk data 1 hari saja (misal: semua Senin)

**Cara Pakai:**
1. Pilih "Tipe Kode Default" di UI (NP/NJP/LP)
2. Upload CSV
3. Semua row akan pakai tipe yang dipilih

### Format 2: Extended dengan Auto-Detection (RECOMMENDED) ✨
```csv
Tanggal,Hari,Nama,Jam Masuk,Jam Pulang,Kode Nomor,Kode Tidle
26/08/2025,Selasa,Roni,6:32:37,17:00:32,112,NP~17.00
29/08/2025,Jum'at,Roni,6:37:53,17:00:32,211,NJP~17.00
30/08/2025,Sabtu,Roni,6:42:31,16:02:46,312,LP~16.00
```

**✅ REKOMENDASI - Mode Auto:**
- **DENGAN** kolom `Tanggal` atau `Hari`
- Sistem **auto-detect** tipe shift per row
- ✅ **Cocok** untuk data campuran shift (Senin-Minggu)
- ✅ **Akurasi tinggi**, tidak perlu setting manual

**Notes:**
- Kolom `Tanggal` dan `Hari` **SANGAT DIREKOMENDASIKAN** untuk auto-detection akurat
- Kolom `Kode Nomor` dan `Kode Tidle` akan **di-override** oleh sistem (auto-generated)
- Kolom special: `H` (Hari Libur), `C` (Cuti) akan dipertahankan

---

## 🔄 Cara Kerja Auto-Detection

### 1. Deteksi Tipe Shift Berdasarkan Hari

| Hari | Tipe Shift | Range Kode | Jam Standar |
|------|------------|------------|-------------|
| **Senin - Kamis** | NP (Normal Pagi) | 101-126 | Masuk: 08:00, Pulang: 17:00, Break: 12:00-13:00 |
| **Jum'at** | NJP (Normal Jum'at Pagi) | 201-225 | Masuk: 08:00, Pulang: 17:00, Break: 11:30-13:30 |
| **Sabtu - Minggu** | LP (Libur Pagi) | 301-328 | Masuk: 08:00, Pulang: 16:00, Break: 12:00-13:00 |

### 2. Deteksi Kode Berdasarkan Jam Pulang

Sistem akan **membulatkan jam pulang** dan **mencari kode yang sesuai**:

**Contoh untuk NP (Normal Pagi):**
```
Jam Pulang Real    → Jam Dibulatkan → Kode Angka → Kode Tidle
17:03:25          → 17:00          → 112        → NP~17.00
18:15:30          → 18:00          → 113        → NP~18.00
19:20:45          → 19:00          → 114        → NP~19.00
```

**Mapping Lengkap:**

#### Normal Pagi (NP)
- 101 → NP~8.00 (pulang jam 08:00)
- 112 → NP~17.00 (pulang jam 17:00) ← **JAM STANDAR**
- 114 → NP~19.00 (pulang jam 19:00 - lembur 2 jam)
- 120 → NP~1.00 (pulang jam 01:00 dini hari)

#### Normal Jum'at Pagi (NJP)
- 201 → NJP~8.00 (pulang jam 08:00)
- 205 → NJP~11.30 (sebelum istirahat Jum'at)
- 211 → NJP~17.00 (pulang jam 17:00) ← **JAM STANDAR**
- 213 → NJP~19.00 (pulang jam 19:00 - lembur 2 jam)

#### Libur Pagi (LP)
- 301 → LP~8.00 (pulang jam 08:00)
- 312 → LP~16.00 (pulang jam 16:00) ← **JAM STANDAR**
- 314 → LP~17.00 (pulang jam 17:00 - lembur 1 jam)

### 3. Kasus Khusus

**Hari Libur (H):**
```csv
05/09/2025,Jum'at,Roni,,,H,Hari Libur
```
→ Sistem akan mempertahankan kode `H` dan tidak generate kode baru

**Cuti (C):**
```csv
26/08/2025,Selasa,Arianto,,,C,Cuti
```
→ Sistem akan mempertahankan kode `C` dan tidak generate kode baru

---

## 🖥️ Cara Menggunakan di Web Application

### Upload & Auto-Process

1. **Login** ke aplikasi web
2. **Upload file CSV** dengan format Extended (dengan kolom Tanggal dan Hari)
3. Pilih **Tipe Kode Default** (jika tidak ada kolom Tanggal/Hari)
4. Klik **"Proses Data"**
5. Sistem akan otomatis:
   - ✅ Deteksi hari dari tanggal
   - ✅ Tentukan tipe shift (NP/NJP/LP)
   - ✅ Hitung jam pulang yang dibulatkan
   - ✅ Generate Kode Angka dan Kode Tidle yang sesuai

### Edit Manual Kode

Jika auto-detection salah atau perlu adjustment:

1. Pada tabel hasil, klik tombol **"✏️ Edit"** pada baris yang ingin diubah
2. **Modal Edit** akan muncul dengan:
   - Info jam masuk/pulang
   - Tipe kode saat ini
   - **Dropdown** semua kode yang tersedia untuk tipe shift tersebut
3. Pilih **kode baru** yang sesuai
4. Klik **"Simpan"**
5. Sistem akan update:
   - ✅ Kode Angka
   - ✅ Kode Tidle
   - ✅ Basic
   - ✅ Lembur 1.5, 2, 3, 4

---

## 📊 Contoh Workflow Lengkap

### Scenario: Upload Data Bulan Agustus 2025

**Step 1:** Siapkan CSV dengan format:
```csv
Tanggal,Hari,Nama,Jam Masuk,Jam Pulang
26/08/2025,Selasa,Roni,6:32:37,17:00:32
27/08/2025,Rabu,Roni,6:34:11,17:03:25
29/08/2025,Jum'at,Roni,6:37:53,17:00:32
30/08/2025,Sabtu,Roni,6:42:31,16:02:46
```

**Step 2:** Upload & Process
- Sistem deteksi:
  - 26/08 (Selasa) → NP
  - 27/08 (Rabu) → NP
  - 29/08 (Jum'at) → NJP
  - 30/08 (Sabtu) → LP

**Step 3:** Hasil Auto-Generated:
```
Tanggal    | Hari   | Nama | Jam Masuk | Jam Pulang | Tipe | Kode | Kode Tidle
26/08/2025 | Selasa | Roni | 6:32:37   | 17:00:32   | NP   | 112  | NP~17.00
27/08/2025 | Rabu   | Roni | 6:34:11   | 17:03:25   | NP   | 112  | NP~17.00
29/08/2025 | Jum'at | Roni | 6:37:53   | 17:00:32   | NJP  | 211  | NJP~17.00
30/08/2025 | Sabtu  | Roni | 6:42:31   | 16:02:46   | LP   | 312  | LP~16.00
```

**Step 4:** Edit Manual (jika perlu)
- Jika ada kesalahan, klik "Edit" dan pilih kode yang benar
- Contoh: Ubah LP~16.00 menjadi LP~17.00 jika overtime

**Step 5:** Simpan ke Database atau Export CSV

---

## ⚙️ API Endpoints Baru

### 1. Upload dengan Auto-Detection
```
POST /api/upload
Content-Type: multipart/form-data

Form Data:
- file: CSV/Excel file
- tipe_kode: NP/NJP/LP (default, opsional)
- no_break: 0/1/2 (default 0, opsional)

Response:
{
  "success": true,
  "data": [...],
  "count": 100,
  "message": "Successfully processed 100 records with auto-detection"
}
```

### 2. Get Available Codes
```
GET /api/get_available_codes?tipe_kode=NP

Response:
{
  "success": true,
  "codes": [
    {"kode_angka": 101, "kode_tilde": "NP~8.00"},
    {"kode_angka": 102, "kode_tilde": "NP~9.00"},
    ...
  ]
}
```

### 3. Update Code Manual
```
POST /api/update_code
Content-Type: application/json

Body:
{
  "row_index": 0,
  "kode_angka": 114,
  "tipe_kode": "NP"
}

Response:
{
  "success": true,
  "kode_angka": 114,
  "kode_tilde": "NP~19.00",
  "basic": 1.00,
  "lembur_1_5": 1.00,
  "lembur_2": 1.00,
  "lembur_3": 0.00,
  "lembur_4": 0.00
}
```

---

## 🐛 Troubleshooting

### Q: Kode tidak sesuai dengan jam pulang real?
**A:** Sistem membulatkan jam pulang. Contoh: 16:45 → 17:00, 16:20 → 16:00

### Q: Hari Sabtu terdeteksi sebagai NP bukan LP?
**A:** Pastikan kolom `Tanggal` atau `Hari` ada di CSV. Tanpa itu, sistem pakai default dari UI.

### Q: CSV saya tidak ada kolom Tanggal/Hari, bagaimana?
**A:** Ada 3 opsi:
1. **Upload terpisah per shift**: Upload data Senin-Kamis dengan tipe NP, Jum'at dengan NJP, Weekend dengan LP
2. **Tambahkan kolom Tanggal/Hari** di CSV (RECOMMENDED)
3. **Edit manual** setelah upload menggunakan tombol "✏️ Edit"

### Q: Satu CSV ada campuran Senin, Jum'at, Sabtu tanpa kolom Tanggal?
**A:** ❌ Sistem tidak bisa auto-detect! Harus:
- **Opsi 1:** Tambahkan kolom Tanggal/Hari di CSV
- **Opsi 2:** Split CSV per shift dan upload terpisah
- **Opsi 3:** Upload dulu, lalu edit manual satu per satu

### Q: Bagaimana handle hari libur nasional?
**A:** Gunakan kode `H` pada kolom Kode Nomor, sistem akan skip auto-detection.

### Q: Bisa edit kode setelah disimpan ke database?
**A:** Ya, gunakan fitur History dan edit manual di sana, atau upload ulang dengan kode yang benar.

---

## 📝 Tips & Best Practices

1. ✅ **Selalu sertakan kolom Tanggal dan Hari** untuk auto-detection akurat
2. ✅ **Review hasil** sebelum simpan ke database
3. ✅ **Gunakan Edit Manual** untuk kasus-kasus edge case
4. ✅ **Export CSV** sebagai backup sebelum simpan ke database
5. ✅ **Cek History** untuk verify data yang sudah disimpan

---

## 🚀 Fitur Mendatang

- [ ] Auto-detect hari libur nasional dari API
- [ ] Bulk edit kode untuk multiple rows
- [ ] Import/export template dengan berbagai format
- [ ] Real-time validation saat upload

---

**Made by Alzi**
*Last Updated: October 2025*

