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
  112 potongan lama). Di versi 6 ditambah lagi 2.240 foto dunia nyata dari
  dataset ini: kaleng dan aerosol ke "metal", kardus ke "paper", sisa makanan,
  ampas kopi, kulit telur, dan kantong teh ke "biological", berbagai plastik ke
  "plastic", dan styrofoam ke "trash".
- RealWaste dari Kaggle [12], foto sampah asli dari tempat pembuangan. Dipakai
  di versi 6: kardus dan kertas ke "paper" (600), sisa makanan dan daun ke
  "biological" (500), logam (400), plastik (400), dan sampah campur ke
  "trash" (400).

- Jumlah kategori versi 3 sampai 5: 13 (battery, biological, brown-glass,
  cardboard, clothes, green-glass, metal, multilayer, paper, plastic, shoes,
  trash, white-glass)
- Versi 6: 12 kategori, karena cardboard dan paper digabung menjadi satu kelas
  "paper" (kertas dan kardus). Keduanya bahan yang sama dan sering tertukar.
- Total foto versi 5: 17.776, versi 6: 21.856 (80% latih, 20% uji)
- Model: transfer learning MobileNetV2, dilatih enam kali:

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

Versi 6 (12 kelas, + 4.080 foto dunia nyata dari [10] dan [12]):

| Kelas | Akurasi uji versi 6 |
|---|---|
| Baterai | 95,2% |
| Organik | 91,7% |
| Kaca cokelat | 88,5% |
| Pakaian | 98,9% |
| Kaca hijau | 95,3% |
| Logam | 81,2% |
| Kemasan multilayer | 89,2% |
| Kertas / kardus | 90,4% |
| Plastik | 72,9% |
| Sepatu | 99,0% |
| Sampah campur | 83,6% |
| Kaca bening | 91,5% |
| **Total (4.371 foto)** | **90,57%** |

- Akurasi total versi 6 lebih rendah dari versi 5, tapi data ujinya juga
  berbeda. Sekitar 800 foto uji versi 6 berasal dari tempat sampah asli,
  dengan latar ramai dan benda kotor.
- Untuk perbandingan yang adil, kami menyisihkan 1.080 foto dari [10] dan
  [12] yang tidak dipakai latihan oleh kedua model. Tebakan "cardboard" dari
  versi 5 dihitung sebagai "paper".

| Kelas (foto dunia nyata) | Versi 5 | Versi 6 |
|---|---|---|
| Organik | 37,1% | 83,3% |
| Logam | 67,5% | 81,0% |
| Kertas / kardus | 71,9% | 93,1% |
| Plastik | 40,8% | 66,9% |
| Sampah campur | 5,8% | 68,3% |
| **Total (1.080 foto)** | **45,6%** | **77,2%** |

- Versi 5 sangat lemah pada foto dunia nyata, terutama sampah campur.
  Versi 6 jauh lebih baik, tapi plastik masih paling lemah. Plastik paling
  sering ditebak kertas (32 foto) dan logam (29 foto).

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
membagi sampah menjadi paling sedikit 5 jenis. Model versi 14 mengenali 11 benda,
lalu aplikasi menjumlahkan peluang benda-benda dalam satu jenis.

| Jenis (Pasal 15) | Warna wadah | Kelas model | Akurasi uji versi 14 |
|---|---|---|---|
| Sampah B3 | merah | baterai, kemasan obat | 94,2% (944 foto) |
| Sampah mudah terurai | hijau | organik | 90,5% (516 foto) |
| Sampah guna ulang | kuning | logam/kaleng, sepatu | 90,8% (1.011 foto) |
| Sampah daur ulang | biru | kertas/kardus, plastik, kaca, pakaian | 92,5% (2.022 foto) |
| Sampah lainnya (residu) | abu-abu | sampah campur, kemasan multilayer | 88,0% (1.007 foto) |
| **Total** | | | **91,47% (5.500 foto)** |

Versi 11 sampai 14 dibuat karena dosen menilai jumlah foto tiap kelas terlalu
tidak seimbang. Di versi 10, kelas pakaian punya 5.325 foto, sedangkan kaca
cokelat hanya 607 foto (8,8 kali lipat). Model jadi lebih condong ke kelas yang
fotonya banyak.

Langkah yang kami lakukan:

