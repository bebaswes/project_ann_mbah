import os
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

# Import Konfigurasi & Utils
from config import Config
from utils.database import Database
from utils.helper import format_rupiah

# Import Services
from services.data_service import DataService
from services.chart_service import ChartService
from services.prediction_service import PredictionService

# Import Preprocessing & Models
from preprocessing.normalize import MinMaxNormalizer
from preprocessing.timeseries import TimeSeriesGenerator
from models.weights import WeightManager

app = Flask(__name__)
app.config.from_object(Config)

# Inisialisasi Service secara Global
data_service = DataService()
chart_service = ChartService()
predict_service = PredictionService()
weight_manager = WeightManager()
normalizer = MinMaxNormalizer()

# =====================================================
# 1. ROUTE DASHBOARD
# =====================================================
@app.route('/')
def dashboard():
    stats = data_service.get_summary_stats()
    chart_data = chart_service.get_historical_line_chart()
    return render_template('dashboard.html', stats=stats, chart_data=chart_data)

# =====================================================
# 2. ROUTE INPUT DATA
# =====================================================
@app.route('/input')
def input_data():
    rows = data_service.get_all_data()
    return render_template('input_data.html', data_rows=rows)

@app.route('/upload', methods=['POST'])
def upload_file():
    file = request.files.get('file')
    if not file or file.filename == '':
        flash('Pilih file terlebih dahulu!', 'danger')
        return redirect(url_for('input_data'))

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(file_path)
    
    try:
        df = pd.read_excel(file_path) if file.filename.endswith('.xlsx') else pd.read_csv(file_path)
        success, msg = data_service.save_raw_data(df)
        if success:
            flash('Data berhasil diupload!', 'success')
        else:
            flash(msg, 'danger')
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
            
    return redirect(url_for('input_data'))

# =====================================================
# 3. ROUTE PREPROCESSING (TEMPAT MESIN BELAJAR)
# =====================================
@app.route('/preprocessing')
def preprocessing_view():
    db = Database()
    raw_data = data_service.get_all_data()
    
    # Normalisasi Real-time untuk Tampilan Tabel
    normalization_data = []
    for r in raw_data:
        normalization_data.append({
            'tahun': r['tahun'], 'bulan': r['bulan'], 'minggu': r['minggu'],
            'omzet': r['omzet'], 'normalized': normalizer.normalize(r['omzet'])
        })
    
    # UPDATE: Tambahkan kolom index ke-6 (is_train) agar HTML bisa membedakan warna baris
    patterns_db = db.execute_query("SELECT * FROM preprocessing ORDER BY id ASC")
    timeseries_data = [{'id': r[0], 'x1': r[1], 'x2': r[2], 'x3': r[3], 'x4': r[4], 'target': r[5], 'is_train': r[6]} for r in patterns_db]
    
    stats = data_service.get_summary_stats()
    max_val = float(db.execute_query("SELECT value FROM settings WHERE key='max_omzet'")[0][0] if db.execute_query("SELECT value FROM settings WHERE key='max_omzet'") else 123806250.0)

    # TAMBAHAN: Ambil rincian jumlah data Latih dan Uji dari Database
    train_count = db.execute_query("SELECT COUNT(*) FROM preprocessing WHERE is_train = 1")[0][0]
    test_count = db.execute_query("SELECT COUNT(*) FROM preprocessing WHERE is_train = 0")[0][0]

    return render_template('preprocessing.html', 
                           normalization_data=normalization_data,
                           timeseries_data=timeseries_data,
                           raw_count=stats['total_database'],
                           pattern_count=stats['total_patterns'],
                           train_count=train_count, # Kirim ke HTML
                           test_count=test_count,   # Kirim ke HTML
                           norm_count=len(normalization_data),
                           max_omzet=max_val,
                           has_weights=db.execute_query("SELECT COUNT(*) FROM bobot_ann")[0][0] > 0,
                           has_enough_data=len(raw_data) >= 5)

@app.route('/process-preprocessing', methods=['POST'])
def process_preprocessing():
    db = Database()
    raw_data = data_service.get_all_data()
    omzet_list = [r['omzet'] for r in raw_data]
    
    if len(omzet_list) < 10:
        flash('Data terlalu sedikit untuk melakukan split 80:20 (Minimal 10 baris).', 'warning')
        return redirect(url_for('preprocessing_view'))
    
    normalizer.fit(omzet_list) 
    normalized_list = [normalizer.normalize(val) for val in omzet_list]
    patterns = TimeSeriesGenerator(window_size=4).create_patterns(normalized_list)
    
    total_pola = len(patterns)
    split_idx = int(total_pola * 0.8)
    
    try:
        db.execute_query("DELETE FROM preprocessing", commit=True)
        
        query = "INSERT INTO preprocessing (x1, x2, x3, x4, target, is_train) VALUES (?, ?, ?, ?, ?, ?)"
        
        for i, p in enumerate(patterns):
            is_train = 1 if i < split_idx else 0
            db.execute_query(query, (p['x1'], p['x2'], p['x3'], p['x4'], p['target'], is_train), commit=True)
        
        predict_service.train_model(epochs=2000) 
        
        flash(f'Sukses! Terbentuk {total_pola} Pola (Latih: {split_idx}, Uji: {total_pola - split_idx})', 'success')
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('preprocessing_view'))

