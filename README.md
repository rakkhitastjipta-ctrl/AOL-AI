# Waste Classification AI

Aplikasi AI yang membaca foto sampah lalu menebak jenisnya. Dibuat untuk tugas
AoL COMP6056001 Artificial Intelligence.

Tema SDG: #11 Sustainable Cities and Communities & #13 Climate Action.
Masalah: pemilahan sampah masih manual, lambat, dan sering salah.
Solusi: aplikasi yang melihat foto sampah dan menebak kategorinya.

---

## Isi folder

| Folder / file | Isinya |
|---|---|
| `data/` | Tempat foto sampah. Satu sub-folder per kategori. |
| `src/train.py` | Program untuk melatih model dari foto. |
| `src/app.py` | Server web (Flask). Menerima gambar dari kamera, mengirim hasil tebakan. |
| `templates/index.html` | Halaman web. |
| `static/` | Tampilan (`style.css`) dan kamera (`script.js`). |
| `models/` | Tempat model hasil latihan disimpan. |
| `requirements.txt` | Daftar program bantu yang perlu dipasang. |
| `report/` | Laporan proyek + daftar kontribusi + slide. |

---

## Cara pakai (langkah demi langkah)

Semua perintah dijalankan di Terminal, di dalam folder proyek ini.

### 1. Pasang Python
Pasang Python 3.10 atau 3.11 dari [python.org](https://www.python.org/downloads/).
Saat memasang, centang "Add Python to PATH".

### 2. Pasang program bantu
```
pip install -r requirements.txt
```

### 3. Siapkan foto sampah (dataset Kaggle, 12 jenis)

Dataset: [Garbage Classification di Kaggle](https://www.kaggle.com/datasets/mostafaabla/garbage-classification).

Satu kali setup Kaggle:
1. Buat akun gratis di [kaggle.com](https://www.kaggle.com).
2. Buka Settings -> Account -> "Create New Token". File `kaggle.json` terunduh.
3. Pindahkan `kaggle.json` ke `C:\Users\<nama-kamu>\.kaggle\kaggle.json`.

Lalu unduh otomatis:
```
python src/download_data.py
```
Foto akan tersusun di `data/`, satu folder per jenis sampah.

### 4. Latih model
```
python src/train.py
```
Selesai, model tersimpan di `models/waste_model.keras` dan muncul angka akurasi.

### 5. Jalankan aplikasi
```
python src/app.py
```
Buka [http://127.0.0.1:5000](http://127.0.0.1:5000) di browser. Klik **Mulai Kamera**,
izinkan kamera, lalu arahkan sampah ke kotak di tengah.
Aplikasi menampilkan jenis sampah menurut Pasal 15 Permen PU No. 03/PRT/M/2013
(B3, mudah terurai, guna ulang, daur ulang, residu), warna tempat sampahnya,
dan benda yang terdeteksi.

### 6. (Opsional) Tambah foto latih sendiri
Buka [http://127.0.0.1:5000/kumpul](http://127.0.0.1:5000/kumpul), pilih folder kelas,
lalu klik **Ambil Foto**. Foto tersimpan ke `data/<kelas>/`.
Setelah itu latih ulang dengan `python src/train.py`. Model lama otomatis
disimpan sebagai `models/waste_model_v<nomor>.keras`.

### 7. (Opsional) Versi online di Vercel
Vercel tidak bisa menjalankan TensorFlow, jadi versi online menjalankan model
langsung di browser (format TFLite). Folder `web/` berisi versi ini.
Setiap kali model dilatih ulang, perbarui dulu:
```
python src/export_web.py
```
Lalu deploy dari folder `web/`:
```
cd web
vercel --prod
```
Halaman `/kumpul` hanya ada di versi lokal.

Dataset kelas `multilayer` (bungkus obat): [Meds v2, Roboflow Universe](https://universe.roboflow.com/anshus-vision-space/meds-hvlge-hwrbw/dataset/2), lisensi CC BY 4.0.

---

## Catatan penting
Model dan angka akurasi hanya nyata setelah kamu melatih dengan foto asli.
Sebelum itu, aplikasi memakai model contoh dan hasilnya belum bisa dipakai di laporan.
