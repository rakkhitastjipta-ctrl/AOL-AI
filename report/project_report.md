# Waste Classification AI — Laporan Proyek

**Mata kuliah:** COMP6056001 Artificial Intelligence
**Format:** PKM-KC (Karsa Cipta) — [KONFIRMASI format dengan dosen]
**Universitas:** [NAMA UNIVERSITAS]
**Dosen:** [NAMA DOSEN]
**Kelompok:**
1. [NAMA] — [NIM]
2. [NAMA] — [NIM]
3. [NAMA] — [NIM]
4. [NAMA] — [NIM] (hapus jika tidak ada)
5. [NAMA] — [NIM] (hapus jika tidak ada)

**Tema SDG:** #11 Sustainable Cities and Communities & #13 Climate Action

---

## 1. Latar Belakang Masalah

Sampah kota di Indonesia terus bertambah. Pada 2023 Indonesia menghasilkan
sekitar 43 juta ton sampah kota, naik 56% dibanding 2019 [2]. Sekitar 54%
sampah harian berasal dari wilayah perkotaan karena penduduk padat dan
kegiatan ekonomi tinggi [5]. Kota-kota besar diperkirakan mencapai 2–5 juta
penduduk pada 2030, sehingga volume sampah ikut naik [3].

Masalah besarnya bukan hanya jumlah, tetapi pemilahan. Banyak sampah bercampur
sehingga sulit didaur ulang. Pemilahan manual lambat, butuh banyak tenaga, dan
sering salah. Sampah yang salah pilah akhirnya dibakar terbuka atau dibuang ke
sungai, melepas gas rumah kaca dan mencemari lingkungan [4]. Karena itu
pemilahan yang cepat dan tepat menyentuh dua tujuan SDG sekaligus: kota yang
berkelanjutan (#11) dan aksi iklim (#13).

## 2. Definisi Masalah Spesifik

Bagaimana membantu orang memilah sampah dengan cepat dan tepat, tanpa perlu ahli?

Masalah dipersempit jadi: membuat aplikasi yang membaca satu foto sampah lalu
menebak kategorinya (misalnya organik, anorganik, residu) beserta tingkat
keyakinannya, agar pemilahan di sumber lebih mudah dan konsisten.

## 3. Solusi yang Diusulkan (Pendekatan Komputasi)

Pendekatannya adalah klasifikasi gambar dengan AI (deep learning). Alurnya:

1. Kumpulkan foto sampah, dikelompokkan per kategori.
2. Latih model jaringan saraf tiruan untuk mengenali pola tiap kategori.
3. Pakai *transfer learning*: memakai model MobileNetV2 yang sudah pandai
   mengenali gambar umum, lalu dilatih ulang pada foto sampah. Cara ini hemat
   data dan waktu dibanding melatih dari nol.
4. Bungkus model dalam aplikasi web sederhana (Streamlit): user unggah foto,
   aplikasi menampilkan tebakan + tingkat yakin.

Pendekatan serupa sudah terbukti di penelitian: model CNN pada dataset TrashNet
mencapai akurasi tinggi, misalnya sekitar 97,86% dengan GoogLeNet+SVM [1], dan
model ringan dapat berjalan langsung di perangkat kecil seperti Raspberry Pi [6].
Ini menunjukkan ide kami masuk akal dan bisa dijalankan.

## 4. Hasil Solusi

Dataset:
- Garbage Classification (12 kelas) dari Kaggle [7], ~15.500 foto.
- Blister Packaging / Meds v2 dari Roboflow Universe [8], 516 foto bungkus
  obat. Dipakai sebagai kelas ke-13, "multilayer" (kemasan berlapis foil dan plastik).
- TACO (Trash Annotations in Context) [9], 1.500 foto sampah di tempat aslinya
  (jalan, rumput, tanah). Benda dipotong dari foto memakai kotak label TACO:
  bungkus snack dan bungkus plastik lain ke "multilayer" (277), foil dan
  kaleng ke "metal" (303), kertas ke "paper" (112), plastik film ke
  "plastic" (432).
- Recyclable and Household Waste Classification dari Kaggle [10]. Dipakai
  600 foto dunia nyata (majalah, koran, kertas HVS, masing-masing 200) untuk
  kelas "paper" di versi 5. Di versi 5, potongan kertas TACO juga dibuat ulang
  dengan tambahan kantong kertas dan kertas bungkus (130 potongan, mengganti
  112 potongan lama).

- Jumlah kategori versi 3 sampai 5: 13 (battery, biological, brown-glass,
  cardboard, clothes, green-glass, metal, multilayer, paper, plastic, shoes,
  trash, white-glass)
- Total foto versi 5: 17.776 (80% latih, 20% uji)
- Model: transfer learning MobileNetV2, dilatih lima kali:

| | Versi 1 | Versi 2 | Versi 3 | Versi 4 | Versi 5 |
|---|---|---|---|---|---|
| Jumlah kelas | 12 | 12 | 13 | 13 | 13 |
| Cara latih | 5 epoch, lapisan dasar dibekukan | + fine-tuning, augmentasi, bobot kelas | + kelas multilayer | + foto TACO | + 730 foto kertas dunia nyata |
| Foto uji | 3.103 | 3.103 | 3.206 | 3.431 | 3.555 |
| **Akurasi data uji** | **92,68%** | **94,68%** | **94,45%** | **93,35%** | **93,31%** |
| Kaca bening | 59,4% | 73,4% | 73,9% | 85,9% | 86,4% |
| Kaca cokelat | 81,2% | 87,2% | 88,7% | 90,0% | 94,1% |
| Kaca hijau | 85,2% | 90,4% | 93,0% | 91,1% | 92,1% |
| Logam | 87,5% | 91,1% | 96,4% | 87,3% | 84,0% |
| Kertas | 88,4% | 91,4% | 88,3% | 83,4% | 87,0% |
| Plastik | 90,8% | 90,2% | 90,4% | 80,0% | 87,1% |
| Sampah campur | 93,4% | 99,3% | 90,9% | 98,6% | 97,0% |
| Kemasan multilayer | - | - | 99,0% | 90,8% | 85,6% |

- Alasan versi 5: saat dicoba di web, bungkus lada KFC yang terbuat dari
  kertas ditebak kemasan multilayer. Foto kertas di dataset awal kebanyakan
  lembaran polos, jadi bungkus kecil bergambar lebih mirip multilayer.
- Uji tambahan versi 5 dengan 150 foto kertas dunia nyata dari [10] yang
  tidak dipakai saat latihan: versi 4 benar 66,7%, versi 5 benar 96,0%.
  Tidak ada foto yang ditebak multilayer oleh versi 5 (versi 4: 1 foto).
- Kekurangan versi 5: akurasi multilayer turun dari 90,8% ke 85,6%, dan
  logam dari 87,3% ke 84,0%. Dataset umum juga tidak punya foto bungkus
  kertas kecil seperti bungkus lada atau gula, jadi kasus itu belum tentu
  sudah benar.

- Akurasi versi 4 terlihat turun, tapi data ujinya juga berbeda. Versi 4
  diuji dengan foto TACO yang lebih sulit: bendanya kusut, kotor, dan
  latarnya ramai. Angka versi 4 lebih dekat dengan kondisi nyata.
- Uji dengan foto kamera asli (bungkus paracetamol bekas yang kusut,
  di dalam kamar):
  versi 3 menebak plastik (91%), kemasan multilayer tidak masuk 3 besar;
  versi 4 menebak kemasan multilayer (57%). Ini hanya satu foto, jadi belum
  bisa dijadikan kesimpulan umum.

- Alasan versi 3: saat dicoba dengan kamera langsung, bungkus obat
  paracetamol ditebak kertas. Bungkus obat tidak ada di dataset awal, dan
  bahannya bukan aluminium murni, tapi gabungan foil dan plastik.
- Kesalahan terbanyak versi 4: plastik ditebak kaca bening (14 foto),
  logam ditebak multilayer (14 foto), plastik ditebak multilayer (13 foto),
  kertas ditebak multilayer (13 foto). Benda kusut yang mengkilap memang
  mirip satu sama lain. Rincian lengkap ada di `models/evaluasi.txt`.
- Kelas multilayer belum berisi sachet khas Indonesia (kopi, sampo).
  Foto TACO kebanyakan diambil di Eropa.
- Screenshot aplikasi: [LAMPIRKAN — jalankan app lalu unggah foto, screenshot hasilnya]

Pengelompokan ke 5 jenis sampah:

Hasil di aplikasi mengikuti Pasal 15 Permen PU No. 03/PRT/M/2013 [11], yang
membagi sampah menjadi paling sedikit 5 jenis. Model tetap mengenali 13 benda,
lalu aplikasi menjumlahkan peluang benda-benda dalam satu jenis.

| Jenis (Pasal 15) | Warna wadah | Kelas model | Akurasi uji |
|---|---|---|---|
| Sampah B3 | merah | baterai, kemasan obat/multilayer | 91,3% (333 foto) |
| Sampah mudah terurai | hijau | organik | 98,1% (206 foto) |
| Sampah guna ulang | kuning | kardus, logam/kaleng, sepatu | 91,3% (794 foto) |
| Sampah daur ulang | biru | kertas, plastik, kaca (3 warna), pakaian | 97,3% (2.090 foto) |
| Sampah lainnya (residu) | abu-abu | sampah campur | 95,5% (132 foto) |
| **Total** | | | **95,39% (3.555 foto)** |

- Dasar pembagian: ayat (2) menyebut kemasan obat-obatan sebagai B3, ayat (4)
  menyebut kardus, botol minuman, dan kaleng sebagai guna ulang, dan ayat (5)
  menyebut sisa kain, plastik, kertas, dan kaca sebagai daur ulang. Sepatu
  tidak disebut, jadi kami masukkan ke guna ulang karena bisa dipakai lagi
  tanpa diolah.
- Kelas multilayer juga berisi bungkus snack dari TACO, yang seharusnya masuk
  residu. Karena satu kelas hanya bisa masuk satu jenis, kelas ini dimasukkan
  ke B3 karena sebagian besar fotonya bungkus obat (516 dari 796 foto).
- Kesalahan terbanyak: guna ulang ditebak daur ulang (56 foto), B3 ditebak
  daur ulang (25 foto), dan daur ulang ditebak guna ulang (24 foto).
- Warna wadah: [CEK — PDF Permen PU yang kami pakai tidak memuat lampiran
  warna wadah. Pastikan warna di tabel sesuai lampiran peraturan.]

Angka di atas adalah hasil latihan nyata pada [TANGGAL LATIHAN]. Silakan latih
ulang jika dataset diubah.

## 5. Pembahasan

[ISI setelah ada hasil. Bahas: apakah akurasi cukup baik? Kategori mana yang
sering tertukar dan kenapa? Keterbatasan: jumlah foto, variasi cahaya/latar,
jenis sampah yang belum terwakili. Bandingkan dengan akurasi penelitian di
bagian 3.]

## 6. Kesimpulan

[ISI setelah ada hasil. Ringkas: masalah apa yang dijawab, solusi apa yang
dibuat, seberapa berhasil, dan rencana pengembangan berikutnya.]

---

## Daftar Pustaka

[1] U. Özkaya and L. Seyfi, "Fine-Tuning Models Comparisons on Garbage
Classification for Recyclability," arXiv:1908.04393, 2019.
https://arxiv.org/abs/1908.04393

[2] Center for Disaster and Governance Innovation, "Municipal Solid Waste in
Indonesia," University of Maryland, 2025. (data SIPSN 2023)
https://dgi.umd.edu/sites/default/files/2025-09/Report_Municipal%20Solid%20Waste%20in%20Indonesia%20(3).pdf

[3] World Bank, "The World Bank Approves a New Project to Support Indonesia
Achieve Solid Waste Management Targets," 2025.
https://www.worldbank.org/en/news/press-release/2025/12/18/the-world-bank-approves-a-new-project-to-support-indonesia-achieve-solid-waste-management-targets

[4] SYSTEMIQ, "Building Robust Governance and Securing Sufficient Funding to
Achieve Indonesia's Waste Management Targets," 2021.
https://www.systemiq.earth/wp-content/uploads/2021/11/Building-Robust-Waste-System-Governance-and-Securing-Sufficient-Funding_Final-Report_26Nov2021.pdf

[5] LPEM FEB UI, "Study on Waste Management in Indonesia." (144.800 ton/hari,
54% dari perkotaan) https://lpem.org

[6] W. Lin et al., "Compact waste image classification with multi-student CNNs
and edge-oriented model selection," Frontiers in Artificial Intelligence, 2026.
https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1804734/full

[7] M. Abla, "Garbage Classification (12 classes)," Kaggle, 2021.
https://www.kaggle.com/datasets/mostafaabla/garbage-classification

[8] Anshu's Vision Space, "Meds Dataset v2," Roboflow Universe, 2025.
Lisensi CC BY 4.0. https://universe.roboflow.com/anshus-vision-space/meds-hvlge-hwrbw/dataset/2
(dibagikan ulang di Kaggle: https://www.kaggle.com/datasets/anshu0saini/blister-packaging)

[9] P. F. Proença and P. Simões, "TACO: Trash Annotations in Context for
Litter Detection," arXiv:2003.06975, 2020. https://arxiv.org/abs/2003.06975
(dataset: https://www.kaggle.com/datasets/kneroma/tacotrashdataset)

[10] A. King, "Recyclable and Household Waste Classification," Kaggle, 2024.
https://www.kaggle.com/datasets/alistairking/recyclable-and-household-waste-classification

[11] Kementerian Pekerjaan Umum, "Peraturan Menteri Pekerjaan Umum Republik
Indonesia Nomor 03/PRT/M/2013 tentang Penyelenggaraan Prasarana dan Sarana
Persampahan dalam Penanganan Sampah Rumah Tangga dan Sampah Sejenis Sampah
Rumah Tangga," Berita Negara RI Tahun 2013 Nomor 470, 2013.

> Semua sitasi di atas adalah sumber nyata. Periksa ulang tiap tautan dan
> sesuaikan gaya penulisan (APA/IEEE) dengan ketentuan dosen.
