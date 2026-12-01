# Algoritma Grover pada QPU Superkonduktor IBM: Perbandingan Simulasi Ideal, Strategi Klasik, dan Tebakan Acak
*Draf laporan EL4143 — Proyek F. Bagian bertanda **[ISI]** menunggu data eksperimen asli; jangan diisi dengan angka perkiraan.*

## 1. Pendahuluan
Algoritma Grover mencari satu item bertanda di antara N item tak terstruktur dengan ≈ (π/4)√N query, dibanding Θ(N) pemeriksaan klasik. Keunggulan ini kuadratik dan diukur dalam jumlah query, bukan waktu. Untuk N kecil (4 dan 8) keunggulan itu belum bermakna praktis, sehingga pertanyaan yang diuji bersifat konkret: (i) apakah QPU menemukan target lebih sering daripada strategi klasik dengan jumlah query sama, dan (ii) bagaimana keandalan berubah ketika qubit dan iterasi bertambah (N=4, k=1 vs N=8, k=1,2). Eksperimen memakai 8 rangkaian (G1–G8), 5 repetisi pada QPU IBM melalui Open Plan. **[ISI: backend, tanggal]**

## 2. Dasar Teori
### 2.1 Operator Grover
Dengan |s⟩ = H^{⊗n}|0…0⟩ = N^{-1/2} Σ|x⟩, oracle R₁ = I − 2|w⟩⟨w| dan diffuser R₂ = 2|s⟩⟨s| − I, satu iterasi adalah G = R₂R₁ (satu query). Rangkaian diffuser H–X–CZ(…)–X–H menghasilkan −R₂; tanda minus adalah fase global sehingga tidak memengaruhi pengukuran (diverifikasi numerik: `02_analitik_check.py`).

### 2.2 Penurunan analitik
**(A1) N=4, target 11.** Basis (00,01,10,11) dalam konvensi modul. |s⟩ = ½(1,1,1,1)ᵀ, R₁ = diag(1,1,1,−1), R₂ = ½J − I (J matriks semua-satu):
R₂ = ½ [[−1,1,1,1],[1,−1,1,1],[1,1,−1,1],[1,1,1,−1]].
R₁|s⟩ = ½(1,1,1,−1)ᵀ. Karena ⟨s|R₁s⟩ = ½, R₂R₁|s⟩ = 2|s⟩⟨s|R₁s⟩ − R₁|s⟩ = |s⟩ − R₁|s⟩ = (0,0,0,1)ᵀ = |11⟩ (tepat, bahkan tanpa fase global).

**(A2) Oracle.** Misalkan Z_C = I − 2|1…1⟩⟨1…1| (CZ atau CCZ) dan X_Z = ⊗_{i: w_i=0} X_i. X_Z|w⟩ = |1…1⟩ dan X_Z² = I, sehingga X_Z Z_C X_Z = I − 2 X_Z|1…1⟩⟨1…1|X_Z = I − 2|w⟩⟨w| = R₁. Target 01 (q₀=0, q₁=1): X pada q₀; target 10: X pada q₁; 00: X pada q₀ dan q₁; target 11: tanpa X; 010: X pada q₀ dan q₂ lalu CCZ. Diverifikasi: operator rangkaian = R₁ persis untuk 00, 01, 10, 11, 010, 111.

**(A3) Peluang sukses.** Seluruh dinamika berada pada bidang ⟨|w⟩, |w⊥⟩⟩ dengan |w⊥⟩ = (N−1)^{-1/2} Σ_{x≠w}|x⟩. |s⟩ = sinθ₀|w⟩ + cosθ₀|w⊥⟩, sinθ₀ = 1/√N. R₁ adalah pencerminan terhadap sumbu |w⊥⟩ dan R₂ pencerminan terhadap |s⟩. Dua pencerminan berurutan adalah rotasi sebesar dua kali sudut antar sumbunya; sudut |w⊥⟩ ke |s⟩ adalah θ₀, sehingga G memutar 2θ₀ ke arah |w⟩. Setelah k iterasi sudut dari |w⊥⟩ adalah (2k+1)θ₀ dan **P(k) = sin²((2k+1)θ₀)**. Optimal saat (2k+1)θ₀ ≈ π/2, k ≈ π/(4θ₀) − ½ ≈ (π/4)√N.
Nilai: N=4 (θ₀=30°): 0,25 / 1 / 0,25 / 0,25 / 1 untuk k=0…4. N=8 (θ₀≈20,70°): 0,125 / 0,781 / 0,945 / 0,330 / 0,012. Cocok dengan simulasi Statevector (selisih < 10⁻⁹).

