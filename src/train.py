"""
Melatih model klasifikasi gambar sampah (versi 2).

Cara pakai:
    python src/train.py

Program ini membaca foto dari folder data/, melatih model (transfer learning
dari MobileNetV2), lalu menyimpan model ke models/waste_model.keras.
Model lama disimpan dulu sebagai models/waste_model_v1.keras.

Perbaikan dari versi 1:
1. Warna foto diubah ke rentang -1..1, sesuai yang diharapkan MobileNetV2
   (versi 1 memakai 0..1, jadi model dasarnya kurang "melihat" dengan benar).
2. Augmentasi: foto latih diputar, dibalik, di-zoom, dan diubah terangnya
   secara acak, supaya model tahan terhadap kondisi kamera asli.
3. Bobot kelas: kelas dengan foto sedikit diberi bobot lebih besar
   (pakaian punya 5.325 foto, kaca cokelat hanya 607).
4. Fine-tuning: setelah tahap 1, sebagian lapisan atas MobileNetV2 ikut
   dilatih ulang dengan langkah belajar kecil.
5. Akurasi tiap kelas dan kelas yang sering tertukar dicatat ke
   models/evaluasi.txt untuk laporan.
"""

import shutil
from pathlib import Path

import numpy as np
import tensorflow as tf
from sklearn.metrics import classification_report, f1_score
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2

# --- Pengaturan dasar ---
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MODEL_DIR = ROOT / "models"
IMG_SIZE = (224, 224)   # ukuran foto yang dibaca model
BATCH_SIZE = 16         # berapa foto diproses sekaligus (kecil = hemat memori)
EPOCHS_HEAD = 5         # tahap 1: hanya lapisan baru yang belajar
EPOCHS_FINE = 5         # tahap 2: fine-tuning lapisan atas MobileNetV2
FINE_TUNE_LAYERS = 40   # jumlah lapisan atas MobileNetV2 yang dibuka


def load_datasets():
    """Membaca foto dari data/ dan membaginya jadi set latih dan set uji."""
    common = dict(validation_split=0.2, seed=123, image_size=IMG_SIZE, batch_size=BATCH_SIZE)
    train_ds = tf.keras.utils.image_dataset_from_directory(DATA_DIR, subset="training", **common)
    val_ds = tf.keras.utils.image_dataset_from_directory(DATA_DIR, subset="validation", **common)
    class_names = train_ds.class_names

    auto = tf.data.AUTOTUNE
    return train_ds.prefetch(auto), val_ds.prefetch(auto), class_names


def class_weights(class_names):
    """Bobot tiap kelas: makin sedikit fotonya, makin besar bobotnya."""
    counts = np.array([len(list((DATA_DIR / c).glob("*"))) for c in class_names], dtype=float)
    # pakai akar kuadrat supaya kelas kecil (mis. kemasan obat) tidak terlalu
    # sering ditebak untuk benda lain
    weights = np.sqrt(counts.sum() / (len(counts) * counts))
    return {i: float(w) for i, w in enumerate(weights)}


def build_model(num_classes):
    """MobileNetV2 yang sudah pintar + augmentasi + lapisan baru."""
    base = MobileNetV2(input_shape=IMG_SIZE + (3,), include_top=False, weights="imagenet")
    base.trainable = False

    augment = models.Sequential([
        layers.RandomFlip("horizontal"),
        layers.RandomRotation(0.1),
        layers.RandomZoom(0.15),
        layers.RandomBrightness(0.2),
        layers.RandomContrast(0.2),
    ], name="augmentasi")  # hanya aktif saat latihan

    model = models.Sequential([
        layers.Input(shape=IMG_SIZE + (3,)),
        augment,
        layers.Rescaling(1.0 / 127.5, offset=-1),   # warna 0..255 jadi -1..1
        base,
        layers.GlobalAveragePooling2D(),
        layers.Dropout(0.3),                        # cegah model menghafal
        layers.Dense(num_classes, activation="softmax"),
    ])
    return model, base


