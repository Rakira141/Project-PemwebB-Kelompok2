# Dashboard Cuaca Banyumas & Sekitarnya

Dashboard interaktif untuk memantau kondisi cuaca dan prakiraan di Kabupaten
Banyumas, termasuk kawasan Purwokerto dan kampus Universitas Jenderal
Soedirman (Unsoed), serta beberapa wilayah kabupaten sekitar.

## Fitur

- Empat KPI: suhu, curah hujan, kelembapan, dan kecepatan angin.
- Peta interaktif dengan marker per titik wilayah. Warna marker menunjukkan
  suhu, ukuran marker menunjukkan kelembapan, dan marker Purwokerto Utara
  menandai fokus kawasan Unsoed.
- Grafik tren suhu, perbandingan suhu antarwilayah, dan ringkasan prakiraan
  tujuh hari.
- Filter rentang waktu, kabupaten/kota, klaster wilayah, dan kecamatan.
- Tabel ringkasan yang dapat dibuka saat diperlukan serta unduhan CSV untuk
  data per jam sesuai filter aktif.
- Cache data API selama 30 menit, indikator proses pemuatan, dan pesan jika
  API gagal atau data tidak lengkap.

## Sumber dan cakupan data

Data cuaca diambil dari [Open-Meteo Forecast API](https://open-meteo.com/en/docs)
untuk koordinat wilayah yang didefinisikan di `app.py`. Variabel yang digunakan
meliputi suhu, kelembapan relatif, curah hujan, dan kecepatan angin. Aplikasi
mengambil data per jam untuk tujuh hari sebelumnya dan tujuh hari prakiraan,
dengan zona waktu `Asia/Jakarta`.

Data ini berasal dari layanan API berbasis model cuaca, **bukan pengukuran
langsung dari sensor cuaca di setiap kecamatan**. Koordinat pada peta merupakan
titik representatif wilayah, bukan batas administrasi kecamatan.

Baris dengan nilai waktu atau variabel cuaca penting yang kosong dikeluarkan
dari analisis menggunakan Pandas. Jika ada baris yang dikeluarkan, aplikasi
menampilkan jumlahnya.

Peta menggunakan [Leaflet](https://leafletjs.com/) dan tile
[OpenStreetMap](https://www.openstreetmap.org/copyright). Koneksi internet
diperlukan untuk memuat API, pustaka peta, dan tile peta.

## Teknologi

- Python
- Pandas
- Streamlit
- Plotly
- Requests
- HTML, CSS, dan JavaScript

## Menjalankan secara lokal

Pastikan Python sudah terpasang, lalu jalankan perintah berikut dari folder
proyek:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Setelah aplikasi berjalan, buka alamat lokal yang ditampilkan Streamlit,
biasanya `http://localhost:8501`.

## Deploy ke Streamlit Community Cloud

1. Unggah folder proyek ke repository GitHub.
2. Pastikan `app.py`, `requirements.txt`, file CSS/HTML/JavaScript, dan folder
   `.streamlit` ikut masuk ke repository.
3. Di [Streamlit Community Cloud](https://share.streamlit.io/), buat aplikasi
   baru dari repository tersebut.
4. Pilih branch yang akan digunakan dan set **Main file path** ke `app.py`.
5. Deploy, lalu uji tautan publik: filter, peta, grafik, dan unduhan CSV.

Dashboard utama mengambil data langsung dari API, sehingga tidak memerlukan
dataset CSV lokal untuk dijalankan. `fetch_data.py` adalah skrip opsional untuk
mengambil snapshot CSV; file hasilnya tidak digunakan sebagai sumber utama
oleh `app.py`.

## Struktur proyek

```text
.
├── README.md
├── app.py
├── dashboard.css
├── weather_map.html
├── weather_map.css
├── weather_map.js
├── fetch_data.py
├── requirements.txt
└── .streamlit/
    └── config.toml
```

## Tim

Isi nama dan NIM anggota kelompok sebelum pengumpulan:

- Anggota 1 — Nama / NIM
- Anggota 2 — Nama / NIM
- Anggota 3 — Nama / NIM
- Anggota 4 — Nama / NIM

## Referensi

- [Open-Meteo API Documentation](https://open-meteo.com/en/docs)
- [Leaflet Documentation](https://leafletjs.com/reference.html)
- [OpenStreetMap Copyright and Attribution](https://www.openstreetmap.org/copyright)

## Vidio presentasi

https://drive.google.com/file/d/1LEGn7F_oxgP-oVwfJMPxQrqw71TLL_yc/view?usp=sharing
