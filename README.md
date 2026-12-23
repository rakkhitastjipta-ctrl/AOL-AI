# Waste Classification AI

Proyek AoL mata kuliah COMP6056001 Artificial Intelligence.

Aplikasi web yang memakai kamera untuk mengenali jenis sampah. Hasilnya
dikelompokkan ke 5 jenis sampah sesuai Pasal 15 Permen PU No. 03/PRT/M/2013
(B3, mudah terurai, guna ulang, daur ulang, dan residu), lengkap dengan warna
tempat sampahnya.

Versi online: https://aol-ai-web.vercel.app

Model yang dipakai adalah MobileNetV2 (transfer learning) dan dilatih untuk
11 kelas: battery, biological, clothes, glass (kaca semua warna), medicine
(kemasan obat), metal, multilayer (bungkus snack), paper (kertas dan kardus),
plastic, shoes, trash. Tiap kelas berisi 2.500 foto.

## Cara menjalankan

Butuh Python 3.10 ke atas.

1. Install library:

```
pip install -r requirements.txt
```

2. Jalankan aplikasi:

```
python src/app.py
```

3. Buka alamat yang muncul di terminal, klik "Mulai Kamera", lalu arahkan
   sampah ke kotak di tengah layar.

Model sudah ada di folder `models/`, jadi aplikasi bisa langsung dipakai tanpa
melatih ulang.

## Melatih ulang model

1. Buat token API di kaggle.com (Settings, lalu Create New Token), lalu simpan
   `kaggle.json` di `C:\Users\<nama>\.kaggle\`.
2. Unduh dataset utama:

```
python src/download_data.py
```

3. Taruh foto tambahan di `data/<nama kelas>/` kalau ada. Kalau jumlah foto
   tiap kelas tidak seimbang, jalankan dulu:

```
python src/balance_data.py
```

   Skrip ini menggabung 3 kelas kaca dan membatasi tiap kelas maksimal 2.500
   foto. Foto sisanya dipindah ke `data_cadangan/`, tidak dihapus. Lalu latih:

```
python src/train.py
```

4. Kalau mau update versi Vercel juga:

```
python src/export_web.py
```

Model lama otomatis disimpan sebagai `models/waste_model_v<nomor>.keras`.

## Dataset

- Garbage Classification (12 classes), Kaggle (mostafaabla)
- Meds v2 / Blister Packaging, Roboflow Universe, lisensi CC BY 4.0
- TACO: Trash Annotations in Context
- Recyclable and Household Waste Classification, Kaggle (alistairking)
- RealWaste, Kaggle (joebeachcapital)
- Biscuit Wrappers Dataset, Kaggle (iamsouravbanerjee), lisensi CC BY-NC 4.0
- Arduino Nicla Lays Maza Classification, Kaggle (anasaldadi)
- Medicine Tablet Pack Image Dataset, Kaggle (nitesh31mishra)
- The Drug Name Detection Dataset, Kaggle (pkdarabi), lisensi CC BY 4.0
- Yolocilin Medicine Box Detection, Kaggle (melikeklahc), lisensi CC BY 4.0
- Fake vs Real Medicine Dataset, Kaggle (surajkumarjha1)
- Recycle Waste, Kaggle (apadoss), lisensi Apache 2.0
- E-Waste Image Dataset, Kaggle (akshat103), lisensi Apache 2.0
- Waste Classification Dataset, Kaggle (kaanerkez), lisensi CDLA-Permissive 1.0
- Object Detection: Batteries, Dice, and Toy Cars, Kaggle (markcsizmadia), lisensi CC0
- Unified Waste Classification Dataset, Kaggle (siddhantmaji), lisensi MIT,
  hanya foto asli (foto hasil augmentasi tidak dipakai)
- Cigarette Butt, Kaggle (estebanpacanchique)