- Tiga kelas kaca (bening, hijau, cokelat) digabung menjadi satu kelas "kaca",
  karena ketiganya masuk tempat sampah yang sama. Jumlah kelas menjadi 11.
- Kelas yang fotonya terlalu banyak dibatasi. Foto sisanya disimpan di
  `data_cadangan/`, tidak dihapus.
- Kelas yang fotonya kurang ditambah dari dataset baru, sampai tiap kelas
  berisi 2.500 foto. Foto yang sama dengan foto lama dilewati (dicek dengan
  sidik jari gambar 8x8).
- Foto dari internet yang tidak layak (poster, infografis, gambar kosong)
  dibuang. Sebagian dibuang manual (semua foto dari satu dataset yang isinya
  banyak poster), sisanya dicek dengan model versi 13: kalau kelas aslinya
  tidak masuk 3 tebakan teratas, fotonya dibuang.
- Hasil uji sekarang juga menampilkan macro F1, yaitu rata-rata nilai F1 semua
  kelas. Nilai ini adil untuk kelas kecil, karena tiap kelas dihitung sama.

| | Versi 10 | Versi 11 | Versi 12 | Versi 13 | Versi 14 |
|---|---|---|---|---|---|
| Jumlah kelas | 13 | 11 | 11 | 11 | 11 |
| Batas foto per kelas | - | 1.500 | 2.000 | 2.000 | 2.500 |
| Cara memilih foto | - | acak | foto dunia nyata didahulukan | acak | acak + foto baru |
| Total foto | 23.359 | 15.041 | 18.275 | 18.275 | 27.500 |
| Selisih kelas terbesar | 8,8x | 1,7x | 2,2x | 2,2x | 1,0x |
| Akurasi data uji | 91,24% | 88,90% | 88,89% | 89,33% | 89,80% |
| Macro F1 | - | 0,893 | 0,894 | 0,898 | 0,899 |

Foto tambahan versi 14:

| Kelas | Foto lama | Foto baru | Sumber foto baru |
|---|---|---|---|
| Baterai | 945 | 1.555 | Batteries/Dice/Toy Cars [21] (potongan), Recycle Waste [18], Waste Classification [20], Unified Waste [22], E-Waste [19] |
| Kemasan obat | 896 | 1.604 | Drug Name Detection [16], Medicine Box Detection [17], Fake vs Real Medicine [23] |
| Multilayer | 1.403 | 1.097 | Biscuit Wrappers [13] (foto lain dari merek yang sama) |
| Sampah campur | 1.297 | 1.203 | Cigarette Butt [24] (potongan), Household Waste [10], Unified Waste [22], RealWaste [12], Waste Classification [20] |
| Logam | 1.872 | 628 | Household Waste [10], Unified Waste [22], Recycle Waste [18], RealWaste [12] |
| Organik | 1.885 | 615 | RealWaste [12], Waste Classification [20], Unified Waste [22], Household Waste [10], Recycle Waste [18] |
| Kaca | 2.011 | 489 | Unified Waste [22], Household Waste [10], Recycle Waste [18], RealWaste [12], Waste Classification [20] |
| Plastik | 2.177 | 323 | Household Waste [10], RealWaste [12], Recycle Waste [18], Unified Waste [22] |
| Sepatu | 1.977 | 523 | Household Waste [10] |
| Pakaian, kertas | lebih dari 2.500 | - | dibatasi 2.500 |

Untuk membandingkan secara adil, kami memakai dua set foto yang tidak dipakai
latihan oleh semua versi:

- Set A: 1.000 foto baru (100 per kelas, kecuali sepatu), diambil dari dataset
  baru di atas lalu disisihkan sebelum latihan.
- Set B: 4.555 foto, yaitu 4.167 foto dari Garbage Dataset V2 dan Garbage
  Images Dataset (organik, logam, kertas, plastik), ditambah 328 foto bungkus
  snack dan 60 foto strip tablet. Folder "trash" dari dataset itu tidak
  dipakai, karena isinya campur (baju, sepatu, buah).

| Uji | Versi 10 | Versi 13 | Versi 14 |
|---|---|---|---|
| Set A: benda | 69,1% | 68,1% | 82,4% |
| Set A: 5 jenis | 75,4% | 76,6% | 87,1% |
| Set B: benda | 75,9% | 75,0% | 72,2% |
| Set B: rata-rata per kelas | 81,6% | 82,8% | 81,0% |
| Set B: 5 jenis | 86,1% | 83,2% | 81,8% |
| Set B: benda lain ditebak kemasan obat | 19 | 176 | 121 |

