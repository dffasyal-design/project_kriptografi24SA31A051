"""
Aplikasi Pesan Teks Rahasia Berbasis Web (Python + Flask)
==========================================================
Final Project - Enkripsi/Dekripsi pesan menggunakan AES,
serta verifikasi integritas data menggunakan hash SHA-256.

Fungsi utama sesuai format laporan:
    - enkripsi_pesan()
    - dekripsi_pesan()
    - hitung_hash()
    - verifikasi_hash()
"""

import base64
import hashlib
import io
import mimetypes
import secrets
import struct
import time
from flask import Flask, render_template, request, jsonify, send_file
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes

app = Flask(__name__)

# Penyimpanan riwayat sederhana (in-memory, akan reset saat server direstart)
RIWAYAT = []
MAX_RIWAYAT = 30


def catat_riwayat(jenis: str, ringkasan: str, hash_value: str = None):
    """Mencatat satu aktivitas (enkripsi/dekripsi) ke riwayat."""
    RIWAYAT.append({
        "waktu": time.strftime("%Y-%m-%d %H:%M:%S"),
        "jenis": jenis,
        "ringkasan": ringkasan,
        "hash": hash_value
    })
    # Batasi jumlah riwayat yang disimpan
    if len(RIWAYAT) > MAX_RIWAYAT:
        RIWAYAT.pop(0)


# --------------------------------------------------------------------
# FUNGSI-FUNGSI UTAMA (sesuai arsitektur program pada laporan)
# --------------------------------------------------------------------

def derive_key(password: str) -> bytes:
    """Menurunkan kunci AES 256-bit dari password menggunakan SHA-256."""
    return hashlib.sha256(password.encode("utf-8")).digest()


def hitung_hash(pesan: str) -> str:
    """Menghitung hash SHA-256 dari pesan asli (untuk verifikasi integritas)."""
    return hashlib.sha256(pesan.encode("utf-8")).hexdigest()


def enkripsi_pesan(pesan: str, password: str) -> dict:
    """
    Mengenkripsi pesan menggunakan AES (mode CBC).
    Mengembalikan ciphertext (base64) dan hash SHA-256 dari pesan asli.
    """
    key = derive_key(password)
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(pesan.encode("utf-8"), AES.block_size))

    # IV digabung di depan ciphertext supaya bisa dipakai saat dekripsi
    hasil = base64.b64encode(iv + ciphertext).decode("utf-8")
    hash_pesan = hitung_hash(pesan)

    return {"ciphertext": hasil, "hash": hash_pesan}


def dekripsi_pesan(ciphertext_b64: str, password: str) -> str:
    """Mendekripsi ciphertext (base64) menggunakan AES (mode CBC)."""
    key = derive_key(password)
    raw = base64.b64decode(ciphertext_b64)
    iv, ciphertext = raw[:16], raw[16:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pesan = unpad(cipher.decrypt(ciphertext), AES.block_size)
    return pesan.decode("utf-8")


def verifikasi_hash(pesan: str, hash_asli: str) -> bool:
    """Memverifikasi apakah hash pesan hasil dekripsi cocok dengan hash asli."""
    return hitung_hash(pesan) == hash_asli


def generate_kunci(panjang: int = 16) -> str:
    """Menghasilkan kunci/password acak yang kuat."""
    return secrets.token_urlsafe(panjang)


def enkripsi_file(file_bytes: bytes, nama_file: str, password: str) -> bytes:
    """
    Mengenkripsi isi file (bytes apa saja) menggunakan AES (mode CBC).
    Nama file asli disisipkan di dalam payload terenkripsi supaya bisa
    dikembalikan secara otomatis saat proses dekripsi.
    """
    key = derive_key(password)
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)

    nama_bytes = nama_file.encode("utf-8")
    # Header: 2 byte panjang nama file + nama file + isi file asli
    payload = struct.pack(">H", len(nama_bytes)) + nama_bytes + file_bytes

    ciphertext = cipher.encrypt(pad(payload, AES.block_size))
    return iv + ciphertext


