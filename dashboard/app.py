import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

# ==========================================
# 1. KONFIGURASI HALAMAN & CUSTOM CSS
# ==========================================
st.set_page_config(page_title="Soil Moisture Dashboard", page_icon="🌱", layout="wide", initial_sidebar_state="expanded")

# Injeksi Custom CSS untuk mempercantik UI
st.markdown("""
<style>
    /* Mengubah warna background header aplikasi */
    .main-header {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        text-align: center;
        color: #2E7D32;
        font-weight: 800;
        margin-bottom: 0px;
        padding-bottom: 0px;
    }
    .sub-header {
        text-align: center;
        color: #666;
        font-size: 1.1rem;
        margin-top: -10px;
        margin-bottom: 30px;
    }
    /* Mempercantik kartu metrik (st.metric) */
    [data-testid="stMetricValue"] {
        font-size: 2.5rem;
        color: #1B5E20;
        font-weight: bold;
    }
    [data-testid="stMetricLabel"] {
        font-size: 1.2rem;
        color: #555;
    }
    /* Merapikan jarak block */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. JUDUL UTAMA (HERO SECTION)
# ==========================================
st.markdown("<h1 class='main-header'>🌱 Smart Farming Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-header'>Data Lifecycle Management - Soil Moisture Analysis</p>", unsafe_allow_html=True)
st.divider()

# ==========================================
# 3. FUNGSI UNTUK LOAD DATA
# ==========================================
@st.cache_data
def load_data():
    file_path = 'data/processed/soil_moisture_clean.csv'
    if not os.path.exists(file_path):
        file_path = '../data/processed/soil_moisture_clean.csv'
        
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
        
        time_col = None
        for col in ['Date', 'Time', 'Timestamp', 'datetime', 'date']:
            if col in df.columns:
                time_col = col
                break
                
        if time_col:
            df[time_col] = pd.to_datetime(df[time_col])
            df = df.sort_values(by=time_col)
            
        return df, time_col
    else:
        return None, None

df, time_col = load_data()

if df is None:
    st.error("⚠️ File `soil_moisture_clean.csv` tidak ditemukan. Pastikan file ada di folder `data/processed/`.")
    st.stop()

num_cols = df.select_dtypes(include=[np.number]).columns.tolist()

# ==========================================
# 4. SIDEBAR NAVIGASI AESTHETIC
# ==========================================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2917/2917995.png", width=100) # Ikon ilustrasi tanaman
    st.markdown("## 🧭 Navigasi Menu")
    menu = st.radio("", ["Data Overview", "Visualisasi", "Data Quality"], label_visibility="collapsed")
    
    st.markdown("---")
    st.markdown("**Informasi Dataset:**")
    st.markdown("🌍 Sumber: Kaggle\n\n💧 Topik: Soil Moisture\n\n📌 Status: Cleaned")
    
    st.markdown("---")
    st.caption("Dibuat untuk Tugas 2 DLM 🚀")

# ==========================================
# 5. KONTEN UTAMA BERDASARKAN MENU
# ==========================================

# --- MENU 1: DATA OVERVIEW ---
if menu == "Data Overview":
    st.header("📋 Data Overview", divider="green")
    
    # Menampilkan summary di bagian atas menggunakan st.columns
    col1, col2, col3 = st.columns(3)
    col1.metric(label="Total Baris Data", value=f"{df.shape[0]:,}")
    col2.metric(label="Total Kolom", value=f"{df.shape[1]}")
    col3.metric(label="Sensor Kelembaban", value=f"{len(num_cols)}")
    
    st.write("") # spasi
    
    st.subheader("Data Preview (5 Baris Pertama)")
    # Mempercantik tampilan dataframe dengan gradient warna (heatmap-like di tabel)
    styled_df = df.head().style.background_gradient(cmap='Greens', subset=num_cols)
    st.dataframe(styled_df, use_container_width=True)
    
    with st.expander("Klik untuk melihat Statistik Deskriptif Lengkap"):
        st.dataframe(df.describe().T.style.highlight_max(axis=0, color='#c8e6c9'), use_container_width=True)

# --- MENU 2: VISUALISASI ---
elif menu == "Visualisasi":
    st.header("📊 Analitik Kelembaban Tanah", divider="green")
    
    # Memilih sensor untuk divisualisasikan agar tidak terlalu ramai
    selected_sensors = num_cols[:4] if len(num_cols) >= 4 else num_cols
    
    # Plot 1: Tren Time Series
    if time_col:
        st.subheader("📈 Tren Seiring Waktu")
        fig_ts = px.line(df, x=time_col, y=selected_sensors, 
                         color_discrete_sequence=px.colors.sequential.Greens_r)
        
        # Percantik layout grafik
        fig_ts.update_layout(
            template='plotly_white',
            hovermode='x unified',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            xaxis_title="Waktu", yaxis_title="Kelembaban (%)",
            margin=dict(l=0, r=0, t=30, b=0)
        )
        st.plotly_chart(fig_ts, use_container_width=True)
    else:
        st.info("Tidak ada kolom waktu untuk menampilkan grafik Time Series.")

    st.write("---")
    
    # Membagi layout menjadi 2 kolom
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📦 Distribusi Data")
        # Mengganti boxplot biasa dengan warna yg lebih solid
        fig_box = px.box(df, y=selected_sensors, color_discrete_sequence=['#43A047'])
        fig_box.update_layout(template='plotly_white', xaxis_title="Sensor Kedalaman", yaxis_title="Kelembaban (%)")
        st.plotly_chart(fig_box, use_container_width=True)
        
    with col2:
        st.subheader("🔥 Korelasi Antar Sensor")
        # Menggunakan Plotly untuk Heatmap agar lebih aesthetic & interaktif dibanding Seaborn
        corr_matrix = df[selected_sensors].corr().round(2)
        fig_corr = px.imshow(corr_matrix, text_auto=True, aspect="auto",
                             color_continuous_scale='Greens')
        fig_corr.update_layout(template='plotly_white')
        st.plotly_chart(fig_corr, use_container_width=True)
        
    st.write("---")
    
    # Fitur Alert Threshold interaktif yg lebih menarik
    st.subheader("⚠️ Sistem Peringatan Irigasi (Alert)")
    st.write("Tentukan batas minimum kelembaban tanah. Jika nilai aktual berada di bawah batas ini, sistem akan memicu peringatan kekeringan.")
    
    col_slide, col_warn = st.columns([1, 2])
    with col_slide:
        threshold = st.slider("Batas Kritis (%)", min_value=0.0, max_value=50.0, value=15.0, step=0.5)
        col_to_check = selected_sensors[0]
        
    low_moisture = df[df[col_to_check] < threshold]
    
    with col_warn:
        if not low_moisture.empty:
            st.error(f"**PERINGATAN!** Terdeteksi **{len(low_moisture)}** kejadian tanah kering (Sensor: {col_to_check} < {threshold}%). Diperlukan irigasi segera!")
            with st.expander("Lihat Detail Kejadian"):
                if time_col:
                    st.dataframe(low_moisture[[time_col, col_to_check]].head(10), use_container_width=True)
        else:
            st.success(f"**STATUS AMAN:** Seluruh area memiliki kelembaban di atas {threshold}%. Tidak ada peringatan aktif.")

# --- MENU 3: DATA QUALITY ---
elif menu == "Data Quality":
    st.header("🛡️ Metrik Tata Kelola Data (Governance)", divider="green")
    
    total_cells = df.size
    total_rows = len(df)
    
    # Kalkulasi
    missing_values = df.isnull().sum().sum()
    completeness = 100 - ((missing_values / total_cells) * 100)
    
    invalid_data = sum([len(df[(df[col] < 0) | (df[col] > 100)]) for col in num_cols])
    accuracy = 100 - ((invalid_data / total_cells) * 100)
    
    if time_col:
        max_date = df[time_col].max()
        min_date_for_timeliness = max_date - pd.Timedelta(days=30)
        data_30_days = len(df[df[time_col] >= min_date_for_timeliness])
        timeliness_score = (data_30_days / total_rows) * 100
        timeliness_text = f"{timeliness_score:.2f}%"
    else:
        timeliness_score = 0
        timeliness_text = "N/A"
    
    # Visualisasi Metrik dengan Progress Bar Custom
    st.write("Berikut adalah evaluasi kualitas dari dataset `soil_moisture_clean.csv`:")
    
    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.metric("Completeness", f"{completeness:.1f}%", delta="Sempurna" if completeness == 100 else "Kurang")
        st.progress(int(completeness) / 100)
        st.caption("Persentase data yang terisi (Tidak NaN).")
        
    with c2:
        st.metric("Accuracy", f"{accuracy:.1f}%", delta="Akurat" if accuracy == 100 else "Ada Anomali")
        st.progress(int(accuracy) / 100)
        st.caption("Data berada pada rentang sensor logis (0-100%).")
        
    with c3:
        st.metric("Timeliness", timeliness_text, delta="Aktual" if timeliness_score > 50 else "Usang", delta_color="normal" if timeliness_score > 50 else "inverse")
        if time_col:
            st.progress(int(timeliness_score) / 100)
        st.caption("Rasio ketersediaan data pada 30 hari terakhir.")
        
    st.write("---")
    st.info("💡 **Catatan Governance:** Dataset ini memiliki kualitas yang sangat memadai (Tier 1) untuk dilanjutkan ke proses *Machine Learning Modeling* (Prediksi Yield) berkat tingkat kelengkapan dan akurasi yang tinggi.")