# 👥 Panduan Admin Panel - User Management

## Fitur Admin Panel

Admin Panel memungkinkan administrator untuk mengelola user yang dapat mengakses aplikasi absensi.

---

## 🚀 Akses Admin Panel

### **Syarat:**
- Login sebagai user dengan role **admin**
- Default admin: `admin` / `admin123`

### **Cara Akses:**
1. Login ke aplikasi
2. Klik tombol **"👥 Admin Panel"** di header (hanya muncul untuk admin)
3. Atau akses langsung: `http://localhost:5000/admin/users`

---

## ✨ Fitur yang Tersedia

### **1. Lihat Semua User**
- Tabel dengan semua user yang terdaftar
- Informasi: Username, Nama Lengkap, Role, Tanggal Dibuat
- Badge warna untuk membedakan role (Admin: Merah, User: Hijau)

### **2. Tambah User Baru**
- Klik tombol **"+ Tambah User"**
- Isi form:
  - **Username** (required, min 3 karakter, unique)
  - **Password** (required, min 6 karakter)
  - **Nama Lengkap** (optional)
  - **Role** (User atau Admin)
- Klik **"Tambah User"**

### **3. Edit User**
- Klik tombol **"Edit"** pada user yang ingin diubah
- Dapat mengubah:
  - **Nama Lengkap**
  - **Role** (User/Admin)
  - **Password** (optional, kosongkan jika tidak ingin mengubah)
- Username **tidak bisa diubah**
- Klik **"Update User"**

### **4. Hapus User**
- Klik tombol **"Hapus"** pada user yang ingin dihapus
- Konfirmasi penghapusan
- **Tidak bisa menghapus akun sendiri** (safety feature)
- Klik **"Hapus"** untuk konfirmasi

---

## 📋 Validasi & Rules

### **Username:**
- Minimal 3 karakter
- Harus unique (tidak boleh duplikat)
- Tidak bisa diubah setelah dibuat
- Tidak boleh mengandung spasi

### **Password:**
- Minimal 6 karakter
- Di-hash sebelum disimpan (secure)
- Saat edit: kosongkan jika tidak ingin mengubah

### **Role:**
- **Admin**: Full access, bisa manage user
- **User**: Limited access, tidak bisa manage user

### **Safety Features:**
- Admin tidak bisa menghapus akun sendiri
- Konfirmasi sebelum menghapus user
- Flash messages untuk setiap aksi

---

## 🎨 UI/UX Admin Panel

### **Design:**
- Konsisten dengan design utama (Pink theme)
- Tabel responsive
- Modal untuk add/edit/delete
- Flash messages untuk feedback

### **Components:**
- **Header**: Title + Back button + Add User button
- **Table**: List semua user dengan badge role
- **Modals**: 
  - Add User Modal
  - Edit User Modal
  - Delete Confirmation Modal
- **Buttons**:
  - Edit (Teal)
  - Delete (Red)
  - Add User (Pink)

---

## 📱 Responsive Design

### **Desktop:**
- Tabel full width
- Semua kolom visible
- Buttons side by side

### **Mobile:**
- Tabel scrollable horizontal
- Font size lebih kecil
- Buttons tetap accessible

---

## 🔒 Security Features

### **1. Role-Based Access Control**
```python
if session.get('role') != 'admin':
    flash('Anda tidak memiliki akses ke halaman ini.', 'error')
    return redirect(url_for('index'))
```

### **2. Password Hashing**
```python
hashed_password = generate_password_hash(password)
```

### **3. SQL Injection Prevention**
- Menggunakan parameterized queries
- Input validation

### **4. CSRF Protection**
- Flask session-based protection

### **5. Self-Delete Prevention**
```python
if user_id == session.get('user_id'):
    flash('Anda tidak bisa menghapus akun sendiri!', 'error')
```

---

## 💡 Use Cases

### **Use Case 1: Tambah User Baru**
**Scenario:** Karyawan baru bergabung

1. Admin login
2. Akses Admin Panel
3. Klik "Tambah User"
4. Isi data:
   - Username: `budi`
   - Password: `budi123`
   - Nama: `Budi Santoso`
   - Role: `user`
5. Klik "Tambah User"
6. User baru bisa login dengan `budi` / `budi123`

### **Use Case 2: Promote User ke Admin**
**Scenario:** User dipromosikan jadi admin

1. Admin login
2. Akses Admin Panel
3. Klik "Edit" pada user yang ingin dipromosikan
4. Ubah Role dari `user` ke `admin`
5. Klik "Update User"
6. User sekarang punya akses admin

