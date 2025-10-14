## 📊 **Fitur History - Riwayat Data Absensi**

Setiap user sekarang memiliki **riwayat pribadi** dari semua data absensi yang pernah mereka proses!

---

## ✅ **Apa yang Berubah?**

### **Database Schema Update:**
Tabel `absensi` sekarang mencatat siapa yang memproses data:
- ✅ `user_id` - ID user yang memproses
- ✅ `username` - Username user yang memproses
- ✅ Semua data tersimpan permanent dengan tracking

### **Fitur Baru:**
1. **📊 Halaman History** - Lihat semua data yang pernah diproses
2. **🔍 Search & Filter** - Cari data berdasarkan nama karyawan
3. **📤 Export History** - Export semua history ke CSV
4. **🗑️ Delete Record** - Hapus record individual
5. **📈 Statistics** - Total records & users (admin only)

---

## 🚀 **Cara Menggunakan**

### **1. Akses History**
```
Login → Klik "📊 History" di header
atau
http://localhost:5000/history
```

### **2. Lihat Riwayat**
- **User Biasa**: Lihat hanya data yang mereka proses sendiri
- **Admin**: Lihat semua data dari semua user

### **3. Search Data**
```
1. Ketik nama karyawan di search box
2. Klik "Cari" atau tekan Enter
3. Klik "Reset" untuk clear filter
```

### **4. Export History**
```
1. Klik "📤 Export Semua"
2. File CSV akan ter-download otomatis
3. Nama file: history_absensi_YYYYMMDD_HHMMSS.csv
```

### **5. Hapus Record**
```
1. Klik "Hapus" pada record yang ingin dihapus
2. Konfirmasi
3. Record terhapus permanent
```

---

## 🎨 **Tampilan History Page**

### **Statistics Cards:**
- **Total Records**: Jumlah total data yang diproses
- **Total Users**: Jumlah user yang pernah proses data (admin only)

### **Search & Filter:**
- Search box untuk cari nama karyawan
- Real-time filtering
- Record counter otomatis update

### **Data Table:**
- Semua kolom data absensi
- Username (admin only)
- Tanggal & waktu proses
- Button hapus per record

### **Empty State:**
- Tampilan friendly jika belum ada data
- Link langsung ke upload page

---

## 🔒 **Access Control**

### **User Biasa:**
- ✅ Lihat hanya data mereka sendiri
- ✅ Export hanya data mereka
- ✅ Hapus hanya data mereka
- ❌ Tidak bisa lihat data user lain

### **Admin:**
- ✅ Lihat semua data dari semua user
- ✅ Export semua data
- ✅ Hapus data siapapun
- ✅ Lihat statistics lengkap

---

## 📊 **Database Structure**

### **Tabel Absensi (Updated):**
```sql
CREATE TABLE absensi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,              -- NEW: Track siapa yang proses
    username TEXT,                -- NEW: Username yang proses
    nama TEXT,                    -- Nama karyawan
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
);
```

### **Query Examples:**

#### **Get User's History:**
```sql
SELECT * FROM absensi 
WHERE user_id = ? 
ORDER BY created_at DESC 
LIMIT 1000;
```

#### **Get All History (Admin):**
```sql
SELECT * FROM absensi 
ORDER BY created_at DESC 
LIMIT 1000;
```

#### **Count Records by User:**
```sql
SELECT username, COUNT(*) as total 
FROM absensi 
GROUP BY username 
ORDER BY total DESC;
```

#### **Delete Record:**
```sql
DELETE FROM absensi WHERE id = ?;
```

---

## 🎯 **Use Cases**

### **Use Case 1: Tracking Pekerjaan**
**Scenario:** User ingin lihat berapa data yang sudah diproses hari ini

1. Login
2. Klik "History"
3. Lihat records dengan tanggal hari ini
4. Export untuk laporan

### **Use Case 2: Audit Trail**
**Scenario:** Admin ingin cek siapa yang proses data tertentu

1. Admin login
2. Klik "History"
3. Lihat kolom "User" untuk tracking
4. Search nama karyawan spesifik
5. Lihat siapa yang proses data tersebut

### **Use Case 3: Delete Mistake**
**Scenario:** User salah input data

1. Login
2. Klik "History"
3. Cari data yang salah
4. Klik "Hapus"
5. Proses ulang dengan data yang benar

### **Use Case 4: Monthly Report**
**Scenario:** Admin perlu laporan bulanan

1. Admin login
2. Klik "History"
3. Export semua data
4. Filter di Excel berdasarkan bulan
5. Buat laporan

---

## 💡 **Fitur Search & Filter**

### **Search Functionality:**
- Real-time search saat ketik
- Search di semua kolom
- Case-insensitive
- Enter untuk search cepat

### **Supported Search:**
- Nama karyawan
- Username (admin)
- Kode tilde
- Tipe kode
- Tanggal

### **Example Searches:**
- `ALZI` - Cari semua records dengan nama ALZI
- `NP` - Cari semua records tipe NP
- `2024-10-13` - Cari records tanggal tertentu
- `admin` - Cari records yang diproses admin

---

## 📤 **Export Features**

