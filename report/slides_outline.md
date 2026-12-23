# Kerangka Slide Presentasi — Waste Classification AI

1. **Judul**
   - Waste Classification AI
   - Nama kelompok, NIM, mata kuliah, dosen

2. **Masalah**
   - Sampah kota Indonesia naik: 43 juta ton (2023), +56% dari 2019
   - Pemilahan manual: lambat, salah, sampah salah pilah dibakar/dibuang

3. **Kaitan SDG**
   - #11 Kota berkelanjutan + #13 Aksi iklim

4. **Ide Solusi**
   - Aplikasi: unggah foto sampah → tebak kategori + tingkat yakin

5. **Cara Kerja (AI)**
   - Kumpul foto → latih model (transfer learning MobileNetV2) → aplikasi web

6. **Demo**
   - Tampilkan aplikasi: unggah foto, lihat hasil tebakan

7. **Hasil**
   - Akurasi data uji: v1 92,68% -> v2 94,68% -> v3 94,45% (13 kelas) -> v4 93,35% (+ foto TACO, data uji lebih sulit) -> v5 93,31% (+ 730 foto kertas dunia nyata) -> v6 90,57% (12 kelas, kertas dan kardus digabung, + 4.080 foto dunia nyata) -> v8 90,67% (13 kelas, kemasan obat dan multilayer dipisah) -> v9 90,45% (+ 1.126 foto bungkus snack) -> v10 91,24% (+ 377 foto strip tablet, bobot kelas lebih kecil) -> v14 89,80% (11 kelas, 2.500 foto per kelas, macro F1 0,899)
   - Dataset diseimbangkan: selisih kelas terbesar 8,8x -> 1,0x (tiap kelas 2.500 foto)
   - Uji 1.000 foto baru: v10 69,1% -> v14 82,4% (5 jenis: 75,4% -> 87,1%)
   - Benda lain ditebak kemasan obat: v9 93 foto -> v10 27 foto (dari 5.616 foto uji)
   - Uji 328 foto bungkus snack yang belum pernah dilihat: v8 4,6% -> v9 97,3%
   - Uji 1.080 foto dunia nyata yang belum pernah dilihat: v5 45,6% -> v6 77,2%
   - Uji 150 foto kertas dunia nyata yang belum pernah dilihat: v4 66,7% -> v5 96,0%
   - Kelas baru: Kemasan Multilayer (bungkus obat), karena bungkus paracetamol dulu ditebak kertas

8. **Keterbatasan & Pengembangan**
   - [ISI: jumlah foto, variasi, rencana lanjut]

9. **Kesimpulan**
   - Ringkas masalah, solusi, hasil

10. **Kontribusi Anggota + Daftar Pustaka**
    - Tabel kontribusi singkat + 5+ sumber
