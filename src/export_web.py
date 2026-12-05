"""
Menyiapkan versi website yang bisa di-deploy ke Vercel (tanpa server Python).

Cara pakai:
    python src/export_web.py

Model diubah ke format TFLite lalu disimpan di web/model.tflite, bersama
daftar kelas di web/classes.json. Di versi ini model berjalan langsung di
browser, jadi tidak perlu server TensorFlow.
"""

import json
import sys
from pathlib import Path

import tensorflow as tf

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
sys.path.insert(0, str(ROOT / "src"))
from app import BINS, CLASS_INFO  # noqa: E402  (pakai info kelas yang sama dengan web lokal)

model = tf.keras.models.load_model(ROOT / "models" / "waste_model.keras")
class_names = (ROOT / "models" / "class_names.txt").read_text(encoding="utf-8").splitlines()

# buang lapisan augmentasi (hanya dipakai saat latihan)
layers = [l for l in model.layers if l.name != "augmentasi"]
infer = tf.keras.Sequential([tf.keras.Input(shape=(224, 224, 3))] + layers)

converter = tf.lite.TFLiteConverter.from_keras_model(infer)
tflite = converter.convert()
WEB.mkdir(exist_ok=True)
(WEB / "model.tflite").write_bytes(tflite)

classes = [{**CLASS_INFO[c], "id": c, "bin": BINS[CLASS_INFO[c]["bin"]]} for c in class_names]
(WEB / "classes.json").write_text(json.dumps(classes, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"model.tflite: {len(tflite) / 1e6:.1f} MB, {len(classes)} kelas")
