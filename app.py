from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

# ==========================================
# 1. KONFIGURASI HALAMAN & WEB APP UI (60-30-10)
# ==========================================
st.set_page_config(
    page_title="Geoaether Banyumas | Web Dashboard",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# 60% Latar (#F2F4F7) | 30% Kartu (#FFFFFF) | 10% Aksen Emerald (#163329 & #10B981)
st.markdown(
    """
<style>
    /* Sembunyikan header & padding bawaan Streamlit agar terasa seperti Web App */
    header[data-testid="stHeader"] {display: none;}
    .stApp {
        background-color: #F2F4F7;
        color: #1E293B;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2rem;
        max-width: 1440px;
    }
    /* Top Navbar Web App */
    .webapp-navbar {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 18px;
        padding: 12px 22px;
        margin-bottom: 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
    }
    .brand-logo {
        display: flex;
        align-items: center;
        gap: 10px;
        font-weight: 800;
        font-size: 1.1rem;
        color: #163329;
    }
    .brand-badge {
        background-color: #163329;
        color: #FFFFFF;
        width: 34px;
        height: 34px;
        border-radius: 10px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 1.05rem;
    }
    .status-pill {
        background-color: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    /* Bento Card (30%) */
    .bento-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 20px;
        padding: 20px;
        margin-bottom: 14px;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.03);
    }
    /* Hero Banner Gelap ala Video Referensi (10% Aksen Utama) */
    .hero-banner {
        background: linear-gradient(135deg, #163329 0%, #214B3C 100%);
        color: #FFFFFF;
        border-radius: 20px;
        padding: 24px 26px;
        margin-bottom: 14px;
        position: relative;
        overflow: hidden;
    }
    .hero-title {
        font-size: 1.55rem;
        font-weight: 700;
        line-height: 1.25;
        margin-bottom: 8px;
    }
    .hero-sub {
        font-size: 0.85rem;
        color: #D1FAE5;
        margin-bottom: 16px;
        max-width: 85%;
    }
    .hero-chip {
        display: inline-block;
        background-color: rgba(255, 255, 255, 0.14);
        color: #FFFFFF;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
    }
    /* KPI Stat Card */
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        color: #64748B;
        margin-bottom: 6px;
    }
    .kpi-big {
        font-size: 2.05rem;
        font-weight: 800;
        color: #0F172A;
        line-height: 1.1;
    }
    .kpi-delta {
        display: inline-block;
        margin-top: 8px;
        font-size: 0.76rem;
        font-weight: 600;
        color: #059669;
        background-color: #ECFDF5;
        padding: 3px 9px;
        border-radius: 999px;
    }
    /* Station Catalog Card (Halaman Katalog) */
    .station-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 18px;
        padding: 16px;
        margin-bottom: 12px;
        transition: all 0.2s ease;
    }
    .station-tag {
        background-color: #F1F5F9;
        color: #475569;
        font-size: 0.70rem;
        font-weight: 600;
        padding: 3px 8px;
        border-radius: 6px;
    }
    /* Styling Radio Button Navigasi agar terlihat seperti Menu Tab Web */
    div[data-testid="stRadio"] > div {
        background-color: #FFFFFF;
        padding: 6px 12px;
        border-radius: 14px;
        border: 1px solid #E5E7EB;
        gap: 12px;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ==========================================
# 2. MASTER DATA WILAYAH (27 KEC. BANYUMAS + SEKITAR)
# ==========================================
DAFTAR_WILAYAH = [
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Purwokerto & Kampus",
        "kecamatan": "Purwokerto Utara",
        "kelurahan": "Grendeng, Karangwangkal, Sumampir (Unsoed)",
        "lat": -7.4045,
        "lon": 109.2470,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Purwokerto & Kampus",
        "kecamatan": "Purwokerto Timur",
        "kelurahan": "Kranji, Sokanegara, Arcawinangun, Mersi",
        "lat": -7.4243,
        "lon": 109.2478,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Purwokerto & Kampus",
        "kecamatan": "Purwokerto Selatan",
        "kelurahan": "Berkoh, Teluk, Karangklesem, Tanjung",
        "lat": -7.4422,
        "lon": 109.2345,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Purwokerto & Kampus",
        "kecamatan": "Purwokerto Barat",
        "kelurahan": "Kober, Kedungwuluh, Rejasari, Bantarsoka",
        "lat": -7.4231,
        "lon": 109.2165,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Lereng Slamet (Utara)",
        "kecamatan": "Baturraden",
        "kelurahan": "Ketenger, Kemutug, Karangmangu",
        "lat": -7.3142,
        "lon": 109.2289,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Lereng Slamet (Utara)",
        "kecamatan": "Kedungbanteng",
        "kelurahan": "Kedungbanteng, Beji, Melung",
        "lat": -7.3814,
        "lon": 109.2012,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Lereng Slamet (Utara)",
        "kecamatan": "Sumbang",
        "kelurahan": "Sumbang, Tambaksogra, Limpakuwus",
        "lat": -7.3728,
        "lon": 109.2742,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Lereng Slamet (Utara)",
        "kecamatan": "Karanglewas",
        "kelurahan": "Karanglewas Kidul, Pasir Kulon, Tamansari",
        "lat": -7.4167,
        "lon": 109.1853,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Lereng Slamet (Utara)",
        "kecamatan": "Cilongok",
        "kelurahan": "Pernasidi, Cikidang, Panembangan",
        "lat": -7.4036,
        "lon": 109.1389,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Timur",
        "kecamatan": "Sokaraja",
        "kelurahan": "Sokaraja Tengah, Kulon, Wetan",
        "lat": -7.4569,
        "lon": 109.2931,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Timur",
        "kecamatan": "Kembaran",
        "kelurahan": "Dukuhwaluh (UMP), Ledug, Tambaksari",
        "lat": -7.4189,
        "lon": 109.2914,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Timur",
        "kecamatan": "Kalibagor",
        "kelurahan": "Kalibagor, Pajerukan, Wlahar Wetan",
        "lat": -7.4783,
        "lon": 109.3019,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Timur",
        "kecamatan": "Somagede",
        "kelurahan": "Somagede, Sokawera, Klinting",
        "lat": -7.5186,
        "lon": 109.3414,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Barat",
        "kecamatan": "Ajibarang",
        "kelurahan": "Ajibarang Wetan, Kulon, Pancasan",
        "lat": -7.4125,
        "lon": 109.0764,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Barat",
        "kecamatan": "Pekuncen",
        "kelurahan": "Banjaranyar, Cikawung, Kranggan",
        "lat": -7.3589,
        "lon": 109.0642,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Barat",
        "kecamatan": "Gumelar",
        "kelurahan": "Gumelar, Cihonje, Paningkaban",
        "lat": -7.3764,
        "lon": 108.9958,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Barat",
        "kecamatan": "Wangon",
        "kelurahan": "Wangon, Klapagading, Banteran",
        "lat": -7.5153,
        "lon": 109.0542,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Barat",
        "kecamatan": "Lumbir",
        "kelurahan": "Lumbir, Dermaji, Cingebul",
        "lat": -7.4561,
        "lon": 108.9631,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Barat",
        "kecamatan": "Purwojati",
        "kelurahan": "Purwojati, Karangmangu, Kaliputih",
        "lat": -7.4686,
        "lon": 109.1189,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Selatan",
        "kecamatan": "Jatilawang",
        "kelurahan": "Tunjung, Margasana, Tinggarjaya",
        "lat": -7.5358,
        "lon": 109.1181,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Selatan",
        "kecamatan": "Patikraja",
        "kelurahan": "Notog, Patikraja, Kedungrandu",
        "lat": -7.4792,
        "lon": 109.2186,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Selatan",
        "kecamatan": "Rawalo",
        "kelurahan": "Rawalo, Tambaknegara, Menganti",
        "lat": -7.5364,
        "lon": 109.1825,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Selatan",
        "kecamatan": "Kebasen",
        "kelurahan": "Gambarsari, Mandirancan, Tumiyang",
        "lat": -7.5394,
        "lon": 109.2267,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Selatan",
        "kecamatan": "Banyumas",
        "kelurahan": "Sudagaran, Kejawar, Kedunguter",
        "lat": -7.5150,
        "lon": 109.2942,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Selatan",
        "kecamatan": "Kemranjen",
        "kelurahan": "Kecila, Sibalung, Sirau",
        "lat": -7.5681,
        "lon": 109.2983,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Selatan",
        "kecamatan": "Sumpiuh",
        "kelurahan": "Kebokura, Kradenan, Sumpiuh",
        "lat": -7.6114,
        "lon": 109.3622,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "klaster": "Banyumas Selatan",
        "kecamatan": "Tambak",
        "kelurahan": "Kamulyan, Pesantren, Gumelar Lor",
        "lat": -7.6169,
        "lon": 109.4153,
    },
    {
        "kabupaten": "Kabupaten Cilacap",
        "klaster": "Kabupaten Tetangga",
        "kecamatan": "Cilacap Kota",
        "kelurahan": "Sidakaya, Donan, Teluk Penyu",
        "lat": -7.7269,
        "lon": 109.0094,
    },
    {
        "kabupaten": "Kabupaten Cilacap",
        "klaster": "Kabupaten Tetangga",
        "kecamatan": "Kroya",
        "kelurahan": "Kroya, Bajing, Sampang",
        "lat": -7.6286,
        "lon": 109.2458,
    },
    {
        "kabupaten": "Kabupaten Tegal",
        "klaster": "Kabupaten Tetangga",
        "kecamatan": "Slawi",
        "kelurahan": "Pakembaran, Procot, Kudaile",
        "lat": -6.9822,
        "lon": 109.1364,
    },
    {
        "kabupaten": "Kota Tegal",
        "klaster": "Kabupaten Tetangga",
        "kecamatan": "Tegal Barat",
        "kelurahan": "Kejambon, Panggung, Tegalsari",
        "lat": -6.8694,
        "lon": 109.1402,
    },
    {
        "kabupaten": "Kabupaten Brebes",
        "klaster": "Kabupaten Tetangga",
        "kecamatan": "Bumiayu",
        "kelurahan": "Bumiayu, Dukuhturi, Kalierang",
        "lat": -7.2564,
        "lon": 109.0067,
    },
    {
        "kabupaten": "Kabupaten Purbalingga",
        "klaster": "Kabupaten Tetangga",
        "kecamatan": "Purbalingga Kota",
        "kelurahan": "Purbalingga Lor, Kidul, Kalimanah",
        "lat": -7.3881,
        "lon": 109.3639,
    },
    {
        "kabupaten": "Kabupaten Banjarnegara",
        "klaster": "Kabupaten Tetangga",
        "kecamatan": "Banjarnegara Kota",
        "kelurahan": "Krandegan, Kutabanjarnegara",
        "lat": -7.3961,
        "lon": 109.6964,
    },
    {
        "kabupaten": "Kabupaten Kebumen",
        "klaster": "Kabupaten Tetangga",
        "kecamatan": "Gombong",
        "kelurahan": "Gombong, Wonokriyo, Sempor",
        "lat": -7.6069,
        "lon": 109.5142,
    },
]


# ==========================================
# 3. FUNGSI PENARIK DATA REAL-TIME & CACHING
# ==========================================
@st.cache_data(
    ttl=1800, show_spinner="Menghubungkan stasiun cuaca Banyumas Raya..."
)
def fetch_realtime_weather():
  url = "https://api.open-meteo.com/v1/forecast"
  lats = ",".join(str(x["lat"]) for x in DAFTAR_WILAYAH)
  lons = ",".join(str(x["lon"]) for x in DAFTAR_WILAYAH)

  params = {
      "latitude": lats,
      "longitude": lons,
      "current": [
          "temperature_2m",
          "relative_humidity_2m",
          "precipitation",
          "wind_speed_10m",
          "wind_gusts_10m",
          "surface_pressure",
      ],
      "hourly": [
          "temperature_2m",
          "relative_humidity_2m",
          "precipitation",
      ],
      "daily": [
          "temperature_2m_max",
          "temperature_2m_min",
          "precipitation_sum",
      ],
      "timezone": "Asia/Jakarta",
      "past_days": 2,
      "forecast_days": 7,
  }

  res = requests.get(url, params=params, timeout=30)
  res.raise_for_status()
  responses = res.json()

  curr_rows, hour_rows, daily_rows = [], [], []
  for lok, data in zip(DAFTAR_WILAYAH, responses):
    c = data["current"]
    hujan = c["precipitation"]
    suhu = c["temperature_2m"]
    if hujan >= 4.0:
      kondisi, ikon = "Hujan Lebat", "⛈️"
    elif hujan >= 0.3:
      kondisi, ikon = "Hujan Ringan", "🌦️"
    elif c["relative_humidity_2m"] >= 85:
      kondisi, ikon = "Berawan Lembap", "☁️"
    elif suhu >= 31.0:
      kondisi, ikon = "Cerah Terik", "☀️"
    else:
      kondisi, ikon = "Cerah Berawan", "⛅"

    curr_rows.append({
        "kabupaten": lok["kabupaten"],
        "klaster": lok["klaster"],
        "kecamatan": lok["kecamatan"],
        "kelurahan": lok["kelurahan"],
        "lat": lok["lat"],
        "lon": lok["lon"],
        "suhu": suhu,
        "kelembapan": c["relative_humidity_2m"],
        "hujan": hujan,
        "angin": c["wind_speed_10m"],
        "gust": c["wind_gusts_10m"],
        "tekanan": c["surface_pressure"],
        "kondisi": kondisi,
        "ikon": ikon,
    })

    h = data["hourly"]
    hour_rows.append(
        pd.DataFrame({
            "waktu": h["time"],
            "kabupaten": lok["kabupaten"],
            "kecamatan": lok["kecamatan"],
            "suhu_c": h["temperature_2m"],
            "kelembapan": h["relative_humidity_2m"],
            "hujan_mm": h["precipitation"],
        })
    )

    d = data["daily"]
    daily_rows.append(
        pd.DataFrame({
            "tanggal": d["time"],
            "kecamatan": lok["kecamatan"],
            "suhu_max": d["temperature_2m_max"],
            "suhu_min": d["temperature_2m_min"],
            "hujan_total": d["precipitation_sum"],
        })
    )

  df_curr = pd.DataFrame(curr_rows)
  df_hour = pd.concat(hour_rows, ignore_index=True)
  df_hour["waktu"] = pd.to_datetime(df_hour["waktu"])
  df_hour.dropna(inplace=True)

  df_daily = pd.concat(daily_rows, ignore_index=True)
  df_daily["tanggal"] = pd.to_datetime(df_daily["tanggal"])

  sync_str = datetime.now().strftime("%d %b %Y • %H:%M WIB")
  return df_curr, df_hour, df_daily, sync_str


try:
  df_curr, df_hour, df_daily, sync_str = fetch_realtime_weather()
except Exception as e:
  st.error(f"❌ Gagal memuat data API Open-Meteo: {e}")
  st.stop()

now_wib = pd.Timestamp.now(tz="Asia/Jakarta").tz_localize(None).floor("h")

# ==========================================
# 4. TOP NAVIGATION BAR (WEB PAGE HEADER)
# ==========================================
st.markdown(
    f'<div class="webapp-navbar">'
    '<div class="brand-logo"><span class="brand-badge">🌿</span>'
    "<span>Geoaether Banyumas</span></div>"
    f'<div class="status-pill">● Live Open-Meteo API • {sync_str}</div>'
    "</div>",
    unsafe_allow_html=True,
)

# MENU HALAMAN (MULTI-PAGE VIEW SWITCHER ALA VIDEO REFERENSI)
nav_col1, nav_col2 = st.columns([3.2, 0.8])
with nav_col1:
  halaman_aktif = st.radio(
      "Navigasi Halaman",
      [
          "📊 Dashboard Overview",
          "🎯 Seleksi & Analisis Wilayah",
          "🗂️ Katalog Stasiun & Data",
      ],
      horizontal=True,
      label_visibility="collapsed",
  )
with nav_col2:
  if st.button("🔄 Refresh API", width="stretch"):
    st.cache_data.clear()
    st.rerun()

# ==========================================
# 5. PANEL FILTER INTERAKTIF TERPADU (SELECTION BAR)
# ==========================================
with st.container():
  f1, f2, f3 = st.columns([1.2, 1.2, 1.3], gap="small")
  with f1:
    opsi_kab = ["Kabupaten Banyumas", "Semua Wilayah (35 Titik)"] + sorted([
        k for k in df_curr["kabupaten"].unique() if k != "Kabupaten Banyumas"
    ])
    pilih_kab = st.selectbox("1️⃣ Pilih Kabupaten / Kota", opsi_kab, index=0)

  if pilih_kab == "Semua Wilayah (35 Titik)":
    df_scope = df_curr
  else:
    df_scope = df_curr[df_curr["kabupaten"] == pilih_kab]

  with f2:
    opsi_klaster = ["Semua Klaster"] + sorted(
        df_scope["klaster"].unique().tolist()
    )
    pilih_klaster = st.selectbox(
        "2️⃣ Filter Klaster Mikroklimat", opsi_klaster, index=0
    )

  if pilih_klaster != "Semua Klaster":
    df_scope = df_scope[df_scope["klaster"] == pilih_klaster]

  with f3:
    opsi_kec = sorted(df_scope["kecamatan"].unique().tolist())
    default_idx = (
        opsi_kec.index("Purwokerto Utara")
        if "Purwokerto Utara" in opsi_kec
        else 0
    )
    pilih_kec = st.selectbox(
        "3️⃣ Fokus Kecamatan Utama", opsi_kec, index=default_idx
    )

row_fokus = df_curr[df_curr["kecamatan"] == pilih_kec].iloc[0]
df_hour_fokus = df_hour[df_hour["kecamatan"] == pilih_kec].sort_values("waktu")
df_daily_fokus = df_daily[df_daily["kecamatan"] == pilih_kec].sort_values(
    "tanggal"
)

# ==============================================================================
# HALAMAN 1: DASHBOARD OVERVIEW (BENTO GRID ALA VIDEO MENIT 00:02)
# ==============================================================================
if halaman_aktif == "📊 Dashboard Overview":
  col_left, col_right = st.columns([1.9, 1.1], gap="medium")

  # --- KOLOM KIRI: HERO BANNER + 3 KPI + STEPPED TREND ---
  with col_left:
    # Hero Banner Gelap (10% Aksen Utama)
    st.markdown(
        '<div class="hero-banner">'
        '<div class="hero-title">Cuaca lebih terukur, keputusan lebih'
        " tepat.</div>"
        '<div class="hero-sub">Pemantauan mikroklimat real-time 27 kecamatan'
        " Kabupaten Banyumas, kawasan kampus Unsoed Purwokerto Utara, dan"
        " wilayah penyangga sekitarnya.</div>"
        f'<span class="hero-chip">📍 Fokus: Kec. {pilih_kec} •'
        f" {row_fokus['kabupaten']}</span>"
        "</div>",
        unsafe_allow_html=True,
    )

    # Baris 3 Kartu KPI Utama (Syarat Wajib UAS: Minimal 3 KPI)
    k1, k2, k3 = st.columns(3, gap="small")
    rata_suhu_scope = df_scope["suhu"].mean()
    selisih_suhu = row_fokus["suhu"] - rata_suhu_scope
    tanda_s = "+" if selisih_suhu >= 0 else ""

    with k1:
      st.markdown(
          '<div class="bento-card">'
          f'<div class="kpi-label">🌡️ SUHU AKTUAL ({pilih_kec.upper()})</div>'
          f'<div class="kpi-big">{row_fokus["suhu"]:.1f}°C</div>'
          f'<div class="kpi-delta">{tanda_s}{selisih_suhu:.1f}°C vs rata-rata'
          " wilayah</div>"
          "</div>",
          unsafe_allow_html=True,
      )
    with k2:
      st.markdown(
          '<div class="bento-card">'
          '<div class="kpi-label">💧 KELEMBAPAN UDARA</div>'
          f'<div class="kpi-big">{row_fokus["kelembapan"]:.0f}%</div>'
          f'<div class="kpi-delta">Tekanan {row_fokus["tekanan"]:.0f} hPa</div>'
          "</div>",
          unsafe_allow_html=True,
      )
    with k3:
      st.markdown(
          '<div class="bento-card">'
          '<div class="kpi-label">🌧️ CURAH HUJAN & ANGIN</div>'
          f'<div class="kpi-big">{row_fokus["hujan"]:.1f} mm</div>'
          f'<div class="kpi-delta">Angin {row_fokus["angin"]:.1f} km/h</div>'
          "</div>",
          unsafe_allow_html=True,
      )

    # Grafik 1: Stepped Trend Suhu & Kelembapan (48 Jam)
    st.markdown('<div class="bento-card">', unsafe_allow_html=True)
    metrik_g1 = st.radio(
        "Grafik Tren Mikroklimat 48 Jam:",
        ["suhu_c", "kelembapan"],
        format_func=lambda x: "📈 Tren Suhu Per Jam (°C)"
        if x == "suhu_c"
        else "💧 Tren Kelembapan Per Jam (%)",
        horizontal=True,
    )
    df_48 = df_hour_fokus[
        (df_hour_fokus["waktu"] >= now_wib - pd.Timedelta(hours=24))
        & (df_hour_fokus["waktu"] <= now_wib + pd.Timedelta(hours=24))
    ]
    rata_g1 = df_48[metrik_g1].mean()

    fig_trend = go.Figure()
    fig_trend.add_trace(
        go.Scatter(
            x=df_48["waktu"],
            y=df_48[metrik_g1],
            mode="lines",
            line_shape="hv",
            line=dict(color="#10B981", width=2.8),
            fill="tozeroy",
            fillcolor="rgba(16, 185, 129, 0.14)",
            hovertemplate=(
                "<b>%{x|%d %b %H:%M}</b><br>Nilai: %{y:.1f}<extra></extra>"
            ),
        )
    )
    fig_trend.add_hline(
        y=rata_g1,
        line_dash="dot",
        line_color="#163329",
        annotation_text=f"Rata-rata: {rata_g1:.1f}",
    )
    fig_trend.update_layout(
        height=240,
        margin=dict(l=10, r=10, t=15, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="#F1F5F9"),
        showlegend=False,
    )
    st.plotly_chart(fig_trend, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

  # --- KOLOM KANAN: PETA SEBARAN & PRECIPITATION BAR ---
  with col_right:
    # Grafik 2: Peta Sebaran Wilayah Terfilter
    st.markdown('<div class="bento-card">', unsafe_allow_html=True)
    st.markdown(
        f"**🗺️ Peta Sebaran ({len(df_scope)} Titik Terfilter)**",
    )
    fig_map = px.scatter_map(
        df_scope,
        lat="lat",
        lon="lon",
        color="suhu",
        size="kelembapan",
        hover_name="kecamatan",
        hover_data={
            "kabupaten": True,
            "suhu": ":.1f",
            "kelembapan": ":.0f",
            "hujan": ":.1f",
            "lat": False,
            "lon": False,
        },
        color_continuous_scale=["#10B981", "#F59E0B", "#EF4444"],
        size_max=18,
        zoom=8.4 if pilih_kab == "Semua Wilayah (35 Titik)" else 9.6,
        center={
            "lat": df_scope["lat"].mean(),
            "lon": df_scope["lon"].mean(),
        },
        map_style="carto-positron",
        height=275,
    )
    fig_map.update_layout(
        margin=dict(l=0, r=0, t=8, b=0),
        coloraxis_colorbar=dict(title="°C", thickness=10),
    )
    st.plotly_chart(fig_map, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

    # Grafik 3: Precipitation Bar Chart dengan Garis Penanda "Now"
    st.markdown('<div class="bento-card">', unsafe_allow_html=True)
    df_p24 = df_hour_fokus[
        (df_hour_fokus["waktu"] >= now_wib - pd.Timedelta(hours=12))
        & (df_hour_fokus["waktu"] <= now_wib + pd.Timedelta(hours=12))
    ].copy()
    st.markdown(
        f"**🌧️ Intensitas Hujan 24 Jam — Kec. {pilih_kec}** "
        f"(Total: **{df_p24['hujan_mm'].sum():.1f} mm**)"
    )
    df_p24["warna"] = df_p24["waktu"].apply(
        lambda t: "#163329" if t <= now_wib else "#6EE7B7"
    )
    fig_bar = go.Figure()
    fig_bar.add_trace(
        go.Bar(
            x=df_p24["waktu"],
            y=df_p24["hujan_mm"],
            marker_color=df_p24["warna"],
            hovertemplate="<b>%{x|%H:%M WIB}</b><br>%{y:.1f} mm<extra></extra>",
        )
    )
    fig_bar.add_vline(
        x=now_wib.timestamp() * 1000,
        line_dash="dash",
        line_color="#EF4444",
        annotation_text="Now",
        annotation_font_color="#EF4444",
    )
    fig_bar.update_layout(
        height=210,
        margin=dict(l=5, r=5, t=20, b=5),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False, tickformat="%H:%M"),
        yaxis=dict(
            gridcolor="#F1F5F9",
            range=[0, max(4, df_p24["hujan_mm"].max() + 1)],
        ),
        bargap=0.35,
        showlegend=False,
    )
    st.plotly_chart(fig_bar, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

# ==============================================================================
# HALAMAN 2: SELEKSI & ANALISIS PERBANDINGAN WILAYAH
# ==============================================================================
elif halaman_aktif == "🎯 Seleksi & Analisis Wilayah":
  st.markdown('<div class="bento-card">', unsafe_allow_html=True)
  st.markdown("#### 🎯 Perbandingan Multi-Kecamatan (Interactive Selection)")
  st.caption(
      "Pilih beberapa kecamatan sekaligus untuk membandingkan perbedaan suhu"
      " dan kelembapan antara dataran tinggi (Baturraden) dengan pusat kota"
      " (Purwokerto Utara / Unsoed)."
  )

  semua_kec = sorted(df_curr["kecamatan"].unique().tolist())
  default_banding = [
      k
      for k in [
          "Purwokerto Utara",
          "Baturraden",
          "Sokaraja",
          "Ajibarang",
          "Cilacap Kota",
      ]
      if k in semua_kec
  ]
  kec_pilihan_multi = st.multiselect(
      "Pilih Kecamatan untuk Dibandingkan:",
      semua_kec,
      default=default_banding,
  )

  if kec_pilihan_multi:
    df_multi_curr = df_curr[
        df_curr["kecamatan"].isin(kec_pilihan_multi)
    ].sort_values("suhu", ascending=True)

    c_left, c_right = st.columns([1.1, 1.3], gap="medium")
    with c_left:
      fig_rank = px.bar(
          df_multi_curr,
          x="suhu",
          y="kecamatan",
          orientation="h",
          color="suhu",
          text="suhu",
          color_continuous_scale=["#10B981", "#F59E0B", "#EF4444"],
          labels={"suhu": "Suhu Aktual (°C)", "kecamatan": ""},
          height=340,
      )
      fig_rank.update_traces(
          texttemplate="%{text:.1f}°C", textposition="outside"
      )
      fig_rank.update_layout(
          paper_bgcolor="rgba(0,0,0,0)",
          plot_bgcolor="rgba(0,0,0,0)",
          coloraxis_showscale=False,
          xaxis=dict(range=[0, 38], gridcolor="#F1F5F9"),
          margin=dict(l=10, r=25, t=10, b=10),
      )
      st.plotly_chart(fig_rank, width="stretch")

    with c_right:
      df_multi_hour = df_hour[
          (df_hour["kecamatan"].isin(kec_pilihan_multi))
          & (df_hour["waktu"] >= now_wib - pd.Timedelta(hours=24))
          & (df_hour["waktu"] <= now_wib + pd.Timedelta(hours=24))
      ]
      fig_comp_line = px.line(
          df_multi_hour,
          x="waktu",
          y="suhu_c",
          color="kecamatan",
          labels={"waktu": "Waktu (WIB)", "suhu_c": "Suhu (°C)"},
          height=340,
      )
      fig_comp_line.update_layout(
          paper_bgcolor="rgba(0,0,0,0)",
          plot_bgcolor="rgba(0,0,0,0)",
          xaxis=dict(showgrid=False),
          yaxis=dict(gridcolor="#F1F5F9"),
          legend=dict(orientation="h", y=1.15),
          margin=dict(l=10, r=10, t=20, b=10),
      )
      st.plotly_chart(fig_comp_line, width="stretch")
  else:
    st.warning("Silakan pilih minimal 1 kecamatan di kotak seleksi di atas.")
  st.markdown("</div>", unsafe_allow_html=True)

# ==============================================================================
# HALAMAN 3: KATALOG STASIUN & DATA (GAYA KARTU CATALOG VIDEO MENIT 00:05)
# ==============================================================================
elif halaman_aktif == "🗂️ Katalog Stasiun & Data":
  st.markdown(
      f"#### 🗂️ Katalog Titik Pantau Cuaca ({len(df_scope)} Wilayah Aktif)"
  )
  st.caption(
      "Tampilan kartu ringkas setiap kecamatan berdasarkan filter yang dipilih."
  )

  # Grid 3 kolom kartu katalog
  cols_grid = st.columns(3, gap="medium")
  for idx, (_, r) in enumerate(df_scope.iterrows()):
    with cols_grid[idx % 3]:
      st.markdown(
          '<div class="station-card">'
          '<div style="display:flex; justify-content:space-between;'
          ' align-items:center;">'
          f'<span class="station-tag">{r["klaster"]}</span>'
          f'<span style="font-size:1.4rem;">{r["ikon"]}</span>'
          "</div>"
          '<div style="font-size:1.05rem; font-weight:700; color:#0F172A;'
          f' margin-top:8px;">Kec. {r["kecamatan"]}</div>'
          '<div style="font-size:0.78rem; color:#64748B;'
          f' margin-bottom:10px;">{r["kelurahan"]}</div>'
          '<div style="display:flex; justify-content:space-between;'
          ' border-top:1px solid #F1F5F9; padding-top:8px;'
          ' font-size:0.84rem;">'
          f'<span>🌡️ <b>{r["suhu"]:.1f}°C</b></span>'
          f'<span>💧 <b>{r["kelembapan"]:.0f}%</b></span>'
          f'<span>🌧️ <b>{r["hujan"]:.1f} mm</b></span>'
          "</div>"
          "</div>",
          unsafe_allow_html=True,
      )

  with st.expander("📥 Lihat Tabel Lengkap & Unduh CSV"):
    st.dataframe(df_scope, width="stretch", hide_index=True)
    csv_out = df_scope.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Unduh Dataset Terfilter (.CSV)",
        data=csv_out,
        file_name="data_cuaca_banyumas_geoaether.csv",
        mime="text/csv",
    )