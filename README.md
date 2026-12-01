# Proyek UAS F — Grover × IBM QPU (EL4143)

## Urutan menjalankan
```
pip install qiskit qiskit-ibm-runtime qiskit-aer matplotlib numpy scipy
python 01_simulasi.py          # simulasi ideal G1-G8 -> data/simulasi_ideal.json
python 02_analitik_check.py    # verifikasi numerik butir Analitik A1-A2
# sekali saja, token dari IBM Quantum Platform:
python -c "from qiskit_ibm_runtime import QiskitRuntimeService as S; S.save_account(token='TOKEN', overwrite=True)"
python 03_eksekusi_ibm.py --mode uji --shots 200            # job uji; lihat 'usage (detik)'
python 03_eksekusi_ibm.py --mode rep --rep 1 --shots <S>    # ulangi rep 2..5, backend & layout dikunci via data/config.json
python 04_analisis.py data     # tabel_ringkasan.md, figs/bar_sim_vs_exp.png, estimasi_kalibrasi.json
```
## Penting
- `data_fake/`, `*_FAKE*`: hasil uji pipeline dengan simulator ber-noise (FakeSherbrooke). BUKAN data eksperimen. Jangan dilaporkan, hapus sebelum mengumpulkan.
- Memilih shot: dari job uji (G1 + G5, S shot) ambil usage detik u. Perkiraan satu repetisi ~ 4u (G1-G4 ringan, G5-G8 lebih berat, beri margin 30-50%). Total 5 rep + 1 uji harus < 600 detik. Tulis alasan pemilihan shot di laporan.
- Jatah 10 menit adalah per akun per bulan. Cek reset bulanan di dashboard; jangan menghabiskan jatah untuk percobaan lain.
- Bila layout qubit fisik berbeda antarjob, itu dicatat di rep*.json (`transpiled.*.layout`); bahas di laporan.
- Catat versi: lihat field `qiskit` dan `qiskit_ibm_runtime` di rep*.json.
- Kalibrasi: `rep*_kalibrasi.json` disimpan otomatis; bila gagal, salin manual dari dashboard IBM (galat gerbang, readout, T1, T2).

## Tambahan (pengayaan P2, gambar, laporan)
- `python 03_eksekusi_ibm.py --mode p2 --rep N --shots S`: pemindaian k=0..4 (N=8, target 111) -> `data/p2rep*.json`.
- `--recover JOB_ID`: simpan hasil job yang sudah terkirim tanpa mengirim ulang (kalibrasi = saat pemulihan).
- `python 05_analisis_p2.py data` (tabel_p2.md, figs/p2_scan.png), `python 06_gambar.py data` (diagram, layout), `python 07_tabel_tex.py data` (tabel LaTeX ke docs/sections/gen_*.tex).
- Laporan: `docs/` (LaTeX). Salin `figs/*.png` ke `docs/assets/figures/` setelah menjalankan ulang, lalu `pdflatex`, `bibtex`, `pdflatex` x2.
- Gunakan venv `quantum/` di root repo (bukan Python global).
