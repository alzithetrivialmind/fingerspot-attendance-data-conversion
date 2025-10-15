# 📖 Panduan Workflow v2.0 - Auto-Detection & Adjustment System

## 🎯 Konsep Utama

**Workflow Baru:**
1. ✅ Upload CSV (WAJIB ada Tanggal & Hari)
2. ✅ Sistem AUTO-DETECT shift & generate kode
3. ✅ Admin EDIT manual untuk adjustment (No Break, Lembur, Status Khusus)
4. ✅ Simpan ke database

---

## 📋 Step 1: Persiapan CSV

### Format CSV WAJIB

```csv
Tanggal,Hari,Nama,Jam Masuk,Jam Pulang
26/08/2025,Selasa,Roni,6:32:37,17:00:32
27/08/2025,Rabu,Roni,6:34:11,17:03:25
29/08/2025,Jum'at,Roni,6:37:53,17:00:32
30/08/2025,Sabtu,Roni,6:42:31,16:02:46
```

**⚠️ PENTING:**
- Kolom `Tanggal` dan `Hari` **WAJIB ADA**
- Format tanggal: `DD/MM/YYYY`
- Nama hari: Senin, Selasa, Rabu, Kamis, Jum'at, Sabtu, Minggu

### Download Template

Klik **"Download Template"** di aplikasi untuk mendapatkan format yang benar.

---

## 🔄 Step 2: Upload & Auto-Process

1. **Klik "Upload File"** atau drag & drop CSV
2. **Klik "Proses Data"**
3. Sistem akan:
   - ✅ Auto-detect hari → tentukan shift (NP/NJP/LP)
   - ✅ Bulatkan jam pulang → cari kode yang sesuai
   - ✅ Tampilkan hasil di tabel

**Contoh Auto-Detection:**

| Tanggal | Hari | Jam Pulang | Auto-Detect Shift | Kode Generated |
|---------|------|------------|-------------------|----------------|
| 26/08/2025 | Selasa | 17:00:32 | NP | 112 (NP~17.00) |
| 29/08/2025 | Jum'at | 17:00:32 | NJP | 211 (NJP~17.00) |
| 30/08/2025 | Sabtu | 16:02:46 | LP | 312 (LP~16.00) |

---

## ✏️ Step 3: Manual Adjustment (Opsional)

Jika perlu adjustment, klik tombol **"✏️ Edit"** pada row yang ingin diubah.

### Modal Edit - Fitur Lengkap

#### A. Status Khusus
Pilih salah satu:
- **( ) Normal** - Karyawan kerja normal
- **( ) Hari Libur** - Tanggal merah/hari libur nasional  
- **( ) Cuti** - Karyawan cuti

⚠️ Jika pilih Hari Libur atau Cuti, adjustment No Break & Lembur tidak muncul.

#### B. Adjustment (Jika Status = Normal)

