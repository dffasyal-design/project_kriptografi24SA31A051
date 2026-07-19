# Aplikasi Pesan Teks Rahasia (Web) — AES + SHA-256

Aplikasi web sederhana menggunakan **Python (Flask)** untuk mengenkripsi dan
mendekripsi pesan teks dengan algoritma **AES**, serta memverifikasi
integritas pesan menggunakan **hash SHA-256**. Cocok dipakai sebagai Final
Project sesuai format laporan (Aplikasi Pesan Teks Rahasia Berbasis Mobile/Web).

## Struktur Proyek

```
pesan_rahasia/
├── app.py                 # Backend Flask + fungsi enkripsi/dekripsi/hash
├── requirements.txt        # Daftar dependensi Python
└── templates/
    └── index.html          # Tampilan web (HTML/CSS/JS)
```

## Fungsi Utama (app.py)

| Fungsi              | Keterangan                                             |
|----------------------|--------------------------------------------------------|
| `enkripsi_pesan()`   | Mengenkripsi pesan dengan AES (mode CBC) menggunakan kunci dari password |
| `dekripsi_pesan()`   | Mendekripsi ciphertext kembali menjadi pesan asli       |
| `hitung_hash()`      | Menghitung hash SHA-256 dari sebuah pesan               |
| `verifikasi_hash()`  | Membandingkan hash pesan hasil dekripsi dengan hash asli|
| `enkripsi_file()`    | Mengenkripsi isi file apa saja (dokumen, gambar, dll) menggunakan AES |
| `dekripsi_file()`    | Mendekripsi file `.enc` kembali menjadi file asli (nama file otomatis dikembalikan) |
| `generate_kunci()`   | Menghasilkan kunci/password acak yang kuat              |
| `catat_riwayat()`    | Mencatat setiap aktivitas enkripsi/dekripsi ke riwayat   |

## Fitur Tambahan

- **🔒 Enkripsi/Dekripsi File** — bukan cuma teks, kamu juga bisa mengenkripsi file apa saja (dokumen, gambar, dll). File terenkripsi diunduh dengan ekstensi `.enc`, dan saat didekripsi nama file aslinya otomatis dikembalikan.
- **🎲 Generate Kunci Acak** — klik ikon dadu di sebelah kolom kunci untuk mendapatkan password acak yang kuat, tanpa perlu memikirkan kunci sendiri.
- **📜 Riwayat Aktivitas** — setiap aktivitas enkripsi/dekripsi (teks maupun file) otomatis tercatat di bagian bawah halaman, lengkap dengan waktu, jenis aktivitas, dan hash-nya. Bisa di-refresh atau dihapus semua.
  > Catatan: riwayat disimpan sementara di memori server (bukan database), jadi akan hilang jika server di-restart.

## Cara Menjalankan Aplikasi

1. **Pastikan Python 3 sudah terpasang** (cek dengan `python3 --version`).
2. **Buka terminal**, masuk ke folder proyek:
   ```bash
   cd pesan_rahasia
   ```
3. **(Opsional tapi disarankan) Buat virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```
4. **Install dependensi:**
   ```bash
   pip install -r requirements.txt
   ```
5. **Jalankan aplikasi:**
   ```bash
   python3 app.py
   ```
6. Akan muncul output seperti:
   ```
   * Running on http://127.0.0.1:5000
   ```
7. **Buka browser**, akses alamat: `http://127.0.0.1:5000`

## Cara Menggunakan Aplikasi (di Browser)

### A. Mengenkripsi Pesan
1. Pada panel kiri **"Enkripsi"**, ketik pesan yang ingin dirahasiakan di
   kolom **Pesan asli**, misalnya: `Ini adalah pesan rahasia.`
2. Masukkan **kunci/password** bebas, misalnya: `kunci123`
   (kunci ini wajib diingat, karena dipakai lagi saat dekripsi).
3. Klik tombol **"Enkripsi Pesan"**.
4. Aplikasi akan menampilkan:
   - **Ciphertext** — hasil pesan terenkripsi (acak/tidak terbaca)
   - **Hash SHA-256** — sidik jari digital dari pesan asli