### **Use Case 3: Reset Password User**
**Scenario:** User lupa password

1. Admin login
2. Akses Admin Panel
3. Klik "Edit" pada user tersebut
4. Masukkan password baru di field "Password Baru"
5. Klik "Update User"
6. Beritahu user password barunya

### **Use Case 4: Hapus User Inactive**
**Scenario:** Karyawan resign

1. Admin login
2. Akses Admin Panel
3. Klik "Hapus" pada user tersebut
4. Konfirmasi penghapusan
5. User dihapus dari sistem

---

## 🛠️ Troubleshooting

### **Tombol Admin Panel tidak muncul?**
- Pastikan login sebagai admin
- Cek role di database: `SELECT role FROM users WHERE username = 'your_username'`

### **Error "Unauthorized" saat akses?**
- Logout dan login ulang
- Pastikan role = 'admin'

### **Username sudah digunakan?**
- Pilih username lain
- Cek database: `SELECT username FROM users`

### **Password tidak bisa diubah?**
- Pastikan minimal 6 karakter
- Jika tidak ingin ubah password, kosongkan field

### **Tidak bisa hapus user?**
- Pastikan bukan akun sendiri
- Cek apakah user ada di database

---

## 📊 Database Queries

### **Lihat Semua User**
```sql
SELECT id, username, full_name, role, created_at 
FROM users 
ORDER BY created_at DESC;
```

### **Tambah User**
```sql
INSERT INTO users (username, password, full_name, role)
VALUES ('username', 'hashed_password', 'Full Name', 'user');
```

### **Update User**
```sql
UPDATE users 
SET full_name = 'New Name', role = 'admin'
WHERE id = 1;
```

### **Update Password**
```sql
UPDATE users 
SET password = 'new_hashed_password'
WHERE id = 1;
```

### **Hapus User**
```sql
DELETE FROM users WHERE id = 1;
```

### **Cek Username Exists**
```sql
SELECT COUNT(*) FROM users WHERE username = 'username';
```

---

## 🎯 Best Practices

### **1. User Management**
- Buat user dengan username yang mudah diingat
- Gunakan nama lengkap untuk identifikasi
- Set role sesuai kebutuhan
- Hapus user yang sudah tidak aktif

### **2. Password Management**
- Gunakan password yang kuat (min 6 karakter)
- Kombinasi huruf, angka, simbol
- Ganti password secara berkala
- Jangan share password

### **3. Role Assignment**
- Admin: Hanya untuk yang perlu manage user
- User: Untuk operator biasa
- Review role secara berkala

### **4. Security**
- Logout setelah selesai
- Jangan tinggalkan browser terbuka
- Monitor activity log
- Backup database berkala

---

## 🚀 Pengembangan Lanjutan

### **Fitur yang Bisa Ditambahkan:**

#### **1. Bulk Operations**
- Import user dari CSV
- Export user list
- Bulk delete

#### **2. Advanced Filters**
- Filter by role
- Search by username/name
- Sort by various fields

#### **3. Activity Log**
- Track user login/logout
- Track user management actions
- Audit trail

#### **4. User Profile**
- Email address
- Phone number
- Department
- Photo

#### **5. Password Policy**
- Minimum length
- Complexity requirements
- Expiration
- History

#### **6. Permissions**
- Granular permissions
- Custom roles
- Permission groups

---

## 📈 Statistics

### **User Statistics:**
- Total users
- Active users
- Admin vs User ratio
- Recent registrations

### **Activity Statistics:**
- Login frequency
- Last login time
- Data processed per user

---

## 💻 API Endpoints

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/admin/users` | List all users | Admin only |
| POST | `/admin/users/add` | Add new user | Admin only |
| POST | `/admin/users/edit/<id>` | Edit user | Admin only |
| POST | `/admin/users/delete/<id>` | Delete user | Admin only |

---

## 🎓 Tutorial Video (Coming Soon)

1. **Akses Admin Panel**
2. **Tambah User Baru**
3. **Edit User Existing**
4. **Hapus User**
5. **Best Practices**

---

## 📞 Support

Jika ada pertanyaan atau masalah:
1. Cek dokumentasi ini
2. Cek `LOGIN_GUIDE.md`
3. Cek console browser (F12) untuk error
4. Contact developer

---

**Admin Panel siap digunakan untuk mengelola user! 👥**

Made by Alzi

