import sqlite3
import pandas as pd

def view_database():
    """View the contents and structure of absensi_advanced.db"""
    try:
        conn = sqlite3.connect('absensi_advanced.db')
        cursor = conn.cursor()
        
        print("=== STRUKTUR DATABASE ABSENSI ADVANCED ===\n")
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        print(f"Jumlah tabel: {len(tables)}")
        for table in tables:
            print(f"- {table[0]}")
        print()
        
        # Show schema for each table
        for table in tables:
            table_name = table[0]
            print(f"=== TABEL: {table_name} ===")
            
            # Get schema
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            print("Struktur kolom:")
            for col in columns:
                print(f"  {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULL'} - {'PRIMARY KEY' if col[5] else ''}")
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
            count = cursor.fetchone()[0]
            print(f"Jumlah baris: {count}")
            
            # Show sample data
            if count > 0:
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 5;")
                rows = cursor.fetchall()
                
                print("Sample data (5 baris pertama):")
                for i, row in enumerate(rows, 1):
                    print(f"  {i}. {row}")
            
            print("\n" + "="*50 + "\n")
        
        # Show detailed master table contents
        print("=== DETAIL MASTER TABLES ===")
        
        master_tables = ['master_np', 'master_njp', 'master_lp']
        for table in master_tables:
            print(f"\n--- {table.upper()} ---")
            try:
                df = pd.read_sql_query(f"SELECT * FROM {table} ORDER BY kode_angka LIMIT 10", conn)
                print(df.to_string(index=False))
                print(f"... dan {count - 10} baris lainnya")
            except Exception as e:
                print(f"Error reading {table}: {e}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error accessing database: {e}")

if __name__ == "__main__":
    view_database() 