5. Klik tombol **"Salin"** pada masing-masing kotak untuk menyalin nilainya.

### B. Mendekripsi & Memverifikasi Pesan
1. Pada panel kanan **"Dekripsi & Verifikasi"**, tempel **ciphertext**
   yang didapat dari langkah enkripsi.
2. Masukkan **password yang sama** dengan yang dipakai saat mengenkripsi.
3. *(Opsional)* Tempel juga **hash asli** dari langkah enkripsi untuk
   memverifikasi integritas pesan.
4. Klik tombol **"Dekripsi & Verifikasi"**.
5. Aplikasi akan menampilkan:
   - **Pesan hasil dekripsi** (harus sama dengan pesan asli)
   - **Hash hasil dekripsi**
   - Status verifikasi:
     - ✓ **Berhasil** — jika hash cocok, artinya pesan tidak berubah/rusak.
     - ✗ **Gagal** — jika hash tidak cocok, artinya ada perubahan pada pesan
       atau kesalahan proses.

### C. Mengenkripsi & Mendekripsi File
1. Pada bagian **"Enkripsi & Dekripsi File"**, klik kotak **"Klik untuk memilih file"** di panel kiri, pilih file apa saja dari komputer.
2. Isi kunci/password (atau klik ikon 🎲 untuk generate otomatis).
3. Klik **"Enkripsi File"** → akan muncul tombol download file `.enc`.
4. Untuk mendekripsi, pindah ke panel kanan, pilih file `.enc` tadi, isi password yang sama, klik **"Dekripsi File"** → file asli akan bisa diunduh kembali dengan nama file yang sama seperti semula.

### D. Melihat Riwayat Aktivitas
- Scroll ke bagian **"Riwayat Aktivitas"** di bawah halaman untuk melihat log semua enkripsi/dekripsi yang pernah dilakukan (waktu, jenis, ringkasan, dan hash).
- Klik **"Refresh"** untuk memuat ulang, atau **"Hapus Semua"** untuk mengosongkan riwayat.

### Catatan Penting
- Jika **password salah** saat dekripsi, aplikasi akan menampilkan pesan
  error "Gagal dekripsi. Password salah atau ciphertext tidak valid."
  Ini justru membuktikan bahwa enkripsi AES bekerja dengan baik (tidak bisa
  dibuka tanpa kunci yang benar).
- Ciphertext dan hash bisa disimpan/dikirim dengan aman karena berbentuk
  teks acak (base64/hex), bukan pesan asli.

## Contoh Penggunaan (untuk dilampirkan di laporan)

| Tahap              | Nilai                                                                 |
|---------------------|------------------------------------------------------------------------|
| Pesan Asli          | `Ini adalah pesan rahasia.`                                            |
| Password            | `kunci123`                                                             |
| Hasil Enkripsi      | (acak, contoh) `P0bLJ/nCEHUC9vIaCT41icIl91wwg7gn2Lc+pcO/je2Q2GrI21U3ATWWfC93GrAA` |
| Hash SHA-256        | `308c942a91b648ff88562843a334b19e9c5e774d1de46449a133675a10a452a` |
| Hasil Dekripsi      | `Ini adalah pesan rahasia.`                                            |
| Verifikasi          | Berhasil — hash cocok, integritas pesan terjaga.                       |

> Ambil tangkapan layar (screenshot) dari langkah A dan B di atas untuk
> dilampirkan pada halaman lampiran laporan, sesuai petunjuk penulisan
> laporan (poin C).

## Teknologi yang Digunakan
- **Python 3** — bahasa pemrograman utama
- **Flask** — web framework untuk membuat server & routing
- **PyCryptodome** — library untuk enkripsi AES
- **hashlib (built-in Python)** — untuk menghitung hash SHA-256
- **HTML/CSS/JavaScript** — antarmuka pengguna (frontend)

## Ide Pengembangan Selanjutnya
- Menambahkan fitur enkripsi file (bukan hanya teks).
- Menyimpan riwayat pesan terenkripsi ke database.
- Menambahkan autentikasi pengguna (login) sebelum mengakses fitur enkripsi.
- Mendukung algoritma enkripsi lain (misalnya RSA untuk pertukaran kunci).
