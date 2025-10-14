"""
Database Migration Script
Adds user_id and username columns to existing absensi table
"""

import sqlite3
import os

def migrate_database():
    db_path = "absensi_advanced.db"
    
    if not os.path.exists(db_path):
        print("❌ Database tidak ditemukan!")
        return
    
    print("🔄 Memulai migrasi database...")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(absensi)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'user_id' in columns and 'username' in columns:
            print("✅ Database sudah up-to-date! Tidak perlu migrasi.")
            conn.close()
            return
        
        print("📝 Menambahkan kolom baru ke tabel absensi...")
        
        # Add user_id column if not exists
        if 'user_id' not in columns:
            cursor.execute("ALTER TABLE absensi ADD COLUMN user_id INTEGER")
            print("  ✓ Kolom user_id ditambahkan")
        
        # Add username column if not exists
        if 'username' not in columns:
            cursor.execute("ALTER TABLE absensi ADD COLUMN username TEXT")
            print("  ✓ Kolom username ditambahkan")
        
        # Update existing records with default admin user
        cursor.execute("SELECT id FROM users WHERE username = 'admin' LIMIT 1")
        admin = cursor.fetchone()
        
        if admin:
            admin_id = admin[0]
            cursor.execute("""
                UPDATE absensi 
                SET user_id = ?, username = 'admin' 
                WHERE user_id IS NULL
            """, (admin_id,))
            updated = cursor.rowcount
            print(f"  ✓ {updated} records diupdate dengan user admin")
        
        conn.commit()
        conn.close()
        
        print("✅ Migrasi database berhasil!")
        print("\n📊 Status:")
        print("  - Kolom user_id: ✓ Ditambahkan")
        print("  - Kolom username: ✓ Ditambahkan")
        print("  - Data existing: ✓ Preserved")
        print("\n🚀 Silakan restart server: python app.py")
        
    except Exception as e:
        print(f"❌ Error saat migrasi: {e}")
        print("\n💡 Alternatif: Hapus database dan buat baru")
        print("   del absensi_advanced.db")
        print("   python app.py")

if __name__ == "__main__":
    migrate_database()

