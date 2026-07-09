import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# =====================================================
# KONFIGURASI HALAMAN
# =====================================================

st.set_page_config(
    page_title="Dashboard Analisis Film IMDb",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>

/* Background utama */
.stApp{
    background-color:#0F172A;
}

/* Sidebar */
section[data-testid="stSidebar"]{
    background:#111827;
}

/* Warna tulisan */
h1,h2,h3,h4,h5,h6,p,label{
    color:white;
}

/* Metric Card */
div[data-testid="metric-container"]{
    background:linear-gradient(135deg,#1E293B,#334155);
    border:1px solid #475569;
    padding:18px;
    border-radius:18px;
    box-shadow:0px 6px 15px rgba(0,0,0,.35);
}

/* Dataframe */
div[data-testid="stDataFrame"]{
    border-radius:15px;
}

/* Tombol */
.stButton>button{
    border-radius:12px;
}

/* Expander */
.streamlit-expanderHeader{
    font-size:18px;
    font-weight:bold;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# HEADER
# =====================================================

st.markdown("""

<div style="
background:linear-gradient(90deg,#0F172A,#1E293B,#334155);
padding:30px;
border-radius:18px;
text-align:center;
box-shadow:0px 8px 20px rgba(0,0,0,.35);
">

<h1 style="color:white;">
🎬 Dashboard Analisis Film IMDb
</h1>

<p style="font-size:18px;color:#CBD5E1;">
Visualisasi Interaktif Data Film IMDb
<br>
Menggunakan Python • Streamlit • Plotly
</p>

</div>

""", unsafe_allow_html=True)

st.write("")

# ==========================================
# 2. LOAD DATA & AUTOMATIC CLEANING
# ==========================================
@st.cache_data
def load_and_preprocess_data():
    df = pd.read_csv("imdb_bersih.csv")

    if 'release_year' in df.columns:
        df['release_year'] = pd.to_numeric(df['release_year'], errors='coerce')
        df = df.dropna(subset=['release_year'])
        df['release_year'] = df['release_year'].astype(int)

    df['duration'] = pd.to_numeric(df['duration'], errors='coerce').fillna(df['duration'].median()).astype(int)
    df['income'] = pd.to_numeric(df['income'], errors='coerce').fillna(0).astype(int)
    df['votes'] = pd.to_numeric(df['votes'], errors='coerce').fillna(0).astype(int)
    df['score'] = pd.to_numeric(df['score'], errors='coerce').fillna(df['score'].median())

    return df

df = load_and_preprocess_data()

# ==========================================
# 3. SIDEBAR FILTER (INTERAKTIF)
# ==========================================
st.sidebar.markdown("""
# 🎯 Filter Dashboard

Silakan gunakan filter di bawah ini untuk
menampilkan data film sesuai kebutuhan.
""")

st.sidebar.markdown("---")

# Filter Slider Tahun Rilis (Dipastikan bertipe Integer)
min_year = int(df["release_year"].min())
max_year = int(df["release_year"].max())
selected_years = st.sidebar.slider(
    "Rentang Tahun Rilis",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# Filter Multiselect Genre Film
all_genres = sorted(df["genre"].dropna().unique())
selected_genres = st.sidebar.multiselect(
    "Pilih Genre Film",
    all_genres,
    default=all_genres
)

st.sidebar.markdown("---")

st.sidebar.success(f"""
📅 Tahun

{selected_years[0]} - {selected_years[1]}

🎭 Genre dipilih

{len(selected_genres)} Genre
""")

# Menjalankan proses filtering data berdasarkan input user
df_filtered = df[
    (df["release_year"] >= selected_years[0]) &
    (df["release_year"] <= selected_years[1]) &
    (df["genre"].isin(selected_genres))
]

# ==========================================
# 4. STRUKTUR UTAMA DASHBOARD (TAB-BASED)
# ==========================================
tab1, tab2, tab3 = st.tabs(["📊 Dashboard Utama", "🔍 Analisis Data (EDA)", "📋 Preview Dataset"])

# ------------------------------------------
# TAB 1: DASHBOARD UTAMA
# ------------------------------------------
with tab1:
    # 4.1 KPI Section / Ringkasan Data Utama
    st.markdown("""
## 📊 Ringkasan Dashboard

Ringkasan statistik utama berdasarkan filter yang dipilih.
""")
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    with kpi1:
        st.metric("🎬 Total Film", f"{len(df_filtered)} Judul")
    with kpi2:
        mean_score = df_filtered["score"].mean() if len(df_filtered) > 0 else 0
        st.metric("⭐ Rata-rata Skor", f"{mean_score:.2f} / 10")
    with kpi3:
        total_votes = df_filtered["votes"].sum()
        st.metric("👍 Total Votes", f"{total_votes:,}")
    with kpi4:
        total_income = df_filtered["income"].sum()
        st.metric("💰 Total Pendapatan", f"${total_income:,}")
    
    st.write("")
    st.markdown("---")
    
    # 4.2 Baris Grafik Utama
    col_g1, col_g2 = st.columns(2)
    
    with col_g1:
        # Grafik Top 10 Film Berdasarkan Rating
        top_10_movies = df_filtered.sort_values(by="score", ascending=False).head(10)
        fig_top_movie = px.bar(
            top_10_movies,
            x="score",
            y="original_title",
            orientation="h",
            color="score",
            title="🏆 Top 10 Film Berdasarkan Rating IMDb",
            color_continuous_scale="Plotly3",
            labels={"score": "Skor IMDb", "original_title": "Judul Film"}
        )
        fig_top_movie.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_top_movie, use_container_width=True)
        
    with col_g2:
        # Grafik Tren Perkembangan Jumlah Film per Tahun
        movies_trend = df_filtered.groupby("release_year").size().reset_index(name="jumlah_film")
        fig_trend = px.line(
            movies_trend,
            x="release_year",
            y="jumlah_film",
           title="📈 Jumlah Film Berdasarkan Tahun Rilis",
            markers=True,
            labels={"release_year": "Tahun Rilis", "jumlah_film": "Jumlah Film"}
        )
        fig_trend.update_xaxes(type='category') # Memaksa sumbu x membaca tahun sebagai kategori utuh (bukan desimal)
        st.plotly_chart(fig_trend, use_container_width=True)
        
    # 4.3 Baris Grafik Sekunder
    col_g3, col_g4, col_g5 = st.columns(3)
    
    with col_g3:
        # Proporsi Negara Produksi Terbanyak
        country_data = df_filtered["country"].value_counts().head(6).reset_index()
        country_data.columns = ["Negara", "Jumlah"]
        fig_country = px.pie(
            country_data,
            names="Negara",
            values="Jumlah",
            title="🌍 Top Negara Produksi Film",
            hole=0.4
        )
        st.plotly_chart(fig_country, use_container_width=True)
        
    with col_g4:
        # Bar Chart Kombinasi Genre Terbanyak
        genre_data = df_filtered["genre"].value_counts().head(10).reset_index()
        genre_data.columns = ["Genre", "Jumlah"]
        fig_genre = px.bar(
            genre_data,
            x="Jumlah",
            y="Genre",
            orientation="h",
           title="🎭 Distribusi Genre Film",
            color="Jumlah",
            color_continuous_scale="Viridis"
        )
        fig_genre.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_genre, use_container_width=True)
        
    with col_g5:
        # Bar Chart Top 10 Sutradara Terbanyak
        director_data = df_filtered["director"].value_counts().head(10).reset_index()
        director_data.columns = ["Sutradara", "Jumlah Film"]
        fig_director = px.bar(
            director_data,
            x="Jumlah Film",
            y="Sutradara",
            orientation="h",
            title="🎬 Top 10 Sutradara Populer",
            color="Jumlah Film",
            color_continuous_scale="Cividis"
        )
        fig_director.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_director, use_container_width=True)

# ------------------------------------------
# TAB 2: EXPLORATORY DATA ANALYSIS (EDA) - Sesuai Bab 4.2 Laporan
# ------------------------------------------
with tab2:
    st.subheader("📊 Statistik dan Distribusi Lanjutan (EDA)")
    st.markdown("Bagian ini menampilkan visualisasi tingkat lanjut yang digunakan untuk menganalisis karakteristik data secara mendalam.")
    
    col_eda1, col_eda2 = st.columns(2)
    
    with col_eda1:
        # 1. Histogram Distribusi Skor (Bab 4.2.1 di Laporan)
        fig_hist = px.histogram(
            df_filtered,
            x="score",
            nbins=12,
            title="📊 Histogram Distribusi Skor Rating Film",
            marginal="rug",
            color_discrete_sequence=['#4B6584'],
            labels={"score": "Skor Rating"}
        )
        st.plotly_chart(fig_hist, use_container_width=True)
        
    with col_eda2:
        # 2. Scatter Plot: Hubungan Score vs Votes (Bab 4.2.3 & 4.2.5 di Laporan)
        fig_scatter = px.scatter(
            df_filtered,
            x="votes",
            y="score",
            size="income",
            color="release_year",
            hover_name="original_title",
            title="🌌 Scatter Plot Hubungan Skor, Votes, dan Pendapatan",
            labels={"votes": "Jumlah Votes", "score": "Skor Rating", "release_year": "Tahun Rilis"},
            color_continuous_scale="Viridis"
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
    st.markdown("---")
    col_eda3, col_eda4 = st.columns(2)
    
    with col_eda3:
        # 3. Box-plot untuk Analisis Outlier (Bab 4.2.2 di Laporan)
        box_option = st.selectbox("Pilih Variabel Analisis Outlier (Boxplot):", ["score", "duration", "votes", "income"])
        fig_box = px.box(
            df_filtered,
            y=box_option,
            title=f"📦 Box-plot Deteksi Outlier Variabel: {box_option.capitalize()}",
            color_discrete_sequence=['#EA2027'],
            points="all"
        )
        st.plotly_chart(fig_box, use_container_width=True)
        
    with col_eda4:
        # 4. Heatmap Korelasi Antar Variabel Numerik (Bab 4.2.3 di Laporan)
        numeric_cols = ["score", "votes", "income", "duration", "release_year"]
        corr_matrix = df_filtered[numeric_cols].corr()
        
        fig_heatmap = go.Figure(
            data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns,
                y=corr_matrix.columns,
                text=np.round(corr_matrix.values, 2),
                texttemplate="%{text}",
                colorscale="RdBu_r",
                zmin=-1, zmax=1
            )
        )
        fig_heatmap.update_layout(title="🔥 Matriks Korelasi Koefisien (Pearson) Antar Variabel Numerik")
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
    st.markdown("---")
    # 5. Violin Plot Score Berdasarkan Content Rating (Bab 4.2.4 di Laporan)
    fig_violin = px.violin(
        df_filtered,
        x="content_rating",
        y="score",
        box=True,
        points="all",
        title="🎻 Violin Plot Distribusi Skor Berdasarkan Kategori Umur (Content Rating)",
        color="content_rating",
        labels={"content_rating": "Content Rating", "score": "Skor Rating"}
    )
    st.plotly_chart(fig_violin, use_container_width=True)

# ------------------------------------------
# TAB 3: DATA MENTAH
# ------------------------------------------
with tab3:
    st.subheader("📋 Seluruh Data Film Hasil Filter")
    st.markdown("Gunakan tabel di bawah ini untuk melihat detail data mentah secara spesifik atau melakukan ekspor data.")
    
    # Menampilkan dataframe interaktif terfilter
    st.dataframe(df_filtered, use_container_width=True)
    
    # Penutup info pengerjaan tugas UAS
    st.markdown("---")
    st.info("💡 **Petunjuk Penggunaan:** Gunakan panel filter di sebelah kiri (Sidebar) untuk menyaring data berdasarkan tahun dan genre secara dinamis.")

    st.markdown("---")

st.markdown("""
<div style='text-align:center;color:#94A3B8;font-size:15px;'>

🎬 Dashboard Analisis Film IMDb

Dibuat menggunakan
<b>Python</b> • <b>Streamlit</b> • <b>Pandas</b> • <b>Plotly</b>

</div>
""", unsafe_allow_html=True)