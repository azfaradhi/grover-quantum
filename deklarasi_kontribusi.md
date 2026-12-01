# Lembar Deklarasi Kontribusi Anggota (isi oleh kelompok)
| Nama | NIM | Kontribusi (spesifik) | Proporsi |
|---|---|---|---|
| ... | ... | ... | ..% |
(jumlah = 100%)

Kami, seluruh anggota kelompok, menyetujui isi deklarasi ini. (tanda tangan / konfirmasi tiap anggota)

# Deklarasi Penggunaan AI Generatif (draf — sesuaikan dengan kenyataan kelompok)
(a) Tool: Claude (Anthropic), model Claude Sonnet 5.5.
(b) Tujuan & (c) bagian yang dibantu serta verifikasi:
| Bagian | Bantuan AI | Verifikasi oleh kelompok |
|---|---|---|
| Kode rangkaian Grover, simulasi Statevector (grover_lib.py, 01_simulasi.py) | penulisan kode | simulasi dicocokkan dengan tabel modul 2.2 dan rumus sin^2 (selisih < 1e-9); kode dibaca dan dijalankan ulang oleh kelompok |
| Verifikasi numerik analitik (02_analitik_check.py) | penulisan kode | dicocokkan dengan penurunan tulisan tangan kelompok |
| Skrip eksekusi & analisis (03, 04) | penulisan kode, debugging | diuji dahulu dengan backend palsu; angka tabel dihitung ulang manual untuk satu rangkaian |
| Draf kerangka & penurunan analitik laporan | penulisan draf | kelompok membaca, menurunkan ulang sendiri, dan menyunting |
| Skrip tambahan (05-07), opsi --recover, menjalankan job QPU atas persetujuan | penulisan kode, menjalankan perintah | job ID dan usage dicocokkan dengan dasbor IBM dan log_eksekusi.csv |
| Isi bab Metode, Hasil, Analisis, Kesimpulan di docs/ | penulisan draf | kelompok membaca, memeriksa angka terhadap data/, dan menyunting |
| Notebook notebook/grover.ipynb dan template laporan Google Docs | penulisan kode dan kerangka dokumen | notebook dijalankan penuh; angka dicocokkan dengan tabel laporan |
| Data eksperimen | TIDAK ada | seluruh counts berasal dari job IBM (job ID di log) |
