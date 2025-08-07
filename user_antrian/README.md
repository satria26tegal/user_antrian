# Sistem Antrian Web

Aplikasi web sederhana untuk mengelola sistem antrian dengan fitur realtime update.

## Fitur

- ✅ Menampilkan nomor antrian saat ini
- ✅ Menampilkan daftar antrian
- ✅ Update realtime tanpa refresh halaman
- ✅ Tampilan responsif dan modern
- ✅ Tombol untuk menambah antrian baru
- ✅ Tombol untuk memanggil antrian berikutnya

## Cara Menjalankan

### 1. Install Dependensi

```bash
pip install -r requirements.txt
```

### 2. Jalankan Backend Flask

```bash
python app.py
```

Backend akan berjalan di `http://localhost:5000`

### 3. Buka Frontend

Buka file `index.html` di browser atau gunakan live server.

## Struktur File

- `app.py` - Backend Flask dengan API endpoints
- `index.html` - Halaman utama aplikasi
- `script.js` - JavaScript untuk interaksi frontend
- `style.css` - Styling CSS
- `requirements.txt` - Dependensi Python

## API Endpoints

- `GET /api/queue` - Mendapatkan data antrian saat ini
- `POST /api/queue/add` - Menambah antrian baru
- `POST /api/queue/next` - Memanggil antrian berikutnya

## Teknologi

- **Backend**: Flask (Python)
- **Frontend**: HTML, CSS, JavaScript
- **Realtime**: Polling setiap 3 detik
- **CORS**: Flask-CORS untuk akses cross-origin 