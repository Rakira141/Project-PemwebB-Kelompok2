# Dashboard Cuaca Banyumas & Sekitarnya (Geoaether Banyumas)

Dashboard interaktif berbasis web dengan tata letak Bento Grid untuk memantau kondisi cuaca dan prakiraan secara real-time di *27 kecamatan Kabupaten Banyumas, termasuk kawasan **Purwokerto Utara* dan kampus *Universitas Jenderal Soedirman (Unsoed)*, serta beberapa wilayah kabupaten sekitar (Cilacap, Tegal, Brebes, Purbalingga, Banjarnegara, dan Kebumen).

## Fitur

- Navigasi Multi-Halaman:
  - Dashboard Overview: Menampilkan Hero Banner, tiga kartu KPI utama (suhu aktual & selisih rata-rata wilayah, kelembapan & tekanan udara, serta curah hujan & kecepatan angin), peta sebaran titik pantau, grafik tren 48 jam (stepped line), dan grafik intensitas hujan 24 jam dengan penanda waktu Now.
  - Seleksi & Analisis Wilayah: Perbandingan beberapa kecamatan sekaligus menggunakan horizontal bar chart peringkat suhu dan line chart tren per jam.
  - Katalog Stasiun & Data: Tampilan kartu ringkas untuk seluruh 35 titik pantau, tabel lengkap di dalam expander, serta unduhan CSV sesuai filter aktif.
- Peta Interaktif: Marker per titik wilayah dengan warna marker yang menunjukkan suhu udara, ukuran marker yang menunjukkan kelembapan relatif, dan titik fokus Purwokerto Utara (kawasan Unsoed).
- Filter Interaktif Berjenjang: Filter berdasarkan kabupaten/kota, klaster mikroklimat wilayah, dan fokus kecamatan utama.
- Performa & Penanganan Eror: Cache data API selama 30 menit (@st.cache_data), indikator proses pemuatan (spinner), serta pesan peringatan jika API gagal diakses.

## Sumber dan cakupan data

Data cuaca diambil dari [Open-Meteo Forecast API](https://open-meteo.com/en/docs) untuk 35 koordinat wilayah yang didefinisikan di app.py. Variabel yang digunakan meliputi suhu udara (temperature_2m), kelembapan relatif (relative_humidity_2m), curah hujan (precipitation), kecepatan angin (wind_speed_10m), hembusan angin maksimum (wind_gusts_10m), dan tekanan permukaan (surface_pressure). Aplikasi mengambil data per jam untuk dua hari sebelumnya dan tujuh hari prakiraan ke depan dengan zona waktu Asia/Jakarta.

Data ini berasal dari layanan API berbasis model cuaca, *bukan pengukuran langsung dari sensor cuaca di setiap kecamatan*. Koordinat pada peta merupakan titik representatif wilayah, bukan batas administrasi kecamatan.

Baris dengan nilai waktu atau variabel cuaca penting yang kosong dibersihkan dari analisis menggunakan *Pandas* sebelum visualisasi ditampilkan.

Peta menggunakan [Plotly](https://plotly.com/python/) (px.scatter_map) dengan basemap [Carto Positron](https://carto.com/basemaps/) dan kontributor [OpenStreetMap](https://www.openstreetmap.org/copyright). Koneksi internet diperlukan untuk memuat API, pustaka grafik, dan tile peta.

## Teknologi

- Python
- Pandas
- Streamlit
- Plotly
- Requests
- HTML dan CSS

## Menjalankan secara lokal

Pastikan Python sudah terpasang, lalu jalankan perintah berikut dari folder proyek:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py

## Struktur proyek

```text
.
├── README.md
├── app.py
├── fetch_data.py
├── requirements.txt
└── .streamlit/
    └── config.toml
```

## Anggota Kelompok (Kelompok 2)

1. *K1D025046* — Ghaitsa Kamillia Al Muthi'ah
2. *K1D025048* — Yudhistira Dwiki Saputra
3. *K1D025050* — Athar Fikri Kamaluddin
4. *K1D025073* — ArrohMansyah Al Hakim

## Referensi
- Open-Meteo API Documentation
- Streamlit Documentation
- Plotly Python Documentation
- OpenStreetMap Copyright and Attribution

## Vidio presentasi

https://drive.google.com/file/d/1LEGn7F_oxgP-oVwfJMPxQrqw71TLL_yc/view?usp=sharing