- Versi 14 jauh lebih baik di Set A, terutama baterai (65% ke 84%), kaca
  (66% ke 80%), dan kemasan obat (11% ke 95%).
- Di Set B, versi 14 sedikit lebih rendah, terutama kertas (67% ke 58%).
  Sebagian kertas ditebak kemasan obat, karena foto kemasan obat baru banyak
  berupa kotak obat dari karton, yang mirip kertas.
- Versi 11 sampai 13 hanya membatasi kelas besar tanpa menambah foto. Hasilnya
  di foto baru tidak lebih baik dari versi 10. Jadi menyeimbangkan dengan
  membuang foto saja tidak cukup; kelas kecil juga perlu ditambah fotonya.
- Kami memakai versi 14, karena datanya seimbang dan hasilnya paling baik di
  foto yang paling beragam (Set A).

Versi 10 dibuat karena saat dicoba, banyak benda lain ditebak kemasan obat.
Ada dua penyebab. Pertama, semua foto kemasan obat berasal dari satu sumber
[8], jadi latar dan cahayanya mirip. Kedua, bobot kelas membuat kelas kecil
seperti kemasan obat diberi bobot sekitar 3 kali lipat. Perbaikannya:

- Menambah 377 foto strip tablet dari Medicine Tablet Pack Image Dataset [15].
  60 foto lain disisihkan untuk uji.
- Bobot kelas diubah memakai akar kuadrat, jadi kelas kecil tetap dibantu
  tetapi tidak berlebihan.

Uji dengan 5.616 foto bukan obat yang tidak dipakai latihan, ditambah 60 foto
strip tablet:

| Uji | Versi 9 | Versi 10 |
|---|---|---|
| Benda lain ditebak kemasan obat | 93 foto (1,7%) | 27 foto (0,5%) |
| Kertas ditebak kemasan obat | 62 dari 2.020 | 17 dari 2.020 |
| Strip tablet dikenali sebagai kemasan obat | 7 dari 60 | 49 dari 60 |
| Akurasi 13 kelas di data uji | 90,45% | 91,24% |

- Kemasan obat di data uji turun dari 100,0% ke 91,5%, karena data ujinya
  sekarang juga berisi foto strip tablet yang lebih beragam.
- Plastik masih kelas paling lemah (76,5%).

Versi 9 menambah 1.126 foto bungkus snack ke kelas multilayer: 1.010 foto
bungkus biskuit dari Biscuit Wrappers Dataset [13] (10 foto dari tiap 101
merek) dan 116 foto bungkus keripik Lays [14]. Hasilnya dibandingkan dengan
versi 8:

| Uji | Versi 8 | Versi 9 |
|---|---|---|
| 328 foto bungkus yang tidak dipakai latihan | 4,6% | 97,3% |
| Kemasan multilayer di data uji | 20,6% | 86,1% |
| Akurasi 13 kelas di data uji | 88,29% | 90,45% |

- Versi 8 hampir selalu menebak bungkus biskuit sebagai kertas (179 dari 328
  foto), karena foto bungkus snack di data latihnya hanya 277.
- Angka 97,3% kemungkinan terlalu tinggi. Foto uji bungkus biskuit berasal
  dari merek yang sama dengan foto latih, hanya fotonya berbeda.
- Kekurangan versi 9: kaca bening turun ke 79,9% dan logam ke 82,7%. Kaca
  bening paling sering ditebak plastik (20 foto).

Versi 8 memakai data yang sama dengan versi 6. Bedanya hanya kelas multilayer
yang dipecah menjadi "medicine" (kemasan obat) dan "multilayer". Akurasi 13
kelas versi 8 adalah 90,67% (versi 6: 90,57%). Kemasan obat benar 100,0%
(113 foto), kemasan multilayer benar 66,0% (53 foto). Kemasan multilayer masih
lemah karena fotonya hanya 277. Versi 7 (dengan tambahan foto dari dua dataset
Kaggle lain) tidak dipakai karena hasilnya lebih rendah dari versi 6.

