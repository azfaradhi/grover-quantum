# Pembagian Tugas — Proyek UAS F (Grover × IBM QPU)

Kode, eksekusi QPU, dan draf LaTeX sudah ada. Tugas tiap anggota: **memverifikasi** satu bagian, **menulis** bab terkait di laporan dengan kata sendiri, dan **menjelaskannya** di video.

Pengumpulan: **Senin, 14 Desember 2026, 23.59 WIB.**

## Ringkasan

| Anggota | Peran | Menulis (bab) | Video |
|---|---|---|---|
| A1 (koordinator) | Eksekusi dan data mentah | Metode; Lampiran | Metode + demo bukti job (±3 mnt) |
| A2 | Teori dan analitik | Pendahuluan; Dasar Teori | Masalah dan teori (±3 mnt) |
| A3 | Rangkaian, simulasi, transpilasi | Rangkaian dan urutan qubit; Hasil: transpilasi | Rangkaian + demo simulasi (±3 mnt) |
| A4 | Statistik hasil G1–G8 dan P2 | Cara analisis; Hasil: tabel, grafik, P2 | Hasil (±3 mnt) |
| A5 | Kalibrasi dan sumber galat | Analisis dan Diskusi; Kesimpulan | Analisis dan penutup (±3 mnt) |

Nama: A1 = ______ , A2 = ______ , A3 = ______ , A4 = ______ , A5 = ______

## Checklist verifikasi

### A1 — Eksekusi dan data mentah
- [ ] 11 job di `data/log_eksekusi.csv` cocok dengan dasbor IBM (job ID, backend, waktu, pemakaian). Pakai pemakaian dari dasbor; baris uji di CSV tertulis 0, seharusnya 2 s.
- [ ] Counts `data/rep1.json` cocok dengan hasil job `dc2gkn5s2omc738bv4gg` di dasbor (job ini dipulihkan dengan `--recover`).
- [ ] Total counts tiap rangkaian = 4000; versi qiskit dan runtime sama dengan yang ditulis di laporan.
- [ ] Membaca `03_eksekusi_ibm.py` dan bisa menjelaskan transpilasi serta penguncian layout.
- [ ] Tidak ada token API di berkas yang akan dikumpulkan.

### A2 — Teori dan analitik
- [ ] Menurunkan sendiri di kertas: A1 (matriks N=4), A2 (oracle = R1), A3 (rumus P(k)), A4 (garis klasik).
- [ ] Menulis sendiri argumen mengapa (k+1)/N adalah strategi klasik terbaik (belum ada di draf).
- [ ] Tabel P(k) dihitung ulang dan cocok; hasil `02_analitik_check.py` semua `True`.
- [ ] Referensi dicek: benar ada, dan semuanya disitasi.

### A3 — Rangkaian, simulasi, transpilasi
- [ ] Run All `notebook/grover.ipynb` di laptop sendiri tanpa error.
- [ ] Menjelaskan urutan qubit (q0 di kiri vs little-endian) dengan contoh target 01 dan 10.
- [ ] Diagram G1–G8 sesuai spesifikasi modul (target, k, letak gerbang X).
- [ ] Jumlah CZ, kedalaman, dan qubit fisik cocok dengan `data/rep*.json`.
- [ ] Bisa menjelaskan kenapa N=8 jauh lebih dalam, dan kenapa job uji 21 CZ sedangkan rep 1–5 24 CZ.

### A4 — Statistik hasil
- [ ] Hitung ulang manual (spreadsheet) untuk G5 dan satu rangkaian N=4: P tiap repetisi, rata-rata, SD, SE, σ shot, TVD.
- [ ] Hitung rata-rata N=4 per repetisi.
- [ ] Kesimpulan tiap konfigurasi benar menurut aturan 2 SE.
- [ ] Angka di tabel laporan sama dengan keluaran notebook Langkah 7 dan 8.
- [ ] Tabel mengikuti format modul Bagian 6 (ada baris rata-rata N=4).

### A5 — Kalibrasi dan analisis
- [ ] T1, T2, galat pembacaan, galat CZ di laporan cocok dengan `data/rep1_kalibrasi.json`.
- [ ] Cek estimasi kasar untuk satu rangkaian secara manual.
- [ ] Enam pertanyaan modul 7.2 terjawab, tiap klaim didukung angka.
- [ ] Dugaan tanpa data ditulis sebagai hipotesis (routing, dekoherensi, crosstalk, perpindahan hasil G5).
- [ ] Batas klaim tertulis: hanya jumlah query, N ≤ 8 bukan keunggulan praktis.