**(A4) Garis acuan klasik.** Periksa k item berbeda dengan oracle. Dengan peluang k/N target ditemukan; bila tidak (peluang (N−k)/N), tebak satu dari N−k sisa: peluang benar 1/(N−k). Total P = k/N + ((N−k)/N)(1/(N−k)) = (k+1)/N. Optimalitas: query non-adaptif/adaptif pada item yang belum diperiksa tidak bisa lebih baik daripada ini untuk target seragam. **[verifikasi kelompok: tuliskan argumen ini dengan kata sendiri]**

## 3. Metode Eksperimen
- Rangkaian G1–G8 (tabel modul 4.1). Diagram sebelum/sesudah transpilasi, layout fisik: **[ISI, dari rep*.json dan qc.draw()]**.
- Simulasi ideal: Qiskit Statevector (`01_simulasi.py`); urutan qubit dipetakan ke konvensi q₀ di kiri (`to_module`).
- Eksekusi: `qiskit-ibm-runtime` SamplerV2 (versi **[ISI]**), `generate_preset_pass_manager` optimization_level=1, seed 1234, layout dikunci dari repetisi 1. Satu job per repetisi berisi G1–G8, 5 repetisi, shot = **[ISI]**/rangkaian. Alasan pemilihan shot: **[ISI dari job uji: usage detik, jatah 600 detik]**.
- Data kalibrasi diambil saat eksekusi. Log: job ID, backend, waktu, usage (lampiran).
- Analisis (`04_analisis.py`): P = counts/shot; SD & SE = SD/√5 antar-repetisi; σ_shot = √(P(1−P)/N_shot); TVD terhadap simulasi; kesimpulan per konfigurasi hanya jika selisih terhadap garis acuan > 2 SE; estimasi kasar P_ideal·Π(1−galat).

## 4. Hasil
Tabel ringkasan (`tabel_ringkasan.md`), grafik batang simulasi vs eksperimen ± SD, TVD, jumlah gerbang 2-qubit hasil transpilasi per rangkaian, data kalibrasi. **[ISI]**

## 5. Analisis dan Diskusi
Jawab dengan merujuk data (Modul 7.2): **[ISI]**
1. P_sukses N=8 vs N=4 dan kaitannya dengan jumlah gerbang 2-qubit setelah transpilasi.
2. Apakah k=2 > k=1 untuk N=8? Jika tidak, uji dugaan "rangkaian dua kali lebih dalam" dengan jumlah gerbang 2-qubit & estimasi dari kalibrasi.
3. 010 vs 111: apakah perbedaan sebanding dengan tambahan X atau tidak signifikan (bandingkan terhadap 2 SE)?
4. Kesimpulan per konfigurasi: melampaui klasik / hanya lebih baik dari acak / tidak beda dari acak.
5. SD antar-repetisi vs σ_shot; bila jauh lebih besar → drift kalibrasi / layout berbeda.
6. (Pengayaan, bila dikerjakan) P vs n atau vs k.
Sumber galat yang dibahas (didukung data): galat gerbang 2-qubit & routing (SWAP), dekoherensi T₁/T₂, galat pembacaan (dibahas terpisah dari galat gerbang), perubahan kalibrasi. Batas klaim: perbandingan hanya dalam jumlah query, bukan waktu; untuk N ≤ 8 tidak menunjukkan keunggulan kuantum praktis; satu kali eksekusi tidak membuktikan apa pun.

## 6. Kesimpulan **[ISI setelah analisis]**

## Referensi
[1] Nielsen & Chuang, *Quantum Computation and Quantum Information*, 10th Anniv. Ed., Cambridge UP, 2010, Bag. 6.1. [2] Grover, "A fast quantum mechanical algorithm for database search" (STOC 1996) / PRL 79, 325 (1997). [3] Watrous, *Understanding Quantum Information and Computation*. [4] Dokumentasi IBM Quantum & Qiskit. [5] Modul Proyek UAS F, EL4143 (kerangka kode oracle/diffuser diadaptasi dari modul).
