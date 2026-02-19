import sqlite3
import os

def init_db():
    # --- PERBAIKAN PATH AGAR SINKRON DENGAN DATA_SERVICE ---
    # 1. Ambil folder project saat ini
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 2. Tentukan nama folder database
    db_folder = os.path.join(base_dir, 'database')
    
    # 3. Cek kalau folder 'database' belum ada, buat dulu!
    if not os.path.exists(db_folder):
        os.makedirs(db_folder)
        print(f"Folder database dibuat di: {db_folder}")
        
    # 4. Set lokasi file .db di dalam folder tersebut
    db_path = os.path.join(db_folder, 'k2_omzet.db')
    
    print(f"Menghubungkan ke database: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # --- TABEL DATA RAW ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS data_omzet (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tahun INTEGER,
            bulan INTEGER,
            minggu INTEGER,
            omzet REAL
        )
    ''')

    # --- TABEL SETTINGS (PENTING BUAT NYIMPAN RUMUS NORMALISASI) ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value REAL
        )
    ''')

    # --- TABEL BOBOT ANN ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bobot_ann (
            id INTEGER PRIMARY KEY,
            v1 REAL, v2 REAL, v3 REAL, v4 REAL,
            v5 REAL, v6 REAL, v7 REAL, v8 REAL,
            w1 REAL, w2 REAL,
            bias_h1 REAL, bias_h2 REAL, bias_output REAL,
            epoch INTEGER DEFAULT 0,    -- TAMBAHAN: Biar tau udah epoch ke berapa
            error_rate REAL DEFAULT 0   -- TAMBAHAN: Biar tau error terakhir
        )
    ''')

    # --- TABEL PREPROCESSING (DATA YANG SUDAH DINORMALISASI MASUK SINI) ---
    # Ini tabel yang dipakai Mesin untuk belajar (X1-X4 adalah data normalisasi)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS preprocessing (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            x1 REAL, x2 REAL, x3 REAL, x4 REAL, target REAL,
            is_train INTEGER DEFAULT 1
        )
    ''')

    # --- TABEL HASIL PREDIKSI ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prediksi_hasil (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tahun INTEGER, bulan INTEGER, minggu INTEGER, 
            nilai_prediksi REAL,
            nilai_norm REAL, 
            tanggal_prediksi TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # ISI DATA DEFAULT PENTING
    # Kita kunci nilai Min-Max default agar sistem tidak error saat pertama jalan
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('min_omzet', 740000.0)")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('max_omzet', 123806250.0)")
    
    # Isi Bobot Awal (Acak/Default)
    cursor.execute('''
        INSERT OR IGNORE INTO bobot_ann (id, v1, v2, v3, v4, v5, v6, v7, v8, w1, w2, bias_h1, bias_h2, bias_output)
        VALUES (1, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.1, 0.1, 0.1)
    ''')

    conn.commit()
    conn.close()
    print("--- DATABASE SUKSES DIINISIALISASI ---")

if __name__ == "__main__":
    init_db()