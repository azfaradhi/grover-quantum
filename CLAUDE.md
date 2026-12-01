# CLAUDE.md — Proyek UAS F: Grover × IBM QPU (EL4143 Teknologi dan Komputasi Kuantum)

Bahasa kerja: Indonesia (laporan, komentar, komunikasi). Identifier kode dan istilah teknis boleh Inggris.

## Tujuan
Tugas besar kelompok (5 orang). Implementasi Grover N=4 (2 qubit) dan N=8 (3 qubit), jalankan di simulator ideal dan QPU IBM (Open Plan), bandingkan dengan dua garis acuan: tebakan acak 1/N dan klasik terbaik (k+1)/N. **Deadline: 14 Desember 2026, 23.59 WIB. Eksekusi IBM selesai paling lambat 7 Desember.**
Sumber otoritatif: `TOR_Proyek_UAS.pdf` dan `F_modul_grover_ibm.pdf` (modul menang bila ada keraguan; modul lain A–E bukan milik kelompok ini, abaikan).

## ATURAN KERAS (jangan dilanggar, meski diminta)
1. **Dilarang membuat, memperkirakan, atau "mengisi" data eksperimen.** Fabrikasi/manipulasi data = nilai nol. Angka QPU hanya boleh berasal dari `data/rep*.json` hasil job IBM nyata (ada job ID di `data/log_eksekusi.csv`). Bagian laporan bertanda **[ISI]** dibiarkan kosong sampai data nyata ada.
2. `data_fake/` dan file `*_FAKE*` hanya untuk menguji pipeline. Jangan pernah dikutip di laporan, jangan dikumpulkan.
3. Jangan membagikan atau menerima data dari kelompok lain.
4. Jatah IBM Open Plan = **10 menit/bulan/akun (600 detik)**. Jangan mengirim job ke QPU asli tanpa persetujuan eksplisit pengguna di sesi ini, dan selalu tampilkan estimasi pemakaian dulu. Jangan menjalankan `03_eksekusi_ibm.py` tanpa `--fake` kecuali pengguna menyuruh.
5. Jangan pernah menulis token API ke file, log, commit, atau output. Token hanya via `QiskitRuntimeService.save_account` di mesin pengguna.
6. Klaim di laporan dibatasi data: perbandingan hanya dalam jumlah query (bukan waktu); N≤8 tidak membuktikan keunggulan kuantum praktis; klaim terhadap garis acuan hanya sah jika selisih > 2 SE. Satu kali eksekusi tidak membuktikan apa pun (menurunkan skor B).
7. Penggunaan AI wajib dideklarasikan spesifik (tool, tujuan, bagian, cara verifikasi). Jaga `deklarasi_kontribusi.md` tetap akurat: bila Claude Code membantu bagian baru, tambahkan barisnya.
8. Kode yang diadaptasi dari sumber lain wajib disitasi (kerangka oracle/diffuser berasal dari Bagian 5.3 modul).

## Struktur repo
```
grover_lib.py          rangkaian (oracle, diffuser, grover), to_module, ideal_probs, p_theory, p_classical
01_simulasi.py         simulasi ideal G1-G8, assert cocok rumus -> data/simulasi_ideal.json
02_analitik_check.py   verifikasi numerik A1-A2 (oracle = R1, diffuser = -R2)
03_eksekusi_ibm.py     --mode uji|rep, --shots, --rep, --fake, --relayout; simpan counts/job ID/kalibrasi/qpy
04_analisis.py <dir>   tabel_ringkasan.md, figs/bar_sim_vs_exp.png, estimasi_kalibrasi.json
laporan_draf.md        draf laporan (8-12 hlm), bagian [ISI] menunggu data
deklarasi_kontribusi.md, naskah_video.md, README.md
data/                  data asli (rep1..5.json, *_kalibrasi.json, *_transpiled.qpy, config.json, log_eksekusi.csv)
```
Jalankan skrip dari root repo, tanpa `python -I` (skrip mengimpor `grover_lib` dari direktori kerja).

## Spesifikasi eksperimen (dari modul, jangan diubah)
| Kode | N | Target | k | P ideal |
|---|---|---|---|---|
| G1–G4 | 4 | 00, 01, 10, 11 | 1 | 1 |
| G5, G6 | 8 | 111 | 1, 2 | 0,781 / 0,945 |
| G7, G8 | 8 | 010 | 1, 2 | 0,781 / 0,945 |
- 1 job per repetisi berisi G1–G8, 5 repetisi, shot sama di semua job, backend sama bila mungkin.
- Pengayaan (butuh ≥1 untuk skor 4): P1 Grover n≥4 (k=3 untuk n=4, k=4 untuk n=5, ≥3 repetisi); P2 pemindaian k=0..4 untuk N=8 (≥3 repetisi). Hitung kebutuhan menit sebelum mulai.