# =====================================================
# 4. ROUTE PREDIKSI (SINKRON DENGAN TAB NORMALISASI)
# =====================================================
@app.route('/prediction')
def prediction_view():
    db = Database()
    weights = weight_manager.load_weights()
    history = predict_service.get_prediction_history()
    last_result = predict_service.get_latest_result() 
    
    sel_thn = last_result['tahun'] if last_result else None
    sel_bln = last_result['bulan'] if last_result else None

    # AMBIL DATA NORMALISASI 12 BULAN (UNTUK GRID)
    all_months_norm = {} # Gunakan dictionary agar mudah dipetakan per bulan
    if sel_thn:
        res_norm = db.execute_query("SELECT bulan, minggu, nilai_norm FROM prediksi_hasil WHERE tahun=? ORDER BY bulan ASC, minggu ASC", (sel_thn,))
        
        if res_norm:
            for r in res_norm:
                bln, mng, val = r[0], r[1], r[2]
                if bln not in all_months_norm:
                    all_months_norm[bln] = []
                all_months_norm[bln].append(val)

    return render_template('prediction.html', 
                           weights=weights, 
                           prediction_history=history, 
                           result=last_result,
                           selected_tahun=sel_thn,
                           selected_bulan=sel_bln,
                           all_months_norm=all_months_norm) # <--- Kirim data grid

@app.route('/do-prediction', methods=['POST'])
def do_prediction():
    db = Database()
    tahun = int(request.form.get('tahun'))
    bulan = int(request.form.get('bulan'))
    
    success, result = predict_service.predict_future(tahun, bulan)
    
    if success:
        res_norm = db.execute_query("SELECT nilai_norm FROM prediksi_hasil WHERE tahun=? GROUP BY bulan ORDER BY bulan ASC", (tahun,))
        
        # PERBAIKAN: Tambahkan pengecekan 'if res_norm'
        all_months_norm = [r[0] for r in res_norm] if res_norm else []

        weights = weight_manager.load_weights()
        history = predict_service.get_prediction_history()
        
        flash(f'Prediksi periode {bulan}/{tahun} Berhasil!', 'success')
        return render_template('prediction.html', 
                               result=result, 
                               weights=weights, 
                               prediction_history=history,
                               selected_tahun=tahun,
                               selected_bulan=bulan,
                               all_months_norm=all_months_norm) # <--- Kirim data grid
    else:
        flash(result, 'danger')
        return redirect(url_for('prediction_view'))
# =====================================================
# 5. ROUTE GRAFIK
# =====================================================
@app.route('/chart')
def chart_view():
    # 1. Ambil daftar tahun yang tersedia di database (untuk dropdown filter)
    years_actual = chart_service.get_available_years()
    years_pred = chart_service.get_predicted_years()

    # --- FILTER GRAFIK 1 (TAHUNAN - 12 BULAN) ---
    # Default: Tahun aktual terbaru dan Tahun prediksi terbaru
    act_yr_annual = int(request.args.get('act_yr_annual', years_actual[0] if years_actual else 2024))
    pred_yr_annual = int(request.args.get('pred_yr_annual', years_pred[0] if years_pred else 2026))

    # --- FILTER GRAFIK 2 (MINGGUAN - 4 MINGGU) ---
    # Default: Tahun/Bulan aktual terbaru dan Tahun/Bulan prediksi terbaru
    act_yr_monthly = int(request.args.get('act_yr_monthly', years_actual[0] if years_actual else 2024))
    act_mo_monthly = int(request.args.get('act_mo_monthly', 1))
    
    pred_yr_monthly = int(request.args.get('pred_yr_monthly', years_pred[0] if years_pred else 2026))
    pred_mo_monthly = int(request.args.get('pred_mo_monthly', 1))

    # 2. Ambil Data dari Service (Tanpa Manipulasi)
    # Data 12 Bulan (Total per bulan)
    annual_data = chart_service.get_annual_comparison(act_yr_annual, pred_yr_annual)
    
    # Data 4 Minggu (Rincian per minggu)
    monthly_data = chart_service.get_monthly_comparison(
        act_yr_monthly, act_mo_monthly, 
        pred_yr_monthly, pred_mo_monthly
    )

    # 3. Kirim semua variabel ke chart.html
    return render_template('chart.html', 
                           # Data Grafik
                           annual_data=annual_data,
                           monthly_data=monthly_data,
                           
                           # Daftar Tahun Dropdown
                           years_actual=years_actual,
                           years_pred=years_pred,
                           
                           # State Filter (Agar pilihan dropdown tidak reset saat diklik)
                           act_yr_annual=act_yr_annual,
                           pred_yr_annual=pred_yr_annual,
                           act_yr_monthly=act_yr_monthly,
                           act_mo_monthly=act_mo_monthly,
                           pred_yr_monthly=pred_yr_monthly,
                           pred_mo_monthly=pred_mo_monthly)
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)