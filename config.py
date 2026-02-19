import os

class Config:
    """
    Konfigurasi Global Sistem Prediksi ANN UPT K2 Surabaya.
    Menggunakan Class-based Config untuk kerapihan arsitektur.
    """
    
    # 1. PATH DASAR APLIKASI
    # Mengambil lokasi folder utama proyek secara otomatis
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

    # 2. KEAMANAN (SECRET KEY)
    # Digunakan oleh Flask untuk enkripsi session dan flashing messages
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'k2-surabaya-ann-secret-key-2024'

    # 3. KONFIGURASI DATABASE
    # Mengarahkan lokasi database ke folder database/k2_omzet.db
    DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'k2_omzet.db')

    # 4. MANAJEMEN UPLOAD FILE
    # Lokasi penyimpanan file Excel/CSV yang diupload user
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    ALLOWED_EXTENSIONS = {'xlsx', 'csv'}
    
    # Pastikan folder uploads ada saat aplikasi dijalankan
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

    # 5. PARAMETER GROUND TRUTH ANN (SESUAI EXCEL)
    # Nilai ini tidak boleh berubah karena menjadi acuan Normalisasi Min-Max
    ANN_MIN_OMZET = 740000.0
    ANN_MAX_OMZET = 123806250.0
    ANN_LEARNING_RATE = 0.2
    ANN_EPOCH_DEFAULT = 1

    # 6. PENGATURAN TAMPILAN
    # Nama instansi untuk ditampilkan di berbagai halaman
    APP_NAME = "UPT K2 SURABAYA"
    DEVELOPER_NAME = "Programmer Senior"

    # 7. DEBUG MODE
    # Ubah menjadi False jika aplikasi sudah siap dipublish (Production)
    DEBUG = True