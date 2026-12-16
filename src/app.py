"""
Aplikasi web Waste Classification AI (kamera live).

Cara pakai:
    python src/app.py
lalu buka http://127.0.0.1:5000 di browser.

Kamera tampil langsung di browser (kualitas asli). Setiap 0,5 detik browser
mengirim satu gambar ke server ini, lalu server mengembalikan hasil tebakan.
"""

import io
import os
import threading
from pathlib import Path

import numpy as np
import tensorflow as tf
from flask import Flask, jsonify, render_template, request
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "waste_model.keras"
CLASS_FILE = ROOT / "models" / "class_names.txt"
IMG_SIZE = (224, 224)
# Bagian tengah gambar yang dibaca model (0,6 = 60% dari sisi terpendek).
# Makin kecil, makin sedikit latar belakang yang ikut terbaca.
# Harus sama dengan kotak putih di static/style.css (.guide height).
CROP = 0.6
# Jika diisi, gambar terakhir yang ditebak disimpan di folder ini (untuk cek).
DEBUG_DIR = os.environ.get("WCA_DEBUG_DIR")

# Lima jenis sampah mengikuti Pasal 15 ayat (1) huruf a-e Permen PU No. 03/PRT/M/2013.
# Warna wadah adalah pilihan proyek ini: Pasal 17 ayat (2) hanya mewajibkan
# wadah dibedakan bahan, bentuk, dan/atau warnanya, tanpa menetapkan warna tertentu.
BINS = {
    "merah": {"name": "Merah", "desc": "limbah B3", "color": "#c62828"},
    "hijau": {"name": "Hijau", "desc": "sampah mudah terurai", "color": "#2e7d32"},
    "kuning": {"name": "Kuning", "desc": "sampah guna ulang", "color": "#f9a825"},
    "biru": {"name": "Biru", "desc": "sampah daur ulang", "color": "#1565c0"},
    "abu": {"name": "Abu-abu", "desc": "sampah residu", "color": "#616161"},
}

# info tiap kelas model
# recycle:
#   "ya"     = bisa didaur ulang, perlu diolah dulu (Pasal 15 ayat 5)
#   "guna"   = bisa dipakai lagi tanpa diolah (Pasal 15 ayat 4)
#   "kompos" = mudah terurai, bisa dikompos (Pasal 15 ayat 3)
#   "khusus" = limbah B3, ke tempat khusus (Pasal 15 ayat 2)
#   "tidak"  = residu (Pasal 15 ayat 6)
CLASS_INFO = {
    "battery": {"name": "Baterai", "recycle": "khusus", "bin": "merah",
                "tip": "Jangan dibuang ke tempat sampah biasa. Kumpulkan dan "
                       "bawa ke drop box baterai atau tempat limbah B3."},
    "biological": {"name": "Sampah Organik", "recycle": "kompos", "bin": "hijau",
                   "tip": "Tidak didaur ulang, tapi bisa dijadikan kompos."},
    "brown-glass": {"name": "Kaca Cokelat", "recycle": "ya", "bin": "biru",
                    "tip": "Botol utuh bisa dipakai lagi. Kalau pecah, bungkus "
                           "dulu sebelum dibuang."},
    "cardboard": {"name": "Kardus", "recycle": "guna", "bin": "kuning",
                  "tip": "Lipat supaya hemat tempat. Pastikan tidak basah."},
    "clothes": {"name": "Pakaian", "recycle": "ya", "bin": "biru",
                "tip": "Jika masih layak pakai, donasikan atau pakai ulang."},
    "green-glass": {"name": "Kaca Hijau", "recycle": "ya", "bin": "biru",
                    "tip": "Botol utuh bisa dipakai lagi. Kalau pecah, bungkus "
                           "dulu sebelum dibuang."},
    "metal": {"name": "Logam / Kaleng", "recycle": "guna", "bin": "kuning",
              "tip": "Bilas kaleng dulu supaya tidak bau."},
    "multilayer": {"name": "Kemasan Multilayer", "recycle": "tidak", "bin": "abu",
                   "tip": "Bungkus snack dan sachet terbuat dari lapisan foil "
                          "dan plastik yang menempel, jadi buang ke residu. "
                          "Kemasan obat dan sisa obat termasuk limbah B3: "
                          "pisahkan dan bawa ke tempat limbah B3."},
    "paper": {"name": "Kertas", "recycle": "ya", "bin": "biru",
              "tip": "Pastikan kering dan tidak berminyak."},
    "plastic": {"name": "Plastik", "recycle": "ya", "bin": "biru",
                "tip": "Bilas dan keringkan dulu sebelum dibuang."},
    "shoes": {"name": "Sepatu", "recycle": "guna", "bin": "kuning",
              "tip": "Jika masih layak, donasikan atau perbaiki. Kalau sudah "
                     "rusak, buang ke residu."},
    "trash": {"name": "Sampah Campur", "recycle": "tidak", "bin": "abu",
              "tip": "Pilah dulu bagian yang bisa dipisahkan. Sisanya buang "
                     "ke tempat sampah residu."},
    "white-glass": {"name": "Kaca Bening", "recycle": "ya", "bin": "biru",
                    "tip": "Botol utuh bisa dipakai lagi. Kalau pecah, bungkus "
                           "dulu sebelum dibuang."},
}