def dekripsi_file(encrypted_bytes: bytes, password: str) -> tuple:
    """Mendekripsi file terenkripsi, mengembalikan (nama_file_asli, isi_file_asli)."""
    key = derive_key(password)
    iv, ciphertext = encrypted_bytes[:16], encrypted_bytes[16:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    payload = unpad(cipher.decrypt(ciphertext), AES.block_size)

    panjang_nama = struct.unpack(">H", payload[:2])[0]
    nama_file = payload[2:2 + panjang_nama].decode("utf-8")
    isi_file = payload[2 + panjang_nama:]
    return nama_file, isi_file


# --------------------------------------------------------------------
# ROUTE FLASK (antarmuka web)
# --------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/enkripsi", methods=["POST"])
def api_enkripsi():
    data = request.get_json()
    pesan = data.get("pesan", "")
    password = data.get("password", "")

    if not pesan or not password:
        return jsonify({"error": "Pesan dan password wajib diisi."}), 400

    hasil = enkripsi_pesan(pesan, password)

    ringkasan = pesan if len(pesan) <= 40 else pesan[:37] + "..."
    catat_riwayat("Enkripsi Teks", ringkasan, hasil["hash"])

    return jsonify(hasil)


@app.route("/api/dekripsi", methods=["POST"])
def api_dekripsi():
    data = request.get_json()
    ciphertext = data.get("ciphertext", "")
    password = data.get("password", "")
    hash_asli = data.get("hash", "")

    if not ciphertext or not password:
        return jsonify({"error": "Ciphertext dan password wajib diisi."}), 400

    try:
        pesan = dekripsi_pesan(ciphertext, password)
    except Exception:
        return jsonify({"error": "Gagal dekripsi. Password salah atau ciphertext tidak valid."}), 400

    hash_hasil = hitung_hash(pesan)
    terverifikasi = verifikasi_hash(pesan, hash_asli) if hash_asli else None

    ringkasan = pesan if len(pesan) <= 40 else pesan[:37] + "..."
    catat_riwayat("Dekripsi Teks", ringkasan, hash_hasil)

    return jsonify({
        "pesan": pesan,
        "hash_hasil": hash_hasil,
        "terverifikasi": terverifikasi
    })


@app.route("/api/generate-kunci", methods=["GET"])
def api_generate_kunci():
    """Menghasilkan kunci/password acak yang kuat untuk dipakai user."""
    return jsonify({"kunci": generate_kunci()})


@app.route("/api/enkripsi-file", methods=["POST"])
def api_enkripsi_file():
    file = request.files.get("file")
    password = request.form.get("password", "")

    if not file or not password:
        return jsonify({"error": "File dan password wajib diisi."}), 400

    file_bytes = file.read()
    hasil = enkripsi_file(file_bytes, file.filename, password)

    catat_riwayat("Enkripsi File", file.filename)

    buffer = io.BytesIO(hasil)
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=file.filename + ".enc",
        mimetype="application/octet-stream"
    )


@app.route("/api/dekripsi-file", methods=["POST"])
def api_dekripsi_file():
    file = request.files.get("file")
    password = request.form.get("password", "")

    if not file or not password:
        return jsonify({"error": "File dan password wajib diisi."}), 400

    try:
        encrypted_bytes = file.read()
        nama_asli, isi_asli = dekripsi_file(encrypted_bytes, password)
    except Exception:
        return jsonify({"error": "Gagal dekripsi. Password salah atau file tidak valid."}), 400

    catat_riwayat("Dekripsi File", nama_asli)

    mimetype = mimetypes.guess_type(nama_asli)[0] or "application/octet-stream"
    buffer = io.BytesIO(isi_asli)
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=nama_asli,
        mimetype=mimetype
    )


@app.route("/api/riwayat", methods=["GET"])
def api_riwayat():
    """Mengambil daftar riwayat aktivitas (terbaru di atas)."""
    return jsonify({"riwayat": list(reversed(RIWAYAT))})


@app.route("/api/riwayat/hapus", methods=["POST"])
def api_hapus_riwayat():
    """Menghapus semua riwayat aktivitas."""
    RIWAYAT.clear()
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
