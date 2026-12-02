from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
import streamlit.components.v1 as components

# ==========================================
# 1. KONFIGURASI HALAMAN & TEMA (60-30-10)
# ==========================================
st.set_page_config(
    page_title="Weatherry Banyumas | Dashboard Cuaca Live",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded",
)

ASSET_DIR = Path(__file__).resolve().parent
css_file = ASSET_DIR / "dashboard.css"

# Muat CSS eksternal jika tersedia, lalu terapkan override tema 60-30-10
if css_file.exists():
  st.markdown(
      f"<style>{css_file.read_text(encoding='utf-8')}</style>",
      unsafe_allow_html=True,
  )

st.markdown(
    """
<style>
    /* 60% Latar Netral Gelap */
    .stApp {
        background-color: #0F141A;
        color: #F1F5F9;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    section[data-testid="stSidebar"] {
        background-color: #131922;
        border-right: 1px solid #232D3B;
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2rem;
    }
    .weather-eyebrow {
        color: #38BDF8;
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    .weather-heading {
        font-size: 2rem;
        font-weight: 800;
        color: #F8FAFC;
        margin: 0.15rem 0 0.25rem 0;
    }
    .weather-description {
        color: #94A3B8;
        font-size: 0.95rem;
        margin-bottom: 0.35rem;
    }
    .weather-section-label {
        color: #64748B;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-top: 0.6rem;
        margin-bottom: 0.35rem;
    }
    /* 30% Kartu Penopang */
    .hero-card {
        background: radial-gradient(circle at top right, #1D3557 0%, #18202A 70%);
        border: 1px solid #2A3B4F;
        border-radius: 22px;
        padding: 22px;
        height: 100%;
    }
    .weather-card {
        background-color: #18202A;
        border: 1px solid #243040;
        border-radius: 20px;
        padding: 18px 20px;
        margin-bottom: 14px;
    }
    .insight-card {
        display: flex;
        align-items: center;
        gap: 12px;
        background-color: #18202A;
        border-left: 4px solid #38BDF8;
        border-radius: 14px;
        padding: 12px 16px;
        margin-bottom: 14px;
    }
    .insight-mark {
        color: #F59E0B;
        font-size: 1.25rem;
        font-weight: bold;
    }
    .insight-title {
        font-size: 0.85rem;
        font-weight: 700;
        color: #F8FAFC;
    }
    .insight-copy {
        font-size: 0.9rem;
        color: #CBD5E1;
    }
    .badge-pill {
        background-color: rgba(56, 189, 248, 0.16);
        color: #38BDF8;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
    }
    .forecast-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(105px, 1fr));
        gap: 10px;
    }
    .forecast-card {
        background-color: #131A22;
        border: 1px solid #222C3A;
        border-radius: 16px;
        padding: 12px 10px;
        text-align: center;
    }
    .forecast-card.is-today {
        border-color: #38BDF8;
        background-color: #162231;
    }
    .forecast-day {
        display: block;
        font-weight: 700;
        font-size: 0.85rem;
        color: #F8FAFC;
    }
    .forecast-date {
        display: block;
        font-size: 0.74rem;
        color: #94A3B8;
        margin-bottom: 6px;
    }
    .forecast-icon {
        display: block;
        font-size: 1.45rem;
        margin: 4px 0;
    }
    .forecast-temperature {
        display: block;
        font-weight: 700;
        font-size: 0.88rem;
        color: #F59E0B;
    }
    .forecast-detail {
        display: block;
        font-size: 0.7rem;
        color: #64748B;
        margin-top: 2px;
    }
    .forecast-rain {
        display: block;
        font-size: 0.75rem;
        color: #38BDF8;
        margin-top: 4px;
        font-weight: 600;
    }
    div[data-testid="stMetric"] {
        background-color: #18202A;
        border: 1px solid #243040;
        border-radius: 16px;
        padding: 14px 16px;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ==========================================
# 2. MASTER DATA WILAYAH (27 KEC. BANYUMAS + KABUPATEN SEKITAR)
# ==========================================
DAFTAR_WILAYAH = [
    # --- FOKUS UTAMA: KOTA PURWOKERTO (4 KECAMATAN LENGKAP DI KAB. BANYUMAS) ---
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Purwokerto Utara (Fokus Kampus Unsoed)",
        "kecamatan": "Purwokerto Utara",
        "kelurahan_utama": (
            "Grendeng, Karangwangkal (Unsoed), Sumampir, Bancarkembar,"
            " Pabuwaran, Bobosan"
        ),
        "lat": -7.4045,
        "lon": 109.2470,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kota Purwokerto (Pusat Kota)",
        "kecamatan": "Purwokerto Timur",
        "kelurahan_utama": (
            "Kranji, Sokanegara, Arcawinangun, Mersi, Purwokerto Lor & Wetan"
        ),
        "lat": -7.4243,
        "lon": 109.2478,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kota Purwokerto (Pusat Kota)",
        "kecamatan": "Purwokerto Selatan",
        "kelurahan_utama": (
            "Berkoh, Teluk, Karangklesem, Tanjung, Karangpucung"
        ),
        "lat": -7.4422,
        "lon": 109.2345,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kota Purwokerto (Pusat Kota)",
        "kecamatan": "Purwokerto Barat",
        "kelurahan_utama": (
            "Kober, Kedungwuluh (Stasiun), Rejasari, Bantarsoka, Pasir Kidul"
        ),
        "lat": -7.4231,
        "lon": 109.2165,
    },
    # --- 23 KECAMATAN LAIN DI KABUPATEN BANYUMAS ---
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Utara / Lereng Slamet)",
        "kecamatan": "Baturraden",
        "kelurahan_utama": "Ketenger, Kemutug Lor/Kidul, Karangmangu, Rempoah",
        "lat": -7.3142,
        "lon": 109.2289,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Utara / Lereng Slamet)",
        "kecamatan": "Kedungbanteng",
        "kelurahan_utama": "Kedungbanteng, Beji, Karangsalam, Melung",
        "lat": -7.3814,
        "lon": 109.2012,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Utara / Lereng Slamet)",
        "kecamatan": "Sumbang",
        "kelurahan_utama": "Sumbang, Tambaksogra, Limpakuwus, Banteran",
        "lat": -7.3728,
        "lon": 109.2742,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Utara / Lereng Slamet)",
        "kecamatan": "Karanglewas",
        "kelurahan_utama": (
            "Karanglewas Kidul, Pasir Kulon, Tamansari, Sunyalangu"
        ),
        "lat": -7.4167,
        "lon": 109.1853,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Utara / Lereng Slamet)",
        "kecamatan": "Cilongok",
        "kelurahan_utama": "Pernasidi, Cikidang, Panembangan, Cipete",
        "lat": -7.4036,
        "lon": 109.1389,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Timur)",
        "kecamatan": "Sokaraja",
        "kelurahan_utama": "Sokaraja Tengah, Kulon, Wetan, Wiradadi",
        "lat": -7.4569,
        "lon": 109.2931,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Timur)",
        "kecamatan": "Kembaran",
        "kelurahan_utama": "Dukuhwaluh (UMP), Ledug, Tambaksari, Larangan",
        "lat": -7.4189,
        "lon": 109.2914,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Timur)",
        "kecamatan": "Kalibagor",
        "kelurahan_utama": "Kalibagor, Pajerukan, Wlahar Wetan, Pekaja",
        "lat": -7.4783,
        "lon": 109.3019,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Timur)",
        "kecamatan": "Somagede",
        "kelurahan_utama": "Somagede, Sokawera, Klinting, Piasa Kulon",
        "lat": -7.5186,
        "lon": 109.3414,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Barat)",
        "kecamatan": "Ajibarang",
        "kelurahan_utama": "Ajibarang Wetan, Kulon, Pancasan, Lesmana",
        "lat": -7.4125,
        "lon": 109.0764,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Barat)",
        "kecamatan": "Pekuncen",
        "kelurahan_utama": "Banjaranyar, Cikawung, Kranggan, Ajibarang-Tegal",
        "lat": -7.3589,
        "lon": 109.0642,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Barat)",
        "kecamatan": "Gumelar",
        "kelurahan_utama": "Gumelar, Cihonje, Paningkaban, Samudra",
        "lat": -7.3764,
        "lon": 108.9958,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Barat)",
        "kecamatan": "Wangon",
        "kelurahan_utama": "Wangon, Klapagading, Banteran, Jambu",
        "lat": -7.5153,
        "lon": 109.0542,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Barat)",
        "kecamatan": "Lumbir",
        "kelurahan_utama": "Lumbir, Dermaji, Cingebul, Cirahab",
        "lat": -7.4561,
        "lon": 108.9631,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Barat)",
        "kecamatan": "Purwojati",
        "kelurahan_utama": "Purwojati, Karangmangu, Kaliputih, Gerduren",
        "lat": -7.4686,
        "lon": 109.1189,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Barat Daya)",
        "kecamatan": "Jatilawang",
        "kelurahan_utama": "Tunjung, Margasana, Tinggarjaya, Kedungwringin",
        "lat": -7.5358,
        "lon": 109.1181,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Selatan)",
        "kecamatan": "Patikraja",
        "kelurahan_utama": "Notog, Patikraja, Kedungrandu, Pegalongan",
        "lat": -7.4792,
        "lon": 109.2186,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Selatan)",
        "kecamatan": "Rawalo",
        "kelurahan_utama": "Rawalo, Tambaknegara, Menganti, Banjarparakan",
        "lat": -7.5364,
        "lon": 109.1825,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Selatan)",
        "kecamatan": "Kebasen",
        "kelurahan_utama": "Gambarsari, Mandirancan, Tumiyang, Kaliwedi",
        "lat": -7.5394,
        "lon": 109.2267,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Selatan)",
        "kecamatan": "Banyumas",
        "kelurahan_utama": (
            "Sudagaran, Kejawar, Kedunguter (Kota Lama Banyumas)"
        ),
        "lat": -7.5150,
        "lon": 109.2942,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Selatan)",
        "kecamatan": "Kemranjen",
        "kelurahan_utama": "Kecila, Sibalung, Sirau, Alasmalang",
        "lat": -7.5681,
        "lon": 109.2983,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Selatan)",
        "kecamatan": "Sumpiuh",
        "kelurahan_utama": "Kebokura, Kradenan, Sumpiuh, Kemiri",
        "lat": -7.6114,
        "lon": 109.3622,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kab. Banyumas (Selatan)",
        "kecamatan": "Tambak",
        "kelurahan_utama": "Kamulyan, Pesantren, Gumelar Lor, Gebangsari",
        "lat": -7.6169,
        "lon": 109.4153,
    },
    # --- KABUPATEN SEKITAR ---
    {
        "kabupaten": "Kabupaten Cilacap",
        "wilayah": "Kabupaten Sekitar (Pesisir Selatan)",
        "kecamatan": "Cilacap Tengah & Kota",
        "kelurahan_utama": "Sidakaya, Donan, Gunungsimping, Teluk Penyu",
        "lat": -7.7269,
        "lon": 109.0094,
    },
    {
        "kabupaten": "Kabupaten Cilacap",
        "wilayah": "Kabupaten Sekitar (Pesisir Selatan)",
        "kecamatan": "Kroya & Sampang",
        "kelurahan_utama": "Kroya, Bajing, Karangturi, Sampang",
        "lat": -7.6286,
        "lon": 109.2458,
    },
    {
        "kabupaten": "Kabupaten Tegal",
        "wilayah": "Kabupaten Sekitar (Pantura & Slawi)",
        "kecamatan": "Slawi (Ibu Kota Kab. Tegal)",
        "kelurahan_utama": "Pakembaran, Procot, Kudaile, Slawi Kulon",
        "lat": -6.9822,
        "lon": 109.1364,
    },
    {
        "kabupaten": "Kota Tegal",
        "wilayah": "Kabupaten Sekitar (Pantura & Slawi)",
        "kecamatan": "Tegal Barat & Timur",
        "kelurahan_utama": "Kejambon, Panggung, Tegalsari, Mintaragen",
        "lat": -6.8694,
        "lon": 109.1402,
    },
    {
        "kabupaten": "Kabupaten Brebes",
        "wilayah": "Kabupaten Sekitar (Pantura & Bumiayu)",
        "kecamatan": "Bumiayu (Brebes Selatan)",
        "kelurahan_utama": "Bumiayu, Dukuhturi, Kalierang, Jatisawit",
        "lat": -7.2564,
        "lon": 109.0067,
    },
    {
        "kabupaten": "Kabupaten Purbalingga",
        "wilayah": "Kabupaten Sekitar (Banyumas Raya)",
        "kecamatan": "Purbalingga Kota",
        "kelurahan_utama": "Purbalingga Lor, Kidul, Kalimanah, Bojongsari",
        "lat": -7.3881,
        "lon": 109.3639,
    },
    {
        "kabupaten": "Kabupaten Banjarnegara",
        "wilayah": "Kabupaten Sekitar (Banyumas Raya)",
        "kecamatan": "Banjarnegara Kota",
        "kelurahan_utama": "Krandegan, Kutabanjarnegara, Semampir",
        "lat": -7.3961,
        "lon": 109.6964,
    },
    {
        "kabupaten": "Kabupaten Kebumen",
        "wilayah": "Kabupaten Sekitar (Banyumas Raya)",
        "kecamatan": "Gombong & Kebumen",
        "kelurahan_utama": "Gombong, Wonokriyo, Sempor, Karanganyar",
        "lat": -7.6069,
        "lon": 109.5142,
    },
]


# ==========================================
# 3. FUNGSI AMBIL & BERSIHKAN DATA API (CACHING)
# ==========================================
@st.cache_data(
    ttl=1800,
    show_spinner=(
        "Mengambil data cuaca real-time Banyumas, Purwokerto & Sekitarnya..."
    ),
)
def get_live_weather_data():
  url = "https://api.open-meteo.com/v1/forecast"
  lats = ",".join(str(item["lat"]) for item in DAFTAR_WILAYAH)
  lons = ",".join(str(item["lon"]) for item in DAFTAR_WILAYAH)

  params = {
      "latitude": lats,
      "longitude": lons,
      "current": [
          "temperature_2m",
          "relative_humidity_2m",
          "precipitation",
          "wind_speed_10m",
      ],
      "hourly": [
          "temperature_2m",
          "relative_humidity_2m",
          "precipitation",
          "wind_speed_10m",
      ],
      "timezone": "Asia/Jakarta",
      "past_days": 7,
      "forecast_days": 7,
  }

  res = requests.get(url, params=params, timeout=30)
  res.raise_for_status()
  responses = res.json()

  # Jika hanya 1 lokasi, Open-Meteo mengembalikan dict tunggal, bukan list
  if isinstance(responses, dict):
    responses = [responses]

  semua_current = []
  semua_hourly = []

  for lokasi, data in zip(DAFTAR_WILAYAH, responses):
    curr = data["current"]
    semua_current.append({
        "kabupaten": lokasi["kabupaten"],
        "wilayah": lokasi["wilayah"],
        "kecamatan": lokasi["kecamatan"],
        "kelurahan_utama": lokasi["kelurahan_utama"],
        "latitude": lokasi["lat"],
        "longitude": lokasi["lon"],
        "waktu_update": curr["time"],
        "suhu_sekarang": curr["temperature_2m"],
        "kelembapan_sekarang": curr["relative_humidity_2m"],
        "hujan_sekarang": curr["precipitation"],
        "angin_sekarang": curr["wind_speed_10m"],
    })

    hourly = data["hourly"]
    df_temp = pd.DataFrame({
        "waktu": hourly["time"],
        "kabupaten": lokasi["kabupaten"],
        "wilayah": lokasi["wilayah"],
        "kecamatan": lokasi["kecamatan"],
        "kelurahan_utama": lokasi["kelurahan_utama"],
        "latitude": lokasi["lat"],
        "longitude": lokasi["lon"],
        "suhu_c": hourly["temperature_2m"],
        "kelembapan_persen": hourly["relative_humidity_2m"],
        "curah_hujan_mm": hourly["precipitation"],
        "kecepatan_angin_kmh": hourly["wind_speed_10m"],
    })
    semua_hourly.append(df_temp)

  df_current = pd.DataFrame(semua_current)
  kolom_curr = [
      "waktu_update",
      "suhu_sekarang",
      "kelembapan_sekarang",
      "hujan_sekarang",
      "angin_sekarang",
  ]
  dihapus_curr = int(df_current[kolom_curr].isna().any(axis=1).sum())
  df_current = df_current.dropna(subset=kolom_curr).copy()
  if df_current.empty:
    raise ValueError("Data cuaca saat ini dari API kosong atau tidak lengkap.")

  df_hourly = pd.concat(semua_hourly, ignore_index=True)
  df_hourly["waktu"] = pd.to_datetime(df_hourly["waktu"])
  kolom_hour = [
      "waktu",
      "suhu_c",
      "kelembapan_persen",
      "curah_hujan_mm",
      "kecepatan_angin_kmh",
  ]
  dihapus_hour = int(df_hourly[kolom_hour].isna().any(axis=1).sum())
  df_hourly = df_hourly.dropna(subset=kolom_hour).copy()
  if df_hourly.empty:
    raise ValueError("Data per jam dari API kosong atau tidak lengkap.")

  waktu_sekarang = (
      pd.Timestamp.now(tz="Asia/Jakarta").tz_localize(None).floor("h")
  )
  df_hourly["jenis_data"] = np.where(
      df_hourly["waktu"] <= waktu_sekarang,
      "Historis (7 Hari Lalu)",
      "Prediksi (7 Hari Depan)",
  )
  df_hourly["feels_like_c"] = df_hourly["suhu_c"] + 0.05 * (
      df_hourly["kelembapan_persen"] - 60
  )

  waktu_tarik = datetime.now().strftime("%d %b %Y, %H:%M WIB")
  return df_current, df_hourly, waktu_tarik, dihapus_curr, dihapus_hour


try:
  df_current, df_hourly, waktu_tarik, dihapus_curr, dihapus_hour = (
      get_live_weather_data()
  )
except Exception as e:
  st.error(f"❌ Gagal mengambil data dari Open-Meteo API. Detail: {e}")
  st.stop()

if dihapus_curr or dihapus_hour:
  st.warning(
      f"⚠️ Baris tidak lengkap dibersihkan otomatis: {dihapus_curr} baris"
      f" aktual & {dihapus_hour} baris per jam."
  )

# ==========================================
# 4. SIDEBAR & FILTER INTERAKTIF
# ==========================================
with st.sidebar:
  st.title("🌦️ Weatherry Banyumas")
  st.caption("Live Open-Meteo API • 35 Titik Pantau")

  if st.button("🔄 Perbarui Data Live Sekarang", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

  st.success(f"🟢 **Live Sync:** {waktu_tarik}")
  st.divider()

  pilihan_jenis = st.radio(
      "Rentang Waktu Grafik:",
      options=[
          "Semua (14 Hari)",
          "Historis (7 Hari Lalu)",
          "Prediksi (7 Hari Depan)",
      ],
      index=0,
  )

  daftar_kabupaten = [
      "Kabupaten Banyumas",
      "Semua Kabupaten (Banyumas, Cilacap, Tegal, dll.)",
  ] + sorted([
      k for k in df_current["kabupaten"].unique() if k != "Kabupaten Banyumas"
  ])
  pilihan_kabupaten = st.selectbox(
      "Pilih Kabupaten / Kota:", options=daftar_kabupaten, index=0
  )

  df_sub_kab = (
      df_current
      if pilihan_kabupaten
      == "Semua Kabupaten (Banyumas, Cilacap, Tegal, dll.)"
      else df_current[df_current["kabupaten"] == pilihan_kabupaten]
  )

  daftar_wilayah = ["Semua Klaster"] + sorted(
      df_sub_kab["wilayah"].unique().tolist()
  )
  pilihan_wilayah = st.selectbox("Klaster Wilayah:", options=daftar_wilayah)

  if pilihan_wilayah == "Semua Klaster":
    opsi_kecamatan = sorted(df_sub_kab["kecamatan"].unique().tolist())
  else:
    opsi_kecamatan = sorted(
        df_sub_kab[df_sub_kab["wilayah"] == pilihan_wilayah]["kecamatan"]
        .unique()
        .tolist()
    )

  pilihan_kecamatan = st.multiselect(
      f"Pilih Kecamatan ({len(opsi_kecamatan)} tersedia):",
      options=opsi_kecamatan,
      default=opsi_kecamatan,
  )

# Terapkan filter
df_curr_filtered = df_current.copy()
df_hour_filtered = df_hourly.copy()

if pilihan_kabupaten != "Semua Kabupaten (Banyumas, Cilacap, Tegal, dll.)":
  df_curr_filtered = df_curr_filtered[
      df_curr_filtered["kabupaten"] == pilihan_kabupaten
  ]
  df_hour_filtered = df_hour_filtered[
      df_hour_filtered["kabupaten"] == pilihan_kabupaten
  ]

if pilihan_wilayah != "Semua Klaster":
  df_curr_filtered = df_curr_filtered[
      df_curr_filtered["wilayah"] == pilihan_wilayah
  ]
  df_hour_filtered = df_hour_filtered[
      df_hour_filtered["wilayah"] == pilihan_wilayah
  ]

if pilihan_kecamatan:
  df_curr_filtered = df_curr_filtered[
      df_curr_filtered["kecamatan"].isin(pilihan_kecamatan)
  ]
  df_hour_filtered = df_hour_filtered[
      df_hour_filtered["kecamatan"].isin(pilihan_kecamatan)
  ]
else:
  st.warning("Silakan pilih minimal satu kecamatan pada filter di sidebar.")
  st.stop()

df_forecast = df_hour_filtered[
    df_hour_filtered["jenis_data"] == "Prediksi (7 Hari Depan)"
].copy()

if pilihan_jenis != "Semua (14 Hari)":
  df_hour_filtered = df_hour_filtered[
      df_hour_filtered["jenis_data"] == pilihan_jenis
  ]

# ==========================================
# 5. HEADER, HERO CARD & 4 KARTU KPI REAL-TIME
# ==========================================
st.markdown(
    '<div class="weather-eyebrow">Pemantauan cuaca • Banyumas Raya</div>'
    '<h1 class="weather-heading">Cuaca Banyumas &amp; Sekitarnya</h1>'
    '<div class="weather-description">'
    "Pantau kondisi terkini, prakiraan 7 hari, dan pola per jam dari satu"
    " dashboard."
    "</div>",
    unsafe_allow_html=True,
)
st.caption(
    f"Area aktif: **{pilihan_kabupaten}** · **{pilihan_wilayah}** · "
    f"{len(pilihan_kecamatan)} kecamatan · Sinkronisasi {waktu_tarik}"
)

# Insight banner
df_unsoed = df_curr_filtered[
    df_curr_filtered["kecamatan"] == "Purwokerto Utara"
]
if not df_unsoed.empty:
  suhu_unsoed = df_unsoed.iloc[0]["suhu_sekarang"]
  df_pembanding = df_curr_filtered[
      df_curr_filtered["kecamatan"] != "Purwokerto Utara"
  ]
  if not df_pembanding.empty:
    selisih = suhu_unsoed - df_pembanding["suhu_sekarang"].mean()
    status_rel = "lebih hangat" if selisih >= 0 else "lebih sejuk"
    insight_text = (
        f"Purwokerto Utara (Unsoed) saat ini <b>{suhu_unsoed:.1f} °C</b>, "
        f"<b>{abs(selisih):.1f} °C {status_rel}</b> dibanding rata-rata"
        f" {len(df_pembanding)} kecamatan pembanding."
    )
  else:
    insight_text = (
        f"Purwokerto Utara (Unsoed) saat ini <b>{suhu_unsoed:.1f} °C</b>."
    )
  insight_title = "Fokus Unsoed"
else:
  terhangat = df_curr_filtered.loc[df_curr_filtered["suhu_sekarang"].idxmax()]
  tersejuk = df_curr_filtered.loc[df_curr_filtered["suhu_sekarang"].idxmin()]
  insight_text = (
      f"Terhangat: <b>{terhangat['kecamatan']} ({terhangat['suhu_sekarang']:.1f}"
      f" °C)</b> · Tersejuk: <b>{tersejuk['kecamatan']}"
      f" ({tersejuk['suhu_sekarang']:.1f} °C)</b>."
  )
  insight_title = "Ringkasan Area Aktif"

st.markdown(
    '<div class="insight-card">'
    '<div class="insight-mark">✦</div>'
    f'<div><div class="insight-title">{insight_title}</div>'
    f'<div class="insight-copy">{insight_text}</div></div>'
    "</div>",
    unsafe_allow_html=True,
)

# Baris Hero Weatherry (Kiri) + 4 KPI (Kanan)
col_hero_top, col_kpi_top = st.columns([1.1, 2.2], gap="medium")
kec_fokus = df_curr_filtered.iloc[0]
ikon_hero = (
    "🌧️"
    if kec_fokus["hujan_sekarang"] >= 1
    else ("☀️" if kec_fokus["suhu_sekarang"] >= 30 else "⛅")
)
kondisi_hero = (
    "Hujan"
    if kec_fokus["hujan_sekarang"] >= 1
    else ("Cerah Hangat" if kec_fokus["suhu_sekarang"] >= 30 else "Cerah Berawan")
)

with col_hero_top:
  st.markdown(
      f"""
        <div class="hero-card">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span class="badge-pill">{kec_fokus['wilayah']}</span>
                <span style="color:#94A3B8; font-size:0.78rem;">{kec_fokus['waktu_update']}</span>
            </div>
            <div style="display:flex; align-items:center; gap:14px; margin-top:12px;">
                <span style="font-size:3rem;">{ikon_hero}</span>
                <div>
                    <div style="font-size:2.6rem; font-weight:800; color:#FFFFFF; line-height:1;">
                        {kec_fokus['suhu_sekarang']:.1f}<span style="font-size:1.3rem; color:#38BDF8;">°C</span>
                    </div>
                    <div style="color:#E2E8F0; font-size:0.95rem; margin-top:4px;">{kondisi_hero}</div>
                </div>
            </div>
            <div style="margin-top:14px; font-size:0.9rem; font-weight:600; color:#F8FAFC;">
                📍 {kec_fokus['kecamatan']} ({kec_fokus['kabupaten']})
            </div>
            <div style="font-size:0.78rem; color:#94A3B8; margin-top:2px;">
                {kec_fokus['kelurahan_utama']}
            </div>
        </div>
        """,
      unsafe_allow_html=True,
  )

with col_kpi_top:
  st.markdown(
      '<div class="weather-section-label" style="margin-top:0;">Rata-rata'
      " Kondisi Saat Ini (Area Terpilih)</div>",
      unsafe_allow_html=True,
  )
  k1, k2 = st.columns(2, gap="small")
  k3, k4 = st.columns(2, gap="small")

  suhu_now = df_curr_filtered["suhu_sekarang"].mean()
  suhu_min_now = df_curr_filtered["suhu_sekarang"].min()
  suhu_max_now = df_curr_filtered["suhu_sekarang"].max()
  hujan_now = df_curr_filtered["hujan_sekarang"].mean()
  kec_hujan = int((df_curr_filtered["hujan_sekarang"] > 0).sum())
  lembap_now = df_curr_filtered["kelembapan_sekarang"].mean()
  angin_now = df_curr_filtered["angin_sekarang"].mean()
  angin_max_now = df_curr_filtered["angin_sekarang"].max()

  with k1:
    st.metric(
        "🌡️ Suhu Rata-rata",
        f"{suhu_now:.1f} °C",
        f"Rentang {suhu_min_now:.1f}°–{suhu_max_now:.1f}°C",
        delta_color="off",
    )
  with k2:
    st.metric(
        "🌧️ Curah Hujan",
        f"{hujan_now:.1f} mm",
        f"{kec_hujan} kec. hujan" if kec_hujan > 0 else "Tidak hujan",
        delta_color="off",
    )
  with k3:
    st.metric("💧 Kelembapan", f"{lembap_now:.0f} %", "Aktual", delta_color="off")
  with k4:
    st.metric(
        "🍃 Kecepatan Angin",
        f"{angin_now:.1f} km/h",
        f"Maks. {angin_max_now:.1f} km/h",
        delta_color="off",
    )

st.markdown("---")

# ==========================================
# 6. PRAKIRAAN 7 HARI + GRAFIK HUJAN HARIAN
# ==========================================
st.markdown(
    '<div class="weather-section-label">Prakiraan wilayah</div>',
    unsafe_allow_html=True,
)
st.subheader("Prakiraan 7 hari")

if df_forecast.empty:
  st.info("Data prakiraan tidak tersedia untuk pilihan filter ini.")
else:
  df_forecast["tanggal"] = df_forecast["waktu"].dt.normalize()
  df_harian = df_forecast.groupby(
      ["kabupaten", "wilayah", "kecamatan", "tanggal"], as_index=False
  ).agg(
      suhu_min=("suhu_c", "min"),
      suhu_max=("suhu_c", "max"),
      hujan_harian=("curah_hujan_mm", "sum"),
  )

  df_ringkasan = (
      df_harian.groupby("tanggal", as_index=False)
      .agg(
          suhu_min=("suhu_min", "mean"),
          suhu_max=("suhu_max", "mean"),
          hujan_harian=("hujan_harian", "mean"),
      )
      .sort_values("tanggal")
  )

  hari_id = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
  cards_html = []
  for idx, row in enumerate(df_ringkasan.itertuples(index=False)):
    tgl = pd.Timestamp(row.tanggal)
    ikon = (
        "🌧️"
        if row.hujan_harian >= 10
        else ("🌦️" if row.hujan_harian >= 1 else "⛅")
    )
    nama_hari = "Hari ini" if idx == 0 else hari_id[tgl.dayofweek]
    cls = "forecast-card is-today" if idx == 0 else "forecast-card"
    cards_html.append(
        f'<div class="{cls}">'
        f'<span class="forecast-day">{nama_hari}</span>'
        f'<span class="forecast-date">{tgl.strftime("%d %b")}</span>'
        f'<span class="forecast-icon">{ikon}</span>'
        f'<span class="forecast-temperature">{row.suhu_min:.0f}° –'
        f" {row.suhu_max:.0f}°</span>"
        '<span class="forecast-detail">Rata-rata area</span>'
        f'<span class="forecast-rain">Hujan {row.hujan_harian:.1f} mm</span>'
        "</div>"
    )

  col_fcast, col_rain = st.columns([3.1, 1.2], gap="medium")
  with col_fcast:
    st.markdown(
        f'<div class="forecast-grid">{"".join(cards_html)}</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "Ringkasan suhu min–maks dan rata-rata akumulasi hujan harian (mm) di"
        " area terpilih."
    )

  with col_rain:
    peta_hari_pendek = {
        0: "Sen",
        1: "Sel",
        2: "Rab",
        3: "Kam",
        4: "Jum",
        5: "Sab",
        6: "Min",
    }
    df_rain_plot = df_ringkasan.assign(
        hari=df_ringkasan["tanggal"].dt.dayofweek.map(peta_hari_pendek)
    )
    fig_rain = px.bar(
        df_rain_plot,
        x="hari",
        y="hujan_harian",
        text_auto=".1f",
        labels={"hari": "Hari", "hujan_harian": "Hujan (mm)"},
    )
    fig_rain.update_traces(marker_color="#38BDF8", textfont_color="#F8FAFC")
    fig_rain.update_layout(
        height=210,
        margin={"r": 8, "t": 12, "l": 8, "b": 8},
        paper_bgcolor="#18202A",
        plot_bgcolor="#18202A",
        font={"color": "#E2E8F0", "size": 10},
        showlegend=False,
        xaxis={"title": None},
        yaxis={"title": None, "gridcolor": "#263140"},
    )
    st.caption("Estimasi hujan harian (mm)")
    st.plotly_chart(
        fig_rain, use_container_width=True, config={"displayModeBar": False}
    )

st.markdown("---")

# ==========================================
# 7. VISUALISASI UTAMA: PETA, TREN, HEATMAP & PERINGKAT
# ==========================================
st.markdown(
    '<div class="weather-section-label">Analisis spasial &amp; temporal</div>',
    unsafe_allow_html=True,
)

# Peta Kustom (jika file tersedia) atau Plotly Scatter Mapbox fallback
map_files_ready = all(
    (ASSET_DIR / fname).exists()
    for fname in ["weather_map.html", "weather_map.css", "weather_map.js"]
)

st.subheader("🗺️ Peta Cuaca Interaktif")
if map_files_ready:
  map_data_json = (
      df_curr_filtered[[
          "kabupaten",
          "wilayah",
          "kecamatan",
          "kelurahan_utama",
          "latitude",
          "longitude",
          "suhu_sekarang",
          "kelembapan_sekarang",
          "hujan_sekarang",
          "angin_sekarang",
      ]]
      .to_json(orient="records", force_ascii=False)
      .replace("&", "\\u0026")
      .replace("<", "\\u003c")
      .replace(">", "\\u003e")
  )
  map_html = (
      (ASSET_DIR / "weather_map.html")
      .read_text(encoding="utf-8")
      .replace(
          "/* __WEATHER_MAP_CSS__ */",
          (ASSET_DIR / "weather_map.css").read_text(encoding="utf-8"),
      )
      .replace("// __WEATHER_POINTS__", f"const weatherPoints = {map_data_json};")
      .replace(
          "// __WEATHER_MAP_JS__",
          (ASSET_DIR / "weather_map.js").read_text(encoding="utf-8"),
      )
  )
  components.html(map_html, height=520, scrolling=False)
else:
  fig_map = px.scatter_mapbox(
      df_curr_filtered,
      lat="latitude",
      lon="longitude",
      color="suhu_sekarang",
      size="kelembapan_sekarang",
      hover_name="kecamatan",
      hover_data={
          "wilayah": True,
          "suhu_sekarang": ":.1f",
          "kelembapan_sekarang": ":.0f",
          "hujan_sekarang": ":.1f",
          "latitude": False,
          "longitude": False,
      },
      color_continuous_scale="Turbo",
      size_max=22,
      zoom=9.5,
      center={"lat": -7.425, "lon": 109.22},
      mapbox_style="carto-darkmatter",
      height=430,
  )
  fig_map.update_layout(
      margin={"r": 0, "t": 0, "l": 0, "b": 0},
      paper_bgcolor="#18202A",
      font={"color": "#E2E8F0"},
  )
  st.plotly_chart(fig_map, use_container_width=True)

# Tren Per Jam + Heatmap Jam vs Tanggal
col_tren, col_hm = st.columns([1.35, 1], gap="medium")

with col_tren:
  st.subheader("📈 Tren Suhu Per Jam")
  st.caption(f"Rentang: {pilihan_jenis}")
  if len(pilihan_kecamatan) > 8:
    group_col = (
        "kabupaten"
        if pilihan_kabupaten
        == "Semua Kabupaten (Banyumas, Cilacap, Tegal, dll.)"
        else "wilayah"
    )
    df_line_plot = (
        df_hour_filtered.groupby(["waktu", group_col], as_index=False)["suhu_c"]
        .mean()
        .round(2)
    )
    color_col = group_col
  else:
    df_line_plot = df_hour_filtered
    color_col = "kecamatan"

  fig_line = px.line(
      df_line_plot,
      x="waktu",
      y="suhu_c",
      color=color_col,
      labels={"waktu": "Waktu (WIB)", "suhu_c": "Suhu (°C)"},
      color_discrete_sequence=px.colors.qualitative.Safe,
  )
  fig_line.update_layout(
      height=360,
      margin={"r": 10, "t": 10, "l": 10, "b": 10},
      paper_bgcolor="#18202A",
      plot_bgcolor="#18202A",
      font={"color": "#E2E8F0"},
      legend=dict(
          orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
      ),
      xaxis={"gridcolor": "#263140"},
      yaxis={"gridcolor": "#263140"},
  )
  st.plotly_chart(fig_line, use_container_width=True)

with col_hm:
  st.subheader("🔥 Heatmap Jam × Tanggal")
  st.caption("Rata-rata suhu (°C) per jam (00–23 WIB)")
  df_hm = (
      df_hour_filtered.assign(
          jam=df_hour_filtered["waktu"].dt.hour,
          tgl=df_hour_filtered["waktu"].dt.strftime("%d %b"),
      )
      .groupby(["tgl", "jam"], as_index=False)["suhu_c"]
      .mean()
  )
  pivot_hm = df_hm.pivot(index="tgl", columns="jam", values="suhu_c")

  fig_hm = px.imshow(
      pivot_hm,
      aspect="auto",
      color_continuous_scale="Turbo",
      labels={"x": "Jam (WIB)", "y": "Tanggal", "color": "°C"},
  )
  fig_hm.update_layout(
      height=360,
      margin={"r": 10, "t": 10, "l": 10, "b": 10},
      paper_bgcolor="#18202A",
      plot_bgcolor="#18202A",
      font={"color": "#E2E8F0", "size": 10},
  )
  st.plotly_chart(
      fig_hm, use_container_width=True, config={"displayModeBar": False}
  )

# ==========================================
# 8. TABEL DATA DETAIL (EXPANDER)
# ==========================================
with st.expander(
    "📂 Lihat & Unduh Dataset Cuaca Terfilter (Prakiraan Harian & Per Jam)"
):
  if not df_forecast.empty:
    st.markdown("**Rekap Prakiraan Harian per Kecamatan**")
    st.dataframe(df_harian, use_container_width=True, hide_index=True)

  st.markdown("**Data Per Jam Terfilter**")
  st.write(f"Jumlah baris: **{len(df_hour_filtered):,}**")
  st.dataframe(
      df_hour_filtered.head(500), use_container_width=True, hide_index=True
  )
  st.download_button(
      label="⬇️ Unduh Data Per Jam (.CSV)",
      data=df_hour_filtered.to_csv(index=False).encode("utf-8"),
      file_name="cuaca_banyumas_terfilter.csv",
      mime="text/csv",
  )