def evaluate(model, val_ds, class_names):
    """Hitung akurasi total, akurasi tiap kelas, dan kelas yang sering tertukar."""
    y_true, y_pred = [], []
    for x, y in val_ds:
        y_true += list(y.numpy())
        y_pred += list(model.predict(x, verbose=0).argmax(1))
    y_true, y_pred = np.array(y_true), np.array(y_pred)

    n = len(class_names)
    cm = np.zeros((n, n), dtype=int)
    for t, p in zip(y_true, y_pred):
        cm[t, p] += 1

    macro_f1 = f1_score(y_true, y_pred, average="macro")
    lines = [f"Akurasi total data uji: {np.mean(y_true == y_pred):.2%} ({len(y_true)} foto)",
             f"Macro F1 (rata-rata semua kelas, kelas kecil dihitung sama): {macro_f1:.3f}", "",
             "Akurasi tiap kelas:"]
    for i, c in enumerate(class_names):
        lines.append(f"  {c:12s} {cm[i, i] / cm[i].sum():.1%}  ({cm[i].sum()} foto)")

    lines += ["", "Paling sering tertukar (asli -> ditebak):"]
    off = [(cm[i, j], i, j) for i in range(n) for j in range(n) if i != j and cm[i, j] > 0]
    for count, i, j in sorted(off, reverse=True)[:8]:
        lines.append(f"  {class_names[i]} -> {class_names[j]}: {count} foto")

    lines += ["", "Precision, recall, dan F1 tiap kelas:",
              classification_report(y_true, y_pred, labels=list(range(n)),
                                    target_names=class_names, digits=3, zero_division=0)]
    return "\n".join(lines)


def main():
    if not DATA_DIR.exists() or not any(p.is_dir() for p in DATA_DIR.iterdir()):
        raise SystemExit(f"Folder data kosong: {DATA_DIR}")

    train_ds, val_ds, class_names = load_datasets()
    print("Kategori:", class_names)
    weights = class_weights(class_names)

    model, base = build_model(len(class_names))
    stop = tf.keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=2,
                                            restore_best_weights=True)

    # Tahap 1: hanya lapisan baru yang belajar
    print("\n=== Tahap 1: melatih lapisan baru ===")
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS_HEAD,
              class_weight=weights, callbacks=[stop])

    # Tahap 2: buka lapisan atas MobileNetV2, latih dengan langkah kecil
    print("\n=== Tahap 2: fine-tuning ===")
    base.trainable = True
    for layer in base.layers[:-FINE_TUNE_LAYERS]:
        layer.trainable = False
    for layer in base.layers:
        if isinstance(layer, layers.BatchNormalization):
            layer.trainable = False   # jaga statistik lama supaya stabil
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-5),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS_FINE,
              class_weight=weights, callbacks=[stop])

    report = evaluate(model, val_ds, class_names)
    print("\n" + report)
    (MODEL_DIR / "evaluasi.txt").write_text(report, encoding="utf-8")

    model_path = MODEL_DIR / "waste_model.keras"
    if model_path.exists():
        # simpan model lama sebagai versi berikutnya: v1, v2, v3, ...
        n = 1
        while (MODEL_DIR / f"waste_model_v{n}.keras").exists():
            n += 1
        backup = MODEL_DIR / f"waste_model_v{n}.keras"
        shutil.copy(model_path, backup)
        names_file = MODEL_DIR / "class_names.txt"
        if names_file.exists():
            shutil.copy(names_file, MODEL_DIR / f"class_names_v{n}.txt")
        print(f"Model lama disimpan di: {backup}")
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model.save(model_path)
    # nama kelas disimpan setelah model, supaya selalu cocok dengan model
    (MODEL_DIR / "class_names.txt").write_text("\n".join(class_names), encoding="utf-8")
    print(f"Model baru tersimpan di: {model_path}")


if __name__ == "__main__":
    main()
