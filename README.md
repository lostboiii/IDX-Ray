# 🛰️ IDX-Ray

**IDX-Ray** adalah aplikasi web screener dan penganalisis saham pintar khusus untuk pasar saham Indonesia (IHSG). Aplikasi ini memberikan analisis 360 derajat meliputi analisis **Teknikal**, **Fundamental**, dan **Foreign Flow** untuk membantu trader dan investor membuat keputusan berdasarkan data.

## 🌟 Fitur Utama
1. **Multi-Dimensional Scoring**: Menilai setiap saham dalam skala 0-100 menggunakan bobot algoritma:
   - **Analisis Teknikal (35%)**: Mendeteksi trend, momentum (RSI, MACD), Volatilitas (Bollinger Bands), dan Sinyal Crossover (SMA/EMA).
   - **Analisis Fundamental (35%)**: Menilai kesehatan finansial dari valuasi murah (PER, PBV), profitabilitas (ROE, ROA), hutang (DER), hingga Dividend Yield. Lengkap dengan deteksi Harga Wajar (Graham Number).
   - **Foreign Flow (30%)**: Mendeteksi aliran dana masuk atau keluar oleh investor asing untuk melihat bias pergerakan harga.
2. **Interactive Screener**: Cari dan saring saham berdasarkan sektor, batas minimal skor, atau gunakan Preset cepat seperti "Saham Murah (Value Picks)", "Tren Naik", atau "Diborong Asing".
3. **Detail Saham & Charting**: Lihat chart Candlestick lengkap dengan indikator Support, Resistance, dan Pivot Point harian. Serta grafik bar *Net Foreign Buy/Sell*.
4. **Watchlist Pribadi**: Simpan saham incaranmu ke dalam daftar favorit.

## 🚀 Cara Menjalankan Secara Lokal (Local Setup)

### 1. Persiapan Environment
Pastikan Anda sudah menginstall Python 3.9 atau lebih baru.
```bash
# Clone atau download repository ini
# Masuk ke dalam direktori aplikasi
cd IDX-Ray  # Atau folder tempat Anda menyimpan project

# (Opsional tapi sangat disarankan) Buat Virtual Environment
python -m venv venv
venv\Scripts\activate  # Untuk pengguna Windows
```

### 2. Install Dependensi
```bash
pip install -r requirements.txt
```

### 3. Jalankan Aplikasi
```bash
streamlit run app.py
```
Aplikasi akan otomatis terbuka di browser melalui alamat `http://localhost:8501`.

Aplikasi ini memaksimalkan penggunaan analisis **Teknikal Volume Profil / Price Action** serta **Analisis Valuasi & Laporan Keuangan** publik via Yahoo Finance.

## 🛠️ Stack Teknologi
- **UI & Web Server**: Streamlit
- **Data Source**: yfinance (Yahoo Finance API)
- **Data Processing**: Pandas, NumPy
- **Charting**: Plotly

Aplikasi ini *Open-Source* dan dibuat untuk tujuan Edukasi & Riset. Bukan merupakan paksaan atau saran beli/jual investasi.