**No Break:**
```
[0 jam] [1 jam] [2 jam]
```
- 0 jam = Ada istirahat (default)
- 1 jam = No Break 1 jam (kerja terus 1 jam lebih lama)
- 2 jam = No Break 2 jam (khusus Jum'at, kerja terus 2 jam lebih lama)

**Lembur Tambahan:**
```
[Slider 0-8 jam]
0 ---|--- 2 ---|--- 4 ---|--- 6 ---|--- 8
```
- Geser slider untuk menambah jam lembur manual
- Range: 0 - 8 jam

#### C. Preview Kode Final

Sistem akan **real-time recalculate** kode berdasarkan adjustment:

**Rumus:**
```
Total Adjustment = No Break + Lembur
Kode Final = Kode Awal + Total Adjustment
```

**Contoh:**

```
Kode Awal: 112 (NP~17.00)

Case 1: No Break 1 jam
→ Total = +1 jam
→ Kode Final: 113 (NP~18.00)

Case 2: No Break 2 jam + Lembur 2 jam
→ Total = +4 jam
→ Kode Final: 116 (NP~21.00)

Case 3: Lembur 3 jam
→ Total = +3 jam
→ Kode Final: 115 (NP~20.00)
```

---

## 💾 Step 4: Simpan Data

Setelah semua data benar:

1. Klik **"Simpan ke Database"** untuk save permanent
2. Atau **"Export CSV"** untuk backup/share

---

## 🎨 Tampilan Modal Edit

```
┌──────────────────────────────────────────┐
│  Edit Kode - Roni                        │
│  26/08/2025 (Selasa)                 [×] │
├──────────────────────────────────────────┤
│  ╔════════════════════════════════════╗  │
│  ║ Jam Masuk:     6:32:37             ║  │
│  ║ Jam Pulang:    17:00:32            ║  │
│  ║ Tipe Shift:    NP                  ║  │
│  ║ Kode Awal:     112 (NP~17.00)     ║  │
│  ╚════════════════════════════════════╝  │
│                                           │
│  ─────────────────────────────────────   │
│                                           │
│  Status Khusus:                           │
│  ⦿ Normal  ○ Hari Libur  ○ Cuti         │
│                                           │
│  No Break:                                │
│  ┌───────┐ ┌───────┐ ┌───────┐          │
│  │0 jam  │ │1 jam  │ │2 jam  │          │
│  └───────┘ └───────┘ └───────┘          │
│                                           │
│  Lembur Tambahan: 2 jam                  │
│  ───●─────────────────────               │
│  0   2   4   6   8                       │
│                                           │
│  ╔════════════════════════════════════╗  │
│  ║ Kode Final:                        ║  │
│  ║ 114 (NP~19.00)                     ║  │
│  ║ +2 jam (Lembur: 2h)                ║  │
│  ╚════════════════════════════════════╝  │
├──────────────────────────────────────────┤
│             [Batal]  [Simpan]            │
└──────────────────────────────────────────┘
```

---

## 🔍 Contoh Kasus Nyata

### Case 1: Karyawan Overtime 2 Jam

**Data CSV:**
```csv
Tanggal,Hari,Nama,Jam Masuk,Jam Pulang
26/08/2025,Selasa,Budi,6:30:00,19:15:30
```

**Hasil Auto:**
- Shift: NP (Selasa)
- Jam Pulang: 19:15 → Dibulatkan 19:00
- Kode: 114 (NP~19.00)

**✅ Sudah Benar! Tidak perlu edit.**

---

### Case 2: Karyawan No Break + Lembur

**Data CSV:**
```csv
Tanggal,Hari,Nama,Jam Masuk,Jam Pulang
27/08/2025,Rabu,Andi,7:00:00,20:05:00
```

**Hasil Auto:**
- Kode: 115 (NP~20.00)

**Manual Edit:**
- Ternyata dia no break 1 jam + lembur 2 jam
- Edit: No Break = 1, Lembur = 2
- Kode Final: 118 (NP~23.00) ❌

**⚠️ SALAH!** Kode awal sudah 115, ditambah adjustment malah terlalu tinggi.

**Solusi:** Cek jam pulang real. Jika dia pulang jam 20:00 = kode 115 sudah benar tanpa adjustment.

---

### Case 3: Hari Libur Nasional

**Data CSV:**
```csv
Tanggal,Hari,Nama,Jam Masuk,Jam Pulang
17/08/2025,Sabtu,Siti,,,
```

**Hasil Auto:**
- Shift: LP (Sabtu)
- Jam kosong → Skip

**Manual Edit:**
- Status: Pilih **"Hari Libur"**
- Kode Final: 0 (Hari Libur)

---

## 📊 Tabel Referensi Kode

### Normal Pagi (NP) - Senin-Kamis

| Kode | Tidle | Jam Pulang | Adjustment |
|------|-------|------------|------------|
| 101 | NP~8.00 | 08:00 | - |
| 112 | NP~17.00 | 17:00 | JAM STANDAR |
| 113 | NP~18.00 | 18:00 | +1 jam |
| 114 | NP~19.00 | 19:00 | +2 jam |
| 115 | NP~20.00 | 20:00 | +3 jam |
| 120 | NP~1.00 | 01:00 | +9 jam |

### Normal Jum'at (NJP)

| Kode | Tidle | Jam Pulang | Note |
|------|-------|------------|------|
| 205 | NJP~11.30 | 11:30 | Sebelum break |
| 206 | NJP~13.30 | 13:30 | Setelah break |
| 211 | NJP~17.00 | 17:00 | JAM STANDAR |
| 213 | NJP~19.00 | 19:00 | +2 jam |

### Libur Pagi (LP) - Weekend

| Kode | Tidle | Jam Pulang | Note |
|------|-------|------------|------|
| 312 | LP~16.00 | 16:00 | JAM STANDAR |
| 314 | LP~17.00 | 17:00 | +1 jam |
| 316 | LP~19.00 | 19:00 | +3 jam |

---

## ❓ FAQ

### Q: Bisa tidak CSV tanpa Tanggal/Hari?
**A:** ❌ TIDAK. Format baru WAJIB ada Tanggal & Hari untuk auto-detection.

### Q: Gimana cara tahu karyawan no break?
**A:** Tidak bisa dari jam saja. Admin harus edit manual setelah upload.

### Q: Adjustment No Break vs Lembur bedanya apa?
**A:** Sama saja! Keduanya menambah jam kerja:
- No Break = Tidak istirahat, kerja terus
- Lembur = Overtime, pulang lebih malam
Efeknya sama: kode naik sesuai total jam.

### Q: Bisa tidak edit bulk (banyak row sekaligus)?
**A:** Belum support. Edit satu per satu dulu. (Fitur future update)

### Q: Data sudah disimpan, bisa edit lagi?
**A:** Bisa! Buka menu **History**, lalu edit di sana.

---

## ✅ Best Practices

1. ✅ **Export template** terlebih dahulu untuk lihat format
2. ✅ **Isi Tanggal & Hari** dengan benar di Excel
3. ✅ **Upload & review** hasil auto-detection
4. ✅ **Edit manual** hanya untuk adjustment khusus
5. ✅ **Export CSV** sebagai backup sebelum simpan database

---

**Made by Alzi**  
*Last Updated: October 2025*