### **Export Format:**
```csv
Username,Nama,Jam Masuk,Jam Keluar,Tipe Kode,No Break,Kode Angka,Kode Tilde,Basic,Lembur 1.5,Lembur 2,Lembur 3,Lembur 4,Tanggal
admin,ALZI,07:56:17,17:07:39,NP,0,112,NP~17.00,1.00,1.00,0.00,0.00,0.00,2024-10-13 14:30:00
```

### **File Naming:**
```
history_absensi_YYYYMMDD_HHMMSS.csv
Example: history_absensi_20241013_143000.csv
```

### **Export Scope:**
- **User**: Only their data
- **Admin**: All data from all users

---

## 📈 **Statistics**

### **Metrics Displayed:**

#### **For All Users:**
- Total Records: Jumlah data yang sudah diproses
- Records ditampilkan dengan tanggal terbaru di atas

#### **For Admin Only:**
- Total Records: Semua data di sistem
- Total Users: Berapa user yang pernah proses data
- Per-user breakdown available via export

---

## 🔧 **API Endpoints**

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/history` | View history page | All logged users |
| POST | `/history/delete/<id>` | Delete record | Owner or Admin |
| GET | `/history/export` | Export history CSV | All logged users |

---

## 🛡️ **Security Features**

### **1. User Isolation**
- User hanya bisa lihat data mereka sendiri
- Admin bisa lihat semua data

### **2. Delete Permission**
- User hanya bisa hapus data mereka
- Admin bisa hapus data siapapun

### **3. Data Tracking**
- Setiap record mencatat siapa yang proses
- Username disimpan untuk audit trail
- Foreign key ke tabel users

### **4. Query Filtering**
```python
if role == 'admin':
    # Show all data
else:
    # Show only user's data
    WHERE user_id = current_user_id
```

---

## 💻 **Technical Implementation**

### **Automatic Tracking:**
Saat save data, otomatis mencatat:
```python
user_id = session.get('user_id')
username = session.get('username')

INSERT INTO absensi (user_id, username, ...) 
VALUES (?, ?, ...)
```

### **Smart Queries:**
```python
# User query
SELECT * FROM absensi 
WHERE user_id = ? 
ORDER BY created_at DESC

# Admin query
SELECT * FROM absensi 
ORDER BY created_at DESC
```

### **Export Logic:**
```python
if role == 'admin':
    # Include username column
    columns = ['Username', 'Nama', ...]
else:
    # No username column
    columns = ['Nama', ...]
```

---

## 🎓 **Best Practices**

### **For Users:**
1. **Regular Export**: Export history secara berkala untuk backup
2. **Clean Up**: Hapus data test/salah untuk keep history clean
3. **Naming**: Gunakan nama karyawan yang konsisten
4. **Review**: Cek history sebelum submit laporan

### **For Admin:**
1. **Monitor**: Cek history untuk audit trail
2. **Backup**: Export semua data secara berkala
3. **Clean**: Hapus data lama/tidak relevan
4. **Analytics**: Gunakan export untuk analisis

---

## 🚀 **Pengembangan Lanjutan**

### **Fitur yang Bisa Ditambahkan:**

#### **1. Advanced Filters**
- Filter by date range
- Filter by tipe kode
- Filter by user (admin)
- Filter by kode tilde

#### **2. Bulk Operations**
- Bulk delete
- Bulk export selected
- Bulk edit

#### **3. Analytics Dashboard**
- Charts & graphs
- Trends analysis
- User productivity stats
- Most processed employees

#### **4. Auto Archive**
- Auto archive old data
- Archive by date
- Archive by user

#### **5. Comparison**
- Compare periods
- Compare users
- Compare tipe kode

#### **6. Notifications**
- Daily summary email
- Weekly report
- Anomaly detection

---

## 📊 **Sample Queries for Analysis**

### **Top Processed Employees:**
```sql
SELECT nama, COUNT(*) as total
FROM absensi
GROUP BY nama
ORDER BY total DESC
LIMIT 10;
```

### **User Activity:**
```sql
SELECT username, COUNT(*) as processed, 
       MIN(created_at) as first_process,
       MAX(created_at) as last_process
FROM absensi
GROUP BY username;
```

### **Daily Statistics:**
```sql
SELECT DATE(created_at) as date, 
       COUNT(*) as total_records,
       COUNT(DISTINCT username) as active_users
FROM absensi
GROUP BY DATE(created_at)
ORDER BY date DESC;
```

### **Tipe Kode Distribution:**
```sql
SELECT tipe_kode, COUNT(*) as total
FROM absensi
GROUP BY tipe_kode;
```

---

## ✅ **Testing Checklist**

- [x] Login sebagai user
- [x] Upload & simpan data
- [x] Akses history → Data muncul
- [x] Search data → Works
- [x] Export history → File downloaded
- [x] Hapus record → Deleted
- [x] Login sebagai user lain → Data terpisah
- [x] Login sebagai admin → Semua data visible
- [x] Admin export → All data included
- [x] Empty state → Shows when no data

---

## 📞 **Support**

Jika ada pertanyaan atau masalah:
1. Cek dokumentasi ini
2. Cek browser console (F12) untuk error
3. Contact developer

---

**Fitur History siap digunakan! Klik "📊 History" untuk melihat riwayat data Anda** 📊

Made by Alzi

