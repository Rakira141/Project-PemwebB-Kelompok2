from pathlib import Path
from datetime import datetime
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
import streamlit.components.v1 as components

# ==========================================
# 1. KONFIGURASI HALAMAN & TEMA (60-30-10)
# ==========================================
st.set_page_config(
    page_title="Live Weather Banyumas, Purwokerto & Sekitarnya",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ASSET_DIR = Path(__file__).resolve().parent
dashboard_css = (ASSET_DIR / "dashboard.css").read_text(encoding="utf-8")
st.markdown(f"<style>{dashboard_css}</style>", unsafe_allow_html=True)


# ==========================================
# 2. MASTER DATA WILAYAH (FOKUS KAB. BANYUMAS + KABUPATEN SEKITAR)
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
    # --- 23 KECAMATAN LAIN DI KABUPATEN BANYUMAS (TOTAL 27 KECAMATAN LENGKAP) ---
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
    # --- KABUPATEN SEKITAR (CILACAP, TEGAL, BREBES, PURBALINGGA, BANJARNEGARA, KEBUMEN) ---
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
    kolom_cuaca_saat_ini = [
        "waktu_update",
        "suhu_sekarang",
        "kelembapan_sekarang",
        "hujan_sekarang",
        "angin_sekarang",
    ]
    baris_saat_ini_tidak_lengkap = df_current[
        kolom_cuaca_saat_ini
    ].isna().any(axis=1)
    jumlah_baris_saat_ini_dihapus = int(baris_saat_ini_tidak_lengkap.sum())
    df_current = df_current.dropna(
        subset=kolom_cuaca_saat_ini
    ).copy()
    if df_current.empty:
        raise ValueError(
            "API tidak mengembalikan data cuaca saat ini yang lengkap."
        )

    df_hourly = pd.concat(semua_hourly, ignore_index=True)
    df_hourly["waktu"] = pd.to_datetime(df_hourly["waktu"])
    kolom_cuaca_per_jam = [
        "waktu",
        "suhu_c",
        "kelembapan_persen",
        "curah_hujan_mm",
        "kecepatan_angin_kmh",
    ]
    baris_per_jam_tidak_lengkap = df_hourly[
        kolom_cuaca_per_jam
    ].isna().any(axis=1)
    jumlah_baris_per_jam_dihapus = int(baris_per_jam_tidak_lengkap.sum())
    df_hourly = df_hourly.dropna(
        subset=kolom_cuaca_per_jam
    ).copy()
    if df_hourly.empty:
        raise ValueError(
            "API tidak mengembalikan data prakiraan per jam yang lengkap."
        )

    waktu_sekarang = (
        pd.Timestamp.now(tz="Asia/Jakarta").tz_localize(None).floor("h")
    )
    df_hourly["jenis_data"] = df_hourly["waktu"].apply(
        lambda x: "Historis (7 Hari Lalu)"
        if x <= waktu_sekarang
        else "Prediksi (7 Hari Depan)"
    )

    waktu_tarik = datetime.now().strftime("%d %b %Y, %H:%M WIB")

    return (
        df_current,
        df_hourly,
        waktu_tarik,
        jumlah_baris_saat_ini_dihapus,
        jumlah_baris_per_jam_dihapus,
    )


try:
    (
        df_current,
        df_hourly,
        waktu_tarik,
        jumlah_baris_saat_ini_dihapus,
        jumlah_baris_per_jam_dihapus,
    ) = get_live_weather_data()
except Exception as e:
    st.error(
        "Gagal mengambil atau memproses data cuaca dari Open-Meteo. "
        f"Periksa koneksi dan respons API. Detail: {e}"
    )
    st.stop()

if jumlah_baris_saat_ini_dihapus or jumlah_baris_per_jam_dihapus:
    st.warning(
        "Data API yang tidak lengkap telah dikeluarkan dari analisis: "
        f"{jumlah_baris_saat_ini_dihapus} baris kondisi saat ini dan "
        f"{jumlah_baris_per_jam_dihapus} baris data per jam."
    )

# ==========================================
# 3. SIDEBAR FILTER INTERAKTIF BERJENJANG
# ==========================================
with st.sidebar:
    st.title("🌦️ Live Weather Monitor")
    st.caption("Cakupan awal: Kabupaten Banyumas")

    if st.button("🔄 Perbarui Data Live Sekarang", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.success(f"🟢 **Live Sync:** {waktu_tarik}")
    st.divider()

    # Filter 1: Rentang Waktu
    pilihan_jenis = st.radio(
        "Rentang Waktu Grafik:",
        options=[
            "Semua (14 Hari)",
            "Historis (7 Hari Lalu)",
            "Prediksi (7 Hari Depan)",
        ],
        index=0,
    )

    # Filter 2: Kabupaten (Default langsung fokus ke Kabupaten Banyumas)
    daftar_kabupaten = [
        "Kabupaten Banyumas",
        "Semua Kabupaten (Banyumas, Cilacap, Tegal, dll.)",
    ] + sorted([
        k for k in df_current["kabupaten"].unique() if k != "Kabupaten Banyumas"
    ])
    pilihan_kabupaten = st.selectbox(
        "Pilih Kabupaten / Kota:",
        options=daftar_kabupaten,
        index=0,
    )

    if pilihan_kabupaten == "Semua Kabupaten (Banyumas, Cilacap, Tegal, dll.)":
        df_sub_kab = df_current
    else:
        df_sub_kab = df_current[df_current["kabupaten"] == pilihan_kabupaten]

    # Filter 3: Klaster Wilayah / Zonasi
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

    # Filter 4: Kecamatan
    pilihan_kecamatan = st.multiselect(
        f"Pilih Kecamatan ({len(opsi_kecamatan)} tersedia):",
        options=opsi_kecamatan,
        default=opsi_kecamatan,
    )

    st.divider()
    st.info(
        "**Hierarki Wilayah:**\n"
        "- **Purwokerto Utara** (Grendeng/Unsoed) adalah kecamatan di bawah"
        " **Kabupaten Banyumas**.\n"
        "- Tersedia **27 Kecamatan lengkap** di Banyumas + **Cilacap, Tegal,"
        " Brebes, Purbalingga, Banjarnegara, Kebumen**."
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
# 4. RINGKASAN CUACA SAAT INI
# ==========================================
st.markdown(
    '<div class="weather-eyebrow">Pemantauan cuaca • Banyumas Raya</div>'
    '<h1 class="weather-heading">Cuaca Banyumas &amp; Sekitarnya</h1>'
    '<div class="weather-description">'
    "Kondisi terkini dan prakiraan cuaca untuk wilayah pilihanmu."
    "</div>",
    unsafe_allow_html=True,
)
st.caption(
    f"Area aktif: **{pilihan_kabupaten}** · **{pilihan_wilayah}** · "
    f"{len(pilihan_kecamatan)} kecamatan · Diperbarui {waktu_tarik}"
)

suhu_now = df_curr_filtered["suhu_sekarang"].mean()
suhu_min_now = df_curr_filtered["suhu_sekarang"].min()
suhu_max_now = df_curr_filtered["suhu_sekarang"].max()
hujan_now = df_curr_filtered["hujan_sekarang"].mean()
kec_hujan = int((df_curr_filtered["hujan_sekarang"] > 0).sum())
lembap_now = df_curr_filtered["kelembapan_sekarang"].mean()
angin_now = df_curr_filtered["angin_sekarang"].mean()
angin_max_now = df_curr_filtered["angin_sekarang"].max()
lokasi_aktif = (
    pilihan_kecamatan[0]
    if len(pilihan_kecamatan) == 1
    else f"{len(pilihan_kecamatan)} kecamatan terpilih"
)

st.markdown(
    '<div class="weather-section-label">Kondisi saat ini</div>',
    unsafe_allow_html=True,
)
col_weather, col_highlights = st.columns([1.05, 1.65], gap="medium")

with col_weather:
    st.markdown(
        '<div class="weather-hero">'
        '<div class="weather-hero-top">'
        '<span class="weather-hero-label">CUACA SEKARANG</span>'
        '<span class="weather-live-pill">● LIVE</span>'
        "</div>"
        f'<div class="weather-hero-location">{lokasi_aktif}</div>'
        f'<div class="weather-hero-temperature">{suhu_now:.1f}'
        '<span>°C</span></div>'
        '<div class="weather-hero-description">'
        f"Rata-rata suhu · {suhu_min_now:.1f}° – {suhu_max_now:.1f}°"
        "</div>"
        '<div class="weather-hero-footer">'
        f'<span>🌧️ Hujan {hujan_now:.1f} mm</span>'
        f"<span>{waktu_tarik}</span>"
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )

with col_highlights:
    st.markdown(
        '<div class="weather-section-label weather-highlights-title">'
        "Ringkasan hari ini</div>",
        unsafe_allow_html=True,
    )
    highlight_row_1 = st.columns(2)
    with highlight_row_1[0]:
        st.metric(
            label="🍃 Kecepatan angin",
            value=f"{angin_now:.1f} km/h",
            delta=f"Maks. {angin_max_now:.1f} km/h",
            delta_color="off",
        )
    with highlight_row_1[1]:
        st.metric(
            label="💧 Kelembapan",
            value=f"{lembap_now:.0f}%",
            delta="Rata-rata area",
            delta_color="off",
        )

    highlight_row_2 = st.columns(2)
    with highlight_row_2[0]:
        st.metric(
            label="🌧️ Curah hujan",
            value=f"{hujan_now:.1f} mm",
            delta=(
                f"{kec_hujan} kecamatan terukur hujan"
                if kec_hujan
                else "Belum ada hujan terukur"
            ),
            delta_color="off",
        )
    with highlight_row_2[1]:
        st.metric(
            label="📍 Wilayah dipantau",
            value=f"{len(df_curr_filtered)}",
            delta="Kecamatan aktif",
            delta_color="off",
        )

df_unsoed = df_curr_filtered[
    df_curr_filtered["kecamatan"] == "Purwokerto Utara"
]
if not df_unsoed.empty:
    suhu_unsoed = df_unsoed.iloc[0]["suhu_sekarang"]
    df_pembanding = df_curr_filtered[
        df_curr_filtered["kecamatan"] != "Purwokerto Utara"
    ]
    if not df_pembanding.empty:
        selisih_suhu = (
            suhu_unsoed - df_pembanding["suhu_sekarang"].mean()
        )
        kondisi_suhu = (
            "lebih hangat"
            if selisih_suhu >= 0
            else "lebih sejuk"
        )
        insight = (
            "Purwokerto Utara (Unsoed) saat ini "
            f"<strong>{suhu_unsoed:.1f} °C</strong>, "
            f"<strong>{abs(selisih_suhu):.1f} °C {kondisi_suhu}</strong> dibanding "
            f"rata-rata {len(df_pembanding)} kecamatan pembanding."
        )
    else:
        insight = (
            "Purwokerto Utara (Unsoed) saat ini "
            f"<strong>{suhu_unsoed:.1f} °C</strong>. "
            "Pilih kecamatan lain untuk membandingkan kondisinya."
        )
    insight_title = "Fokus Unsoed"
else:
    kec_terhangat = df_curr_filtered.loc[
        df_curr_filtered["suhu_sekarang"].idxmax()
    ]
    kec_tersejuk = df_curr_filtered.loc[
        df_curr_filtered["suhu_sekarang"].idxmin()
    ]
    insight = (
        f"Area terhangat: <strong>{kec_terhangat['kecamatan']} "
        f"({kec_terhangat['suhu_sekarang']:.1f} °C)</strong> · "
        f"area tersejuk: <strong>{kec_tersejuk['kecamatan']} "
        f"({kec_tersejuk['suhu_sekarang']:.1f} °C)</strong>."
    )
    insight_title = "Insight area terpilih"

st.markdown(
    '<div class="insight-card">'
    '<div class="insight-mark">✦</div>'
    '<div><div class="insight-title">'
    f"{insight_title}</div><div class=\"insight-copy\">{insight}</div></div>"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown("---")

# ==========================================
# 5. PRAKIRAAN HARIAN PER KECAMATAN
# ==========================================
st.markdown(
    '<div class="weather-section-label">Prakiraan wilayah</div>',
    unsafe_allow_html=True,
)
st.subheader("Prakiraan 7 hari")

if df_forecast.empty:
    st.info("Data prakiraan belum tersedia untuk pilihan wilayah ini.")
else:
    df_forecast["tanggal"] = df_forecast["waktu"].dt.normalize()
    df_harian = (
        df_forecast.groupby(
            ["kabupaten", "wilayah", "kecamatan", "tanggal"],
            as_index=False,
        )
        .agg(
            suhu_min=("suhu_c", "min"),
            suhu_max=("suhu_c", "max"),
            hujan_harian=("curah_hujan_mm", "sum"),
        )
    )

    df_ringkasan_harian = (
        df_harian.groupby("tanggal", as_index=False)
        .agg(
            suhu_min=("suhu_min", "mean"),
            suhu_max=("suhu_max", "mean"),
            hujan_harian=("hujan_harian", "mean"),
        )
        .sort_values("tanggal")
    )
    hari_indonesia = [
        "Senin",
        "Selasa",
        "Rabu",
        "Kamis",
        "Jumat",
        "Sabtu",
        "Minggu",
    ]
    cards = []
    for index, baris in df_ringkasan_harian.iterrows():
        tanggal = pd.Timestamp(baris["tanggal"])
        hujan = baris["hujan_harian"]
        ikon = "🌧️" if hujan >= 10 else "🌦️" if hujan >= 1 else "☁️"
        nama_hari = (
            "Hari ini"
            if index == df_ringkasan_harian.index[0]
            else hari_indonesia[tanggal.dayofweek]
        )
        card_class = "forecast-card is-today" if index == 0 else "forecast-card"
        cards.append(
            f'<div class="{card_class}">'
            f'<span class="forecast-day">{nama_hari}</span>'
            f'<span class="forecast-date">{tanggal.strftime("%d %b")}</span>'
            f'<span class="forecast-icon">{ikon}</span>'
            f'<span class="forecast-temperature">'
            f'{baris["suhu_min"]:.0f}° – {baris["suhu_max"]:.0f}°</span>'
            f'<span class="forecast-detail">Rata-rata area</span>'
            f'<span class="forecast-rain">Hujan {hujan:.1f} mm</span>'
            "</div>"
        )

    col_forecast, col_rain = st.columns([3.2, 1.15])
    with col_forecast:
        st.markdown(
            f'<div class="forecast-grid">{"".join(cards)}</div>',
            unsafe_allow_html=True,
        )
        st.caption(
            "Ringkasan suhu dan rata-rata akumulasi hujan harian untuk area "
            "yang dipilih; hujan ditampilkan dalam mm, bukan probabilitas."
        )

    with col_rain:
        fig_rain = px.bar(
            df_ringkasan_harian.assign(
                hari=df_ringkasan_harian["tanggal"]
                .dt.dayofweek.map({
                    0: "Sen",
                    1: "Sel",
                    2: "Rab",
                    3: "Kam",
                    4: "Jum",
                    5: "Sab",
                    6: "Min",
                })
            ),
            x="hari",
            y="hujan_harian",
            text_auto=".1f",
            labels={"hari": "Hari", "hujan_harian": "Hujan (mm)"},
        )
        fig_rain.update_traces(
            marker_color="#9EDFF7",
            textfont_color="#F3F4F6",
            hovertemplate="%{x}<br>Hujan rata-rata: %{y:.1f} mm<extra></extra>",
        )
        fig_rain.update_layout(
            height=205,
            margin={"r": 8, "t": 12, "l": 8, "b": 8},
            paper_bgcolor="#191A1F",
            plot_bgcolor="#191A1F",
            font={"color": "#E5E7EB", "size": 10},
            showlegend=False,
            xaxis={"title": None, "tickfont": {"color": "#A7AAB2"}},
            yaxis={
                "title": None,
                "gridcolor": "#34353B",
                "zerolinecolor": "#34353B",
                "tickfont": {"color": "#A7AAB2"},
            },
        )
        st.caption("Estimasi hujan harian · mm")
        st.plotly_chart(
            fig_rain,
            use_container_width=True,
            config={"displayModeBar": False},
        )

    def ringkasan_harian(baris):
        hujan = baris["hujan_harian"]
        if hujan >= 20:
            ikon = "🌧️"
        elif hujan >= 1:
            ikon = "🌦️"
        else:
            ikon = "☁️"
        return (
            f"{ikon} {baris['suhu_min']:.0f}–{baris['suhu_max']:.0f} °C"
            f"\nHujan {hujan:.1f} mm"
        )

    df_harian["ringkasan"] = df_harian.apply(ringkasan_harian, axis=1)
    kolom_hari = sorted(df_harian["tanggal"].unique())
    df_prakiraan = df_harian.pivot(
        index=["kabupaten", "kecamatan"],
        columns="tanggal",
        values="ringkasan",
    ).reset_index()
    df_prakiraan.columns.name = None

    if pilihan_kabupaten == "Semua Kabupaten (Banyumas, Cilacap, Tegal, dll.)":
        df_prakiraan = df_prakiraan.rename(
            columns={"kabupaten": "Kabupaten / Kota", "kecamatan": "Kecamatan"}
        )
    else:
        df_prakiraan = df_prakiraan.drop(columns="kabupaten").rename(
            columns={"kecamatan": "Kecamatan"}
        )

    nama_hari = {
        0: "Sen",
        1: "Sel",
        2: "Rab",
        3: "Kam",
        4: "Jum",
        5: "Sab",
        6: "Min",
    }
    kolom_tanggal = {
        tanggal: (
            f"{nama_hari[pd.Timestamp(tanggal).dayofweek]}, "
            f"{pd.Timestamp(tanggal).strftime('%d %b')}"
        )
        for tanggal in kolom_hari
    }
    df_prakiraan = df_prakiraan.rename(columns=kolom_tanggal)
    with st.expander("Lihat prakiraan per kecamatan", expanded=False):
        st.dataframe(
            df_prakiraan,
            use_container_width=True,
            hide_index=True,
            height=min(540, 42 + 35 * len(df_prakiraan)),
        )

# ==========================================
# 6. VISUALISASI UTAMA (PETA REAL-TIME & TREN GRAFIK)
# ==========================================
st.markdown(
    '<div class="weather-section-label">Analisis cuaca</div>',
    unsafe_allow_html=True,
)
# ==========================================
col_kiri, col_kanan = st.columns([1.35, 1], gap="medium")

with col_kiri:
    st.subheader("🗺️ Peta Cuaca Interaktif")
    st.caption(
        "Pilih marker kecamatan untuk melihat detail. Warna menunjukkan suhu, "
        "sedangkan ukuran marker menunjukkan kelembapan."
    )
    map_data_json = df_curr_filtered[[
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
    ]].to_json(orient="records", force_ascii=False)
    map_data_json = (
        map_data_json.replace("&", "\\u0026")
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
        .replace(
            "// __WEATHER_POINTS__",
            f"const weatherPoints = {map_data_json};",
        )
        .replace(
            "// __WEATHER_MAP_JS__",
            (ASSET_DIR / "weather_map.js").read_text(encoding="utf-8"),
        )
    )
    components.html(map_html, height=550, scrolling=False)

with col_kanan:
    st.subheader("📈 Tren suhu")
    st.caption(f"Per jam · {pilihan_jenis}")
    if len(pilihan_kecamatan) > 8:
        group_col = (
            "kabupaten"
            if pilihan_kabupaten
            == "Semua Kabupaten (Banyumas, Cilacap, Tegal, dll.)"
            else "wilayah"
        )
        df_line_plot = (
            df_hour_filtered.groupby(["waktu", group_col], as_index=False)[
                "suhu_c"
            ]
            .mean()
            .round(2)
        )
        color_col = group_col
        st.caption(
            f"ℹ️ Menampilkan rata-rata per **{group_col.title()}** agar grafik"
            " tetap terbaca rapi."
        )
    else:
        df_line_plot = df_hour_filtered
        color_col = "kecamatan"

    fig_line = px.line(
        df_line_plot,
        x="waktu",
        y="suhu_c",
        color=color_col,
        labels={
            "waktu": "Waktu (WIB)",
            "suhu_c": "Suhu (°C)",
            "kecamatan": "Kecamatan",
            "wilayah": "Klaster Wilayah",
            "kabupaten": "Kabupaten / Kota",
        },
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    fig_line.update_layout(
        margin={"r": 10, "t": 10, "l": 10, "b": 10},
        height=400,
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
        ),
        paper_bgcolor="#191A1F",
        plot_bgcolor="#191A1F",
        font={"color": "#E5E7EB"},
        xaxis={"gridcolor": "#34353B", "zerolinecolor": "#34353B"},
        yaxis={"gridcolor": "#34353B", "zerolinecolor": "#34353B"},
    )
    st.plotly_chart(fig_line, use_container_width=True)

# Grafik Batang: Perbandingan Suhu Saat Ini per Kecamatan
st.subheader("🌡️ Perbandingan Suhu Aktual Saat Ini di Setiap Kecamatan (°C)")
df_curr_sorted = df_curr_filtered.sort_values(
    by="suhu_sekarang", ascending=False
)
bar_color_col = (
    "kabupaten"
    if pilihan_kabupaten == "Semua Kabupaten (Banyumas, Cilacap, Tegal, dll.)"
    else "wilayah"
)
fig_bar = px.bar(
    df_curr_sorted,
    x="kecamatan",
    y="suhu_sekarang",
    color=bar_color_col,
    text_auto=".1f",
    labels={
        "kecamatan": "Kecamatan",
        "suhu_sekarang": "Suhu Saat Ini (°C)",
        "wilayah": "Klaster Wilayah",
        "kabupaten": "Kabupaten / Kota",
    },
    color_discrete_sequence=px.colors.qualitative.Prism,
)
fig_bar.update_layout(
    margin={"r": 10, "t": 10, "l": 10, "b": 10},
    height=360,
    xaxis_tickangle=-35,
    paper_bgcolor="#191A1F",
    plot_bgcolor="#191A1F",
    font={"color": "#E5E7EB"},
    xaxis={"gridcolor": "#34353B", "zerolinecolor": "#34353B"},
    yaxis={"gridcolor": "#34353B", "zerolinecolor": "#34353B"},
)
st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("---")

# ==========================================
# 7. REKAP LENGKAP PER KECAMATAN & PER KABUPATEN
# ==========================================
st.subheader("📊 Rekap Data Cuaca Lengkap (Tingkat Kecamatan & Kabupaten)")
tab_kec, tab_kab, tab_jam = st.tabs([
    f"📍 Data per Kecamatan ({len(df_curr_filtered)} Wilayah)",
    "🏛️ Rekap Tingkat Kabupaten / Kota",
    "🕒 Data Mentah Per Jam (14 Hari)",
])

with tab_kec:
    df_stat_jam = (
        df_hour_filtered.groupby("kecamatan", as_index=False)
        .agg(
            suhu_rata_periode=("suhu_c", "mean"),
            suhu_max_periode=("suhu_c", "max"),
            total_hujan_mm=("curah_hujan_mm", "sum"),
        )
        .round(1)
    )
    df_rekap_kec = pd.merge(
        df_curr_filtered[[
            "kabupaten",
            "wilayah",
            "kecamatan",
            "kelurahan_utama",
            "suhu_sekarang",
            "kelembapan_sekarang",
            "hujan_sekarang",
            "angin_sekarang",
        ]],
        df_stat_jam,
        on="kecamatan",
    )
    df_rekap_kec.columns = [
        "Kabupaten / Kota",
        "Klaster Wilayah",
        "Kecamatan",
        "Cakupan Kelurahan / Area",
        "Suhu Sekarang (°C)",
        "Kelembapan (%)",
        "Hujan Sekarang (mm)",
        "Angin (km/h)",
        "Rata-rata Suhu (°C)",
        "Suhu Tertinggi (°C)",
        "Akumulasi Hujan (mm)",
    ]
    with st.expander("Lihat tabel data per kecamatan", expanded=False):
        st.dataframe(
            df_rekap_kec, use_container_width=True, hide_index=True, height=420
        )

with tab_kab:
    df_rekap_kab = (
        df_current.groupby(["kabupaten"], as_index=False)
        .agg(
            jumlah_titik_kecamatan=("kecamatan", "count"),
            suhu_rata_sekarang=("suhu_sekarang", "mean"),
            suhu_min_sekarang=("suhu_sekarang", "min"),
            suhu_max_sekarang=("suhu_sekarang", "max"),
            kelembapan_rata=("kelembapan_sekarang", "mean"),
            hujan_rata_sekarang=("hujan_sekarang", "mean"),
            angin_rata_sekarang=("angin_sekarang", "mean"),
        )
        .round(1)
    )
    df_rekap_kab.columns = [
        "Kabupaten / Kota",
        "Jumlah Kecamatan Terdata",
        "Rata-rata Suhu Sekarang (°C)",
        "Suhu Terendah (°C)",
        "Suhu Tertinggi (°C)",
        "Rata-rata Kelembapan (%)",
        "Rata-rata Hujan Sekarang (mm)",
        "Rata-rata Angin (km/h)",
    ]
    with st.expander("Lihat tabel rekap kabupaten / kota", expanded=False):
        st.dataframe(df_rekap_kab, use_container_width=True, hide_index=True)

with tab_jam:
    with st.expander("Lihat data mentah per jam", expanded=False):
        st.dataframe(df_hour_filtered, use_container_width=True, height=320)
    csv_download = df_hour_filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Unduh Dataset Live Terfilter (CSV)",
        data=csv_download,
        file_name="cuaca_banyumas_purwokerto_sekitarnya.csv",
        mime="text/csv",
    )