## Konvensi penting (sumber bug paling umum)
- **Urutan qubit:** modul menulis bitstring dengan q0 di KIRI; Qiskit little-endian (q_{n-1}…q0). Semua hasil Qiskit wajib lewat `to_module` / `counts_to_module` sebelum dihitung. Uji selalu dengan target asimetris (01, 10, 010).
- Oracle target: X pada qubit ber-bit 0, lalu CZ/CCZ, lalu X lagi. Diffuser H-X-CZ-X-H menghasilkan −R₂ (fase global, tidak memengaruhi ukur).
- CCZ tidak native: transpiler menguraikannya (CNOT + 1-qubit, plus SWAP bila tidak bertetangga). Catat jumlah gerbang 2-qubit pasca-transpilasi untuk G5–G8.
- Transpilasi: `generate_preset_pass_manager(optimization_level=1, seed_transpiler=1234)`; layout rep 1 disimpan di `data/config.json` dan dipakai ulang. Bila layout/backend berbeda antarjob, catat dan bahas.
- Catat versi `qiskit` dan `qiskit-ibm-runtime` (API berubah antarversi); versi tercatat otomatis di tiap `rep*.json`. Sampler: `SamplerV2`, hasil di `result[i].data.meas.get_counts()`.

## Analisis (Modul Bagian 7)
- P = counts/shot setelah pemetaan; per repetisi: P_sukses tiap rangkaian dan rata-rata N=4; lalu rata-rata, SD (ddof=1), SE = SD/√5.
- σ_shot = √(P(1−P)/N_shot); bandingkan dengan SD antar-repetisi (bila jauh lebih besar: drift kalibrasi/layout).
- TVD(p,q) = ½ Σ|p_b − q_b| antara rata-rata distribusi eksperimen dan simulasi.
- Kesimpulan per konfigurasi (hanya bila selisih > 2 SE): melampaui klasik (P > (k+1)/N) / lebih baik dari acak tapi belum melampaui klasik / tidak berbeda dari acak.
- Estimasi kasar: P_ideal × Π(1−galat 2q) × Π(1−galat readout); yang dicari orde besar, bukan kecocokan persis.
- Diskusikan galat readout terpisah dari galat gerbang. Klaim sumber galat harus didukung data kalibrasi.

## Cara bekerja dengan repo ini
- Sebelum mengubah kode inti, jalankan `python 01_simulasi.py` dan `python 02_analitik_check.py`; keduanya harus lolos (assert selisih < 1e-9, semua "True").
- Setelah mengubah `04_analisis.py`, uji dengan `python 04_analisis.py data_fake` dan periksa grafik secara visual.
- Jangan menyunting `data/rep*.json`, `log_eksekusi.csv`, atau berkas kalibrasi secara manual. Data mentah bersifat read-only; turunan dihitung ulang oleh skrip.
- Perubahan angka di laporan harus ditelusuri ke berkas data; jangan menyalin angka dari ingatan atau dari output lama.
- Laporan: 8–12 halaman; struktur pendahuluan, dasar teori, metode, hasil, analisis dan diskusi, kesimpulan, referensi. Wajib memuat: diagram G1–G8 sebelum/sesudah transpilasi + layout fisik, turunan analitik, bar chart sim vs eksperimen (rata-rata ± SD), tabel ringkasan + TVD + dua garis acuan, data kalibrasi, kode/counts/log.
- Video ≤ 15 menit, tautan publik; wajib demo simulasi Qiskit, demo QPU dianjurkan; semua anggota tampil.

## Status (perbarui setiap selesai tahap)
- [x] Simulasi ideal G1–G8 cocok dengan rumus
- [x] Verifikasi numerik analitik, skrip eksekusi (diuji di backend palsu), skrip analisis (diuji di data palsu)
- [x] Draf laporan, deklarasi, naskah video (kerangka)
- [x] Akun IBM + token + job uji (usage 2 s) → shot 4000, backend ibm_fez
- [x] 5 repetisi G1–G8 di QPU (selesai 24 Nov 2026; total usage 57 s dari 600 s; rep1 dipulihkan via --recover)
- [x] Pengayaan P2 (pemindaian k=0..4, 5 rep x 4000 shot, usage 35 s; total jatah terpakai 92 s dari 600 s)
- [x] Analisis data nyata, bagian Hasil/Analisis/Kesimpulan di docs/ terisi, diagram transpilasi (sisa [ISI]: nama/NIM, kontribusi, argumen optimalitas klasik A4)
- [ ] Video, deklarasi kontribusi terisi, cek akhir (rubrik A 40% / B 30% / C 20% / D 10%)