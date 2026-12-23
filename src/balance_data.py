"""
Menyeimbangkan jumlah foto tiap kelas di folder data/.

Cara pakai:
    python src/balance_data.py

1. Semua foto di data_cadangan/ dikembalikan dulu ke data/.
2. Tiga kelas kaca (brown-glass, green-glass, white-glass) digabung jadi satu
   kelas "glass". Ketiganya masuk tempat sampah yang sama (daur ulang).
3. Kelas yang fotonya lebih dari MAX_PER_CLASS dikurangi sampai MAX_PER_CLASS,
   dipilih acak. Jadi perbandingan foto studio (latar polos) dan foto dunia
   nyata di tiap kelas tetap sama seperti sebelumnya.
   Foto yang tidak dipakai dipindah ke data_cadangan/, tidak dihapus.
"""

import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SPARE_DIR = ROOT / "data_cadangan"
MAX_PER_CLASS = 2500
GLASS_CLASSES = ["brown-glass", "green-glass", "white-glass"]


def move_all(source, target):
    target.mkdir(parents=True, exist_ok=True)
    for photo in source.iterdir():
        shutil.move(str(photo), str(target / photo.name))
    source.rmdir()


def restore_spare():
    if not SPARE_DIR.exists():
        return
    for folder in SPARE_DIR.iterdir():
        move_all(folder, DATA_DIR / folder.name)
    SPARE_DIR.rmdir()


def merge_glass():
    for name in GLASS_CLASSES:
        folder = DATA_DIR / name
        if folder.exists():
            move_all(folder, DATA_DIR / "glass")


def limit_class(folder):
    photos = sorted(p for p in folder.iterdir() if p.is_file())
    if len(photos) <= MAX_PER_CLASS:
        return len(photos), 0
    random.shuffle(photos)
    keep = set(photos[:MAX_PER_CLASS])
    spare = SPARE_DIR / folder.name
    spare.mkdir(parents=True, exist_ok=True)
    for photo in photos:
        if photo not in keep:
            shutil.move(str(photo), str(spare / photo.name))
    return MAX_PER_CLASS, len(photos) - MAX_PER_CLASS


def main():
    random.seed(2026)
    restore_spare()
    merge_glass()
    print(f"{'kelas':12s} {'dipakai':>8s} {'cadangan':>9s}")
    for folder in sorted(p for p in DATA_DIR.iterdir() if p.is_dir()):
        kept, moved = limit_class(folder)
        print(f"{folder.name:12s} {kept:8d} {moved:9d}")


if __name__ == "__main__":
    main()
