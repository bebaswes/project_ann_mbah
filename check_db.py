import sqlite3
import os

def check_database():
    """Cek isi database secara detail"""
    
    db_path = 'database/k2_omzet.db'
    
    if not os.path.exists(db_path):
        print("❌ Database tidak ditemukan!")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("=" * 60)
    print("📊 DATABASE CHECK - K2 OMSET ANN")
    print("=" * 60)
    
    # 1. CEK SEMUA TABEL
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = cursor.fetchall()
    
    print(f"\n📁 TABEL YANG ADA ({len(tables)}):")
    for table in tables:
        print(f"  • {table[0]}")
    
    # 2. CEK SETTINGS
    print("\n⚙️ SETTINGS:")
    cursor.execute("SELECT * FROM settings")
    settings = cursor.fetchall()
    for key, value in settings:
        print(f"  • {key}: {value}")
    
    # 3. CEK DATA OMSET (10 pertama)
    print("\n💰 DATA OMSET (10 terbaru):")
    cursor.execute("SELECT tahun, bulan, minggu, omzet FROM data_omzet ORDER BY id DESC LIMIT 10")
    omzet_data = cursor.fetchall()
    
    if omzet_data:
        for tahun, bulan, minggu, omzet in omzet_data:
            print(f"  • {tahun}-{bulan}-W{minggu}: Rp {omzet:,.0f}".replace(',', '.'))
    else:
        print("  ❌ Tidak ada data omzet")
    
    # 4. CEK PREPROCESSING (10 pertama)
    print("\n🔢 PREPROCESSING PATTERNS (10 pertama):")
    cursor.execute("SELECT id, x1, x2, x3, x4, target FROM preprocessing ORDER BY id LIMIT 10")
    patterns = cursor.fetchall()
    
    if patterns:
        for pid, x1, x2, x3, x4, target in patterns:
            # Cek jika ada NULL
            if x1 is None or x2 is None or x3 is None or x4 is None:
                print(f"  ⚠️ ID {pid}: X1={x1}, X2={x2}, X3={x3}, X4={x4}, TARGET={target}")
            else:
                print(f"  ✅ ID {pid}: X1={x1:.4f}, X2={x2:.4f}, X3={x3:.4f}, X4={x4:.4f}, TARGET={target:.4f}")
    else:
        print("  ❌ Tidak ada pola preprocessing")
    
    # 5. CEK BOBOT ANN
    print("\n🧠 BOBOT ANN:")
    cursor.execute("SELECT * FROM bobot_ann")
    weights = cursor.fetchall()
    
    if weights:
        row = weights[0]
        print(f"  ✅ Bobot tersedia (ID: {row[0]})")
        print(f"     V1-V4: {row[1]:.2f}, {row[2]:.2f}, {row[3]:.2f}, {row[4]:.2f}")
        print(f"     V5-V8: {row[5]:.2f}, {row[6]:.2f}, {row[7]:.2f}, {row[8]:.2f}")
        print(f"     W1-W2: {row[9]:.2f}, {row[10]:.2f}")
        print(f"     Bias: H1={row[11]}, H2={row[12]}, Out={row[13]}")
    else:
        print("  ❌ Tidak ada bobot")
    
    # 6. CEK PREDIKSI
    print("\n🔮 HASIL PREDIKSI (5 terbaru):")
    cursor.execute("SELECT tahun, bulan, minggu, nilai_prediksi FROM prediksi_hasil ORDER BY id DESC LIMIT 5")
    predictions = cursor.fetchall()
    
    if predictions:
        for tahun, bulan, minggu, prediksi in predictions:
            print(f"  • {tahun}-{bulan}-W{minggu}: Rp {prediksi:,.0f}".replace(',', '.'))
    else:
        print("  ❌ Belum ada prediksi")
    
    # 7. STATISTIK
    print("\n📈 STATISTIK:")
    cursor.execute("SELECT COUNT(*) FROM data_omzet")
    total_omzet = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM preprocessing")
    total_patterns = cursor.fetchone()[0]
    
    cursor.execute("SELECT MIN(omzet), MAX(omzet), AVG(omzet) FROM data_omzet")
    min_omzet, max_omzet, avg_omzet = cursor.fetchone()
    
    print(f"  • Total Data Omzet: {total_omzet}")
    print(f"  • Total Pola: {total_patterns}")
    print(f"  • Omzet Min: Rp {min_omzet:,.0f}".replace(',', '.'))
    print(f"  • Omzet Max: Rp {max_omzet:,.0f}".replace(',', '.'))
    print(f"  • Omzet Rata2: Rp {avg_omzet:,.0f}".replace(',', '.'))
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ CHECK SELESAI")
    print("=" * 60)

if __name__ == "__main__":
    check_database()