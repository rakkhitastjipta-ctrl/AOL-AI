"""
Mengunduh dataset Garbage Classification (12 jenis) dari Kaggle ke folder data/.

Syarat sebelum jalan:
  1. Punya akun Kaggle (gratis): https://www.kaggle.com
  2. Buat API token: Kaggle -> Settings -> Account -> "Create New Token".
     File kaggle.json otomatis terunduh.
  3. Pindahkan kaggle.json ke:  C:\\Users\\<nama-kamu>\\.kaggle\\kaggle.json

Cara pakai:
    python src/download_data.py

Hasil: foto tersusun di data/, satu sub-folder per jenis sampah.
"""

import shutil
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT / "data"
DATASET = "mostafaabla/garbage-classification"


def main():
    import kaggle  # diimpor di dalam agar pesan error lebih jelas bila belum terpasang

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Mengunduh {DATASET} ...")
    kaggle.api.dataset_download_files(DATASET, path=str(DATA_DIR), quiet=False)

    # Ekstrak file zip yang baru diunduh
    for zpath in DATA_DIR.glob("*.zip"):
        print(f"Membuka {zpath.name} ...")
        with zipfile.ZipFile(zpath) as z:
            z.extractall(DATA_DIR)
        zpath.unlink()

    # Dataset ini mengemas foto di dalam folder "garbage_classification".
    # Pindahkan isinya naik satu tingkat supaya train.py langsung menemukannya.
    nested = DATA_DIR / "garbage_classification"
    if nested.is_dir():
        for sub in nested.iterdir():
            target = DATA_DIR / sub.name
            if not target.exists():
                shutil.move(str(sub), str(target))
        nested.rmdir()

    folders = [p.name for p in DATA_DIR.iterdir() if p.is_dir()]
    print("\nSelesai. Kategori yang tersedia:")
    for f in sorted(folders):
        count = len(list((DATA_DIR / f).glob("*")))
        print(f"  - {f}: {count} foto")


if __name__ == "__main__":
    main()
