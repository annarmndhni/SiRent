# Cara Menjalankan SiRent

Ikuti langkah-langkah berikut untuk menjalankan aplikasi SiRent di komputer lokal.

## 1. Persiapan

Pastikan Python sudah terpasang di komputer.

Buka folder proyek **SiRent** menggunakan Visual Studio Code, kemudian buka terminal melalui menu **Terminal → New Terminal**.

## 2. Instalasi Library

Pada terminal, jalankan perintah berikut untuk menginstal seluruh library yang dibutuhkan:

```bash
python -m pip install -r requirements.txt
```

Tunggu hingga proses instalasi selesai.

## 3. Menjalankan Aplikasi

Jalankan perintah berikut pada terminal:

```bash
python -m streamlit run app.py
```

Tunggu sampai Streamlit menampilkan alamat aplikasi di terminal.

## 4. Membuka Aplikasi

Buka browser, kemudian akses alamat berikut:

```text
http://localhost:8501
```

Aplikasi SiRent akan tampil di browser dan siap digunakan.

## 5. Menghentikan Aplikasi

Jika ingin menghentikan aplikasi, kembali ke terminal yang menjalankan SiRent, kemudian tekan `Ctrl + C`.