- Dasar pembagian: ayat (2) menyebut kemasan obat-obatan sebagai B3, ayat (4)
  menyebut kardus, botol minuman, dan kaleng sebagai guna ulang, dan ayat (5)
  menyebut sisa kain, plastik, kertas, dan kaca sebagai daur ulang. Sepatu
  tidak disebut, jadi kami masukkan ke guna ulang karena bisa dipakai lagi
  tanpa diolah.
- Kertas dan kardus dijadikan satu kelas dan dimasukkan ke sampah daur ulang.
  Ayat (4) menyebut "kertas kardus" sebagai contoh guna ulang, tapi kami
  memilih daur ulang karena tiga alasan. Pertama, kardus juga terbuat dari
  kertas, dan ayat (5) menyebut kertas sebagai sampah daur ulang. Kedua, di
  versi 5 model sering tertukar antara kardus dan kertas. Ketiga, kardus bekas
  di Indonesia umumnya dijual ke pengepul untuk didaur ulang, bukan dipakai
  lagi apa adanya.
- Mulai versi 8, kemasan obat dan kemasan multilayer dipisah menjadi dua
  kelas. Kemasan obat (519 foto) tetap masuk B3 sesuai ayat (2). Kemasan
  multilayer (277 foto bungkus snack dan bungkus plastik dari TACO) masuk
  residu, karena lapisan plastik dan foil yang menempel membuatnya susah
  didaur ulang.
- Warna wadah tidak diatur di Pasal 15. Warna di aplikasi mengikuti praktik
  umum di Indonesia.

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

[12] S. Single, S. Iranmanesh, and R. Raad, "RealWaste: A Novel Real-Life Data
Set for Landfill Waste Classification Using Deep Learning," Information,
vol. 14, no. 12, p. 633, 2023. https://doi.org/10.3390/info14120633
(dataset: https://www.kaggle.com/datasets/joebeachcapital/realwaste)

[13] S. Banerjee, "Biscuit Wrappers Dataset," Kaggle, 2023. Lisensi CC BY-NC 4.0.
https://www.kaggle.com/datasets/iamsouravbanerjee/biscuit-wrappers-dataset

[14] A. Aldadi, "Arduino Nicla Lays Maza Classification," Kaggle, 2026.
Lisensi CC0. https://www.kaggle.com/datasets/anasaldadi/arduino-nicla-lays-maza-classification

[15] N. Mishra, "Medicine tablet pack image dataset," Kaggle.
https://www.kaggle.com/datasets/nitesh31mishra/medicine-tablet-pack-image-dataset

[16] pkdarabi, "The Drug Name Detection Dataset," Kaggle. Lisensi CC BY 4.0.
https://www.kaggle.com/datasets/pkdarabi/the-drug-name-detection-dataset

[17] melikeklahc, "Yolocilin Medicine Box Detection (YOLOv8)," Kaggle. Lisensi CC BY 4.0.
https://www.kaggle.com/datasets/melikeklahc/yolocilin-medicine-box-detection

[18] apadoss, "recycle-waste," Kaggle. Lisensi Apache 2.0.
https://www.kaggle.com/datasets/apadoss/recycle-waste

[19] akshat103, "E Waste Image Dataset," Kaggle. Lisensi Apache 2.0.
https://www.kaggle.com/datasets/akshat103/e-waste-image-dataset

[20] kaanerkez, "Waste Classfication Dataset," Kaggle. Lisensi CDLA-Permissive 1.0.
https://www.kaggle.com/datasets/kaanerkez/waste-classfication-dataset

[21] M. Csizmadia, "Object Detection: Batteries, Dice, and Toy Cars," Kaggle. Lisensi CC0.
https://www.kaggle.com/datasets/markcsizmadia/object-detection-batteries-dices-and-toy-cars

[22] siddhantmaji, "Unified Waste Classification Dataset," Kaggle. Lisensi MIT.
https://www.kaggle.com/datasets/siddhantmaji/unified-waste-classification-dataset

[23] surajkumarjha1, "Fake vs Real Medicine Dataset (images)," Kaggle.
https://www.kaggle.com/datasets/surajkumarjha1/fake-vs-real-medicine-datasets-images

[24] estebanpacanchique, "Cigarette butt," Kaggle.
https://www.kaggle.com/datasets/estebanpacanchique/cigarette-butt

> Semua sitasi di atas adalah sumber nyata. Periksa ulang tiap tautan dan
> sesuaikan gaya penulisan (APA/IEEE) dengan ketentuan dosen.
