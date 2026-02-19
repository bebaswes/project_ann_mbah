import os
import sqlite3

def reset_database():
    """Reset database dengan struktur lengkap"""
    
    # Hapus database lama
    db_path = 'database/k2_omzet.db'
    if os.path.exists(db_path):
        os.remove(db_path)
        print("🗑️ Database lama dihapus")
    
    # Buat database baru
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("🔨 Membuat tabel baru...")
    
    # 1. TABEL DATA_OMZET
    cursor.execute('''
        CREATE TABLE data_omzet (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tahun INTEGER,
            bulan INTEGER,
            minggu INTEGER,
            omzet REAL
        )
    ''')
    print("✅ Tabel data_omzet dibuat")
    
    # 2. TABEL SETTINGS
    cursor.execute('''
        CREATE TABLE settings (
            key TEXT PRIMARY KEY,
            value REAL
        )
    ''')
    
    # Isi settings default
    cursor.execute("INSERT INTO settings VALUES ('min_omzet', 740000.0)")
    cursor.execute("INSERT INTO settings VALUES ('max_omzet', 123806250.0)")
    cursor.execute("INSERT INTO settings VALUES ('learning_rate', 0.2)")
    print("✅ Tabel settings dibuat dengan data default")
    
    # 3. TABEL BOBOT_ANN
    cursor.execute('''
        CREATE TABLE bobot_ann (
            id INTEGER PRIMARY KEY,
            v1 REAL, v2 REAL, v3 REAL, v4 REAL,
            v5 REAL, v6 REAL, v7 REAL, v8 REAL,
            w1 REAL, w2 REAL,
            bias_h1 REAL, bias_h2 REAL, bias_output REAL
        )
    ''')
    
    # Isi bobot default dari Excel
    cursor.execute('''
        INSERT INTO bobot_ann (id, v1, v2, v3, v4, v5, v6, v7, v8, w1, w2, bias_h1, bias_h2, bias_output)
        VALUES (1, 0.57, 0.34, 0.29, 0.5, 0.19, 0.17, 0.76, 0.69, 0.4, 0.13, 1.0, 1.0, 1.0)
    ''')
    print("✅ Tabel bobot_ann dibuat dengan bobot default")
    
    # 4. TABEL PREPROCESSING (FIXED - tanpa is_trained)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS preprocessing (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            x1 REAL, x2 REAL, x3 REAL, x4 REAL, target REAL,
            is_train INTEGER DEFAULT 1
        )
    ''')
    print("✅ Tabel preprocessing dibuat (tanpa is_trained)")
    
    # 5. TABEL PREDIKSI_HASIL
    cursor.execute('''
        CREATE TABLE prediksi_hasil (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tahun INTEGER, 
            bulan INTEGER, 
            minggu INTEGER, 
            nilai_prediksi REAL,
            tanggal_prediksi TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Tabel prediksi_hasil dibuat")
    
    conn.commit()
    conn.close()
    
    print("\n🎉 DATABASE BARU SIAP DIPAKAI!")
    print("📍 Lokasi: database/k2_omzet.db")
    print("📊 Struktur: 5 tabel dengan kolom yang benar")

if __name__ == "__main__":
    reset_database()