app = Flask(__name__, template_folder=str(ROOT / "templates"),
            static_folder=str(ROOT / "static"))

model = tf.keras.models.load_model(MODEL_PATH)
class_names = CLASS_FILE.read_text(encoding="utf-8").splitlines()
lock = threading.Lock()  # model dipakai satu per satu


def predict(image):
    """Kembalikan peluang tiap kelas untuk satu gambar PIL."""
    if DEBUG_DIR:
        image.convert("RGB").save(Path(DEBUG_DIR) / "terakhir_penuh.jpg")
    # potong kotak di tengah, sesuai kotak putih di layar
    w, h = image.size
    s = int(min(w, h) * CROP)
    image = image.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2))
    image = image.convert("RGB").resize(IMG_SIZE)
    arr = np.expand_dims(np.array(image), axis=0)
    with lock:
        probs = model(arr, training=False).numpy()[0]
        if DEBUG_DIR:
            image.save(Path(DEBUG_DIR) / "terakhir.jpg")
            top = np.argsort(probs)[::-1][:3]
            (Path(DEBUG_DIR) / "terakhir.txt").write_text(
                "\n".join(f"{class_names[i]} {probs[i]:.1%}" for i in top))
        return probs


@app.route("/")
def index():
    items = [{**CLASS_INFO[c], "bin_color": BINS[CLASS_INFO[c]["bin"]]["color"]}
             for c in class_names]
    return render_template("index.html", items=items, bins=BINS.values())


@app.route("/predict", methods=["POST"])
def predict_route():
    file = request.files.get("image")
    if file is None:
        return jsonify(error="tidak ada gambar"), 400
    try:
        image = Image.open(io.BytesIO(file.read()))
    except Exception:
        return jsonify(error="gambar tidak bisa dibaca"), 400

    probs = predict(image)
    result = []
    for i in np.argsort(probs)[::-1]:
        info = CLASS_INFO[class_names[i]]
        result.append({**info, "prob": float(probs[i]), "bin": BINS[info["bin"]]})
    return jsonify(result)


# --- Halaman pengumpulan foto (untuk menambah data latih) ---
DATA_DIR = ROOT / "data"


@app.route("/kumpul")
def kumpul():
    folders = sorted(p.name for p in DATA_DIR.iterdir() if p.is_dir())
    return render_template("kumpul.html", folders=folders)


@app.route("/simpan", methods=["POST"])
def simpan():
    folder = request.form.get("folder", "")
    file = request.files.get("image")
    # hanya boleh ke folder kelas yang sudah ada
    if file is None or folder not in {p.name for p in DATA_DIR.iterdir() if p.is_dir()}:
        return jsonify(error="data tidak valid"), 400
    target = DATA_DIR / folder
    n = len(list(target.glob("foto_*.jpg"))) + 1
    path = target / f"foto_{n:03d}.jpg"
    while path.exists():
        n += 1
        path = target / f"foto_{n:03d}.jpg"
    Image.open(io.BytesIO(file.read())).convert("RGB").save(path, quality=90)
    return jsonify(saved=path.name, total=len(list(target.glob("*"))))


if __name__ == "__main__":
    print("Buka http://127.0.0.1:5000 di browser")
    app.run(host="127.0.0.1", port=5000, threaded=True)