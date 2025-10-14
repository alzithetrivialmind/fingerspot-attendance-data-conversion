# 🔐 Panduan Login - Aplikasi Absensi Web

## Fitur Login

Aplikasi web sekarang dilengkapi dengan sistem login untuk keamanan dan manajemen user.

---

## 🚀 Quick Start

### **Default Login Credentials**
```
Username: admin
Password: admin123
```

⚠️ **PENTING**: Ganti password default setelah login pertama kali!

---

## 📋 Fitur Keamanan

### **1. Session Management**
- Session otomatis expire setelah logout
- Session tersimpan selama browser aktif
- Secure session dengan secret key

### **2. Password Hashing**
- Password di-hash menggunakan Werkzeug Security
- Password tidak disimpan dalam bentuk plain text
- Aman dari SQL injection

### **3. Protected Routes**
- Semua halaman dan API dilindungi dengan login
- Redirect otomatis ke halaman login jika belum login
- Flash message untuk feedback user

---

## 👤 User Management

### **Tabel Users**
Database memiliki tabel `users` dengan struktur:
- `id`: User ID (auto increment)
- `username`: Username (unique)
- `password`: Password (hashed)
- `full_name`: Nama lengkap
- `role`: Role user (admin/user)
- `created_at`: Timestamp pembuatan

### **Default Admin User**
Saat aplikasi pertama kali dijalankan, akan otomatis dibuat user admin:
- Username: `admin`
- Password: `admin123` (hashed)
- Full Name: `Administrator`
- Role: `admin`

---

## 🔄 Alur Login

### **1. Akses Aplikasi**
```
http://localhost:5000
```
- Jika belum login → Redirect ke `/login`
- Jika sudah login → Tampilkan halaman utama

### **2. Login Process**
1. User masukkan username dan password
2. Sistem validasi credentials
3. Jika valid:
   - Buat session
   - Simpan user info di session
   - Redirect ke halaman utama
   - Tampilkan flash message "Selamat datang"
4. Jika tidak valid:
   - Tampilkan error message
   - Tetap di halaman login

### **3. Logout Process**
1. User klik tombol "Logout"
2. Sistem clear session
3. Redirect ke halaman login
4. Tampilkan flash message "Anda telah logout"

---

## 🎨 UI Login Page

### **Design Features**
- **Centered Card Layout**: Login form di tengah layar
- **Modern Input Fields**: Dengan hover dan focus states
- **Flash Messages**: Alert untuk success/error
- **Default Credentials Display**: Untuk kemudahan testing
- **Responsive**: Mobile-friendly design
- **Pink Theme**: Konsisten dengan design utama

### **Form Fields**
- Username: Text input, required, autofocus
- Password: Password input, required
- Submit Button: Full width, pink primary color

---

## 🔒 Security Best Practices

### **Untuk Production:**

#### **1. Ganti Secret Key**
Edit `app.py`:
```python
app.secret_key = 'your-very-secure-random-secret-key-here'
```
Generate random key:
```python
import secrets
print(secrets.token_hex(32))
```

#### **2. Ganti Password Default**
Setelah login pertama kali, segera ganti password admin.

#### **3. Tambahkan User Baru**
Buat user dengan role yang sesuai (admin/user).

#### **4. Implementasi Password Policy**
- Minimal 8 karakter
- Kombinasi huruf, angka, simbol
- Expire password secara berkala

#### **5. Enable HTTPS**
Untuk production, gunakan HTTPS untuk enkripsi data.

#### **6. Rate Limiting**
Tambahkan rate limiting untuk mencegah brute force attack.

---

## 📱 Penggunaan

### **Login**
1. Buka `http://localhost:5000`
2. Masukkan username: `admin`
3. Masukkan password: `admin123`
4. Klik "Login"
5. Akan redirect ke halaman utama

### **Logout**
1. Klik tombol "Logout" di header
2. Akan redirect ke halaman login
3. Session akan di-clear

### **Session Timeout**
- Session aktif selama browser terbuka
- Close browser = session expire
- Perlu login ulang setelah close browser

---

## 🛠️ Troubleshooting

### **Login gagal terus?**
- Cek username dan password (case-sensitive)
- Pastikan database sudah ter-setup
- Cek console untuk error message

### **Redirect loop?**
- Clear browser cookies
- Restart Flask server
- Cek session configuration

### **Password lupa?**
Reset password via database:
```python
from werkzeug.security import generate_password_hash
import sqlite3

conn = sqlite3.connect('absensi_advanced.db')
cursor = conn.cursor()
new_password = generate_password_hash('new_password')
cursor.execute("UPDATE users SET password = ? WHERE username = 'admin'", (new_password,))
conn.commit()
conn.close()
```

---

## 🚀 Pengembangan Lanjutan

### **Fitur yang Bisa Ditambahkan:**

#### **1. User Registration**
- Form pendaftaran user baru
- Email verification
- Approval workflow

#### **2. Password Reset**
- Forgot password feature
- Email reset link
- Security questions

#### **3. Role-Based Access Control (RBAC)**
- Admin: Full access
- User: Limited access
- Viewer: Read-only

#### **4. Activity Log**
- Track user login/logout
- Track data changes
- Audit trail

#### **5. Multi-Factor Authentication (MFA)**
- SMS OTP
- Email OTP
- Authenticator app

#### **6. Session Management**
- Session timeout setting
- Remember me feature
- Multiple device login

---

## 📊 Database Schema

### **Users Table**
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    full_name TEXT,
    role TEXT DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### **Query Examples**

#### **Get All Users**
```sql
SELECT id, username, full_name, role, created_at 
FROM users 
ORDER BY created_at DESC;
```

#### **Check User Exists**
```sql
SELECT COUNT(*) FROM users WHERE username = 'admin';
```

#### **Update User Info**
```sql
UPDATE users 
SET full_name = 'New Name', role = 'admin' 
WHERE username = 'admin';
```

---

## 🎯 Testing

### **Test Login Flow**
1. Akses `http://localhost:5000`
2. Coba login dengan credentials salah → Harus error
3. Coba login dengan credentials benar → Harus berhasil
4. Cek nama user muncul di header
5. Coba akses API tanpa login → Harus redirect
6. Logout → Harus redirect ke login page

### **Test Session**
1. Login
2. Refresh page → Harus tetap login
3. Open new tab → Harus tetap login
4. Close browser
5. Open browser lagi → Harus login ulang

---

## 💡 Tips

1. **Development**: Gunakan `admin/admin123` untuk testing
2. **Production**: Ganti semua default credentials
3. **Security**: Selalu gunakan HTTPS di production
4. **Backup**: Backup database secara berkala
5. **Monitoring**: Monitor login attempts untuk detect anomali

---

**Login system siap digunakan! 🎉**

Made by Alzi

