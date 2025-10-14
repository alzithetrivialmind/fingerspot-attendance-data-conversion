# DOKUMENTASI DATABASE ABSENSI ADVANCED

## File: `absensi_advanced.db`

Database SQLite ini berisi struktur dan data untuk sistem konversi kode jam kerja absensi.

## Struktur Database

### 1. **Tabel `absensi`** (Tabel Utama)
**Fungsi**: Menyimpan data absensi karyawan yang sudah diproses

**Kolom**:
- `id` (INTEGER, PRIMARY KEY) - ID unik auto increment
- `nama` (TEXT) - Nama karyawan
- `jam_masuk` (TEXT) - Jam masuk dalam format HH:MM:SS
- `jam_keluar` (TEXT) - Jam keluar dalam format HH:MM:SS
- `tipe_kode` (TEXT) - Tipe kode (NP/NJP/LP)
- `no_break` (BOOLEAN) - Flag untuk tidak ada istirahat
- `jam_efektif` (REAL) - Jam kerja efektif
- `jam_setara` (REAL) - Jam kerja setara
- `kode_angka` (INTEGER) - Kode angka dari master table
- `kode_tilde` (TEXT) - Kode tilde (contoh: NP~17.00)
- `basic` (REAL) - Nilai basic
- `lembur_1_5` (REAL) - Nilai lembur 1.5x
- `lembur_2` (REAL) - Nilai lembur 2x
- `lembur_3` (REAL) - Nilai lembur 3x
- `lembur_4` (REAL) - Nilai lembur 4x
- `created_at` (TIMESTAMP) - Waktu pembuatan record

### 2. **Tabel `master_np`** (Master Normal)
**Fungsi**: Tabel master untuk kode NP (Normal) - Senin-Kamis

**Kolom**:
- `kode_angka` (INTEGER, PRIMARY KEY) - Kode angka (101-126)
- `kode_tilde` (TEXT) - Kode tilde (NP~8.00 sampai NP~7.00)
- `jam_efektif` (REAL) - Jam kerja efektif
- `basic` (REAL) - Nilai basic
- `lembur_1_5` (REAL) - Nilai lembur 1.5x
- `lembur_2` (REAL) - Nilai lembur 2x
- `lembur_3` (REAL) - Nilai lembur 3x
- `lembur_4` (REAL) - Nilai lembur 4x

**Contoh Data**:
```
101, NP~8.00, 0.0, 0.00, 0.0, 0.0, 0.0, 0.0
112, NP~17.00, 8.0, 1.00, 1.0, 0.0, 0.0, 0.0
126, NP~7.00, 20.0, 1.00, 1.0, 11.0, 0.0, 0.0
```

### 3. **Tabel `master_njp`** (Master Normal Jumat)
**Fungsi**: Tabel master untuk kode NJP (Normal Jumat) - Jumat

**Kolom**: Sama seperti master_np

**Contoh Data**:
```
201, NJP~8.00, 0.0, 0.13, 0.0, 0.0, 0.0, 0.0
211, NJP~17.00, 8.0, 1.00, 0.0, 0.0, 0.0, 0.0
225, NJP~7.00, 20.0, 1.00, 1.0, 10.0, 0.0, 0.0
```

### 4. **Tabel `master_lp`** (Master Lembur)
**Fungsi**: Tabel master untuk kode LP (Lembur) - Sabtu/Minggu

**Kolom**:
- `kode_angka` (INTEGER, PRIMARY KEY) - Kode angka (301-328)
- `kode_tilde` (TEXT) - Kode tilde (LP~8.00 sampai LP~7.00)
- `jam_efektif` (REAL) - Jam kerja efektif
- `basic` (REAL) - Nilai basic
- `lembur_2` (REAL) - Nilai lembur 2x
- `lembur_3` (REAL) - Nilai lembur 3x
- `lembur_4` (REAL) - Nilai lembur 4x

**Catatan**: LP tidak memiliki lembur_1_5

**Contoh Data**:
```
301, LP~8.00, 0.00, 1.0, 0.0, 0.0, 0.0
312, LP~16.00, 7.00, 1.0, 8.0, 0.0, 0.0
328, LP~7.00, 21.00, 1.0, 8.0, 1.0, 11.0
```

### 5. **Tabel `sqlite_sequence`** (Sistem)
**Fungsi**: Tabel sistem SQLite untuk auto increment

## Fungsi Database

### 1. **Penyimpanan Data Absensi**
- Menyimpan data absensi karyawan yang sudah diproses
- Menyimpan hasil konversi kode jam kerja
- Menyimpan nilai-nilai lembur yang dihitung

### 2. **Master Data untuk Konversi**
- **master_np**: Referensi untuk hari Senin-Kamis
- **master_njp**: Referensi untuk hari Jumat
- **master_lp**: Referensi untuk hari Sabtu/Minggu

### 3. **Sistem Konversi Kode**
Database ini mendukung sistem konversi berdasarkan:
- **Jam Pulang**: Kode ditentukan berdasarkan jam pulang yang sudah diadjust
- **Tipe Hari**: NP/NJP/LP berdasarkan hari kerja
- **Nilai Lembur**: Basic, lembur 1.5x, 2x, 3x, 4x

## Contoh Penggunaan

### Query untuk Mencari Kode NP
```sql
SELECT kode_angka, kode_tilde, basic, lembur_1_5, lembur_2, lembur_3, lembur_4
FROM master_np 
WHERE kode_tilde = 'NP~17.00';
```

### Query untuk Menyimpan Data Absensi
```sql
INSERT INTO absensi (nama, jam_masuk, jam_keluar, tipe_kode, kode_angka, kode_tilde, basic, lembur_1_5, lembur_2, lembur_3, lembur_4)
VALUES ('RONI', '07:00', '17:00', 'NP', 112, 'NP~17.00', 1.00, 1.0, 0.0, 0.0, 0.0);
```

### Query untuk Melihat Data Absensi
```sql
SELECT nama, jam_masuk, jam_keluar, tipe_kode, kode_tilde, basic, lembur_1_5, lembur_2, lembur_3, lembur_4
FROM absensi
ORDER BY created_at DESC;
```

## Kode-Kode Penting

### Kode NP (Normal - Senin-Kamis)
- **112**: NP~17.00 (jam kerja normal)
- **111**: NP~16.59 (jam kerja normal)
- **110**: NP~16.00 (jam kerja normal)

### Kode NJP (Normal Jumat)
- **211**: NJP~17.00 (jam kerja Jumat)
- **210**: NJP~16.59 (jam kerja Jumat)

### Kode LP (Lembur - Sabtu/Minggu)
- **312**: LP~16.00 (jam kerja Sabtu/Minggu)
- **314**: LP~17.00 (jam kerja Sabtu/Minggu)

## Backup dan Maintenance

### Backup Database
```bash
sqlite3 absensi_advanced.db ".backup backup_absensi.db"
```

### Reset Database
```bash
rm absensi_advanced.db
# Jalankan aplikasi untuk membuat database baru
```

### Export Data
```sql
.mode csv
.headers on
.output data_absensi.csv
SELECT * FROM absensi;
```

Database ini merupakan inti dari sistem konversi kode jam kerja absensi yang sudah diperbaiki sesuai dengan logika yang benar. 