import sqlite3

def check_database():
    conn = sqlite3.connect('database/k2_omzet.db')
    cursor = conn.cursor()
    
    print("📋 STRUKTUR DATABASE:")
    
    # Cek semua tabel
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    for table in tables:
        print(f"\n📊 TABEL: {table[0]}")
        cursor.execute(f"PRAGMA table_info({table[0]})")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
    
    conn.close()

if __name__ == "__main__":
    check_database()