"""Eksekusi Grover G1-G8 di QPU IBM (Open Plan) atau uji kering dengan backend palsu (--fake).

Contoh:
  python 03_eksekusi_ibm.py --mode uji   --shots 200          # job uji kecil, catat pemakaian waktu
  python 03_eksekusi_ibm.py --mode rep --rep 1 --shots 2000   # repetisi 1 (satu job berisi G1-G8)
  python 03_eksekusi_ibm.py --mode uji --fake                  # uji kering offline (BUKAN data eksperimen)
Token: simpan dulu sekali via QiskitRuntimeService.save_account(...) (lihat README).
"""
import argparse, json, os, time, datetime
from qiskit import qpy
from qiskit.transpiler import generate_preset_pass_manager
import qiskit, qiskit_ibm_runtime
from grover_lib import CIRCUITS, P2, grover, counts_to_module

ap = argparse.ArgumentParser()
ap.add_argument("--mode", choices=["uji", "rep", "p2"], required=True)
ap.add_argument("--rep", type=int, default=0)
ap.add_argument("--shots", type=int, required=True)
ap.add_argument("--backend", default=None, help="nama backend; default: pakai config.json atau least_busy")
ap.add_argument("--fake", action="store_true", help="uji kering offline; output ke data_fake/, bukan data asli")
ap.add_argument("--relayout", action="store_true", help="abaikan layout tersimpan, biarkan transpiler memilih ulang")
ap.add_argument("--recover", default=None, metavar="JOB_ID", help="simpan hasil job yang sudah terkirim (tanpa kirim ulang); kalibrasi yang tersimpan = saat pemulihan, bukan saat eksekusi")
a = ap.parse_args()

D = "data_fake" if a.fake else "data"
os.makedirs(D, exist_ok=True)
cfg_path = f"{D}/config.json"
cfg = json.load(open(cfg_path)) if os.path.exists(cfg_path) else {}

# ---------- backend ----------
if a.fake:
    from qiskit_ibm_runtime.fake_provider import FakeSherbrooke
    from qiskit_aer import AerSimulator
    fb = FakeSherbrooke(); backend = AerSimulator.from_backend(fb); backend_name = "FAKE_" + fb.name
    from qiskit_aer.primitives import SamplerV2 as Sampler
    sampler = Sampler.from_backend(fb) if hasattr(Sampler, "from_backend") else Sampler()
else:
    from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler
    service = QiskitRuntimeService()
    name = a.backend or cfg.get("backend")
    backend = service.backend(name) if name else service.least_busy(operational=True, simulator=False)
    backend_name = backend.name
    sampler = Sampler(mode=backend)
cfg["backend"] = backend_name

# ---------- transpilasi ----------
SPEC = P2 if a.mode == "p2" else CIRCUITS   # mode p2: pemindaian k (pengayaan P2)
names = list(SPEC)
circs = [grover(*SPEC[c]) for c in names]
saved = {} if a.relayout else cfg.get("layouts", {})
isa, layouts = [], {}
for c, qc in zip(names, circs):
    kw = dict(backend=backend if not a.fake else fb, optimization_level=1, seed_transpiler=1234)
    if c in saved: kw["initial_layout"] = saved[c]
    t = generate_preset_pass_manager(**kw).run(qc)
    lay = t.layout.final_index_layout(filter_ancillas=True) if t.layout else None
    layouts[c] = [int(x) for x in lay][:qc.num_qubits] if lay else None
    isa.append(t)
for c, l in layouts.items():                      # layout pertama tiap rangkaian jadi acuan berikutnya
    cfg.setdefault("layouts", {}).setdefault(c, l)

info = {c: {"depth": t.depth(), "ops": dict(t.count_ops()),
            "n2q": sum(v for g, v in t.count_ops().items() if g in ("cz", "ecr", "cx", "swap", "rzz")),
            "layout": layouts[c]} for c, t in zip(names, isa)}
for c in names: print(c, info[c])

# ---------- jalankan ----------
tag = {"uji": "uji", "rep": f"rep{a.rep}", "p2": f"p2rep{a.rep}"}[a.mode]
use = names if a.mode in ("rep", "p2") else ["G1", "G5"]      # job uji: satu N=4 dan satu N=8 saja
sel = [isa[names.index(c)] for c in use]
t0 = datetime.datetime.now().isoformat(timespec="seconds")
if a.recover:   # ambil hasil job yang SUDAH dikirim (tidak memakai jatah); hanya untuk job nyata
    assert not a.fake, "--recover hanya untuk job IBM nyata"
    job = service.job(a.recover)
    t0 = job.creation_date.astimezone().replace(tzinfo=None).isoformat(timespec="seconds")
    print("PULIHKAN job", a.recover, "| waktu kirim asli:", t0)
else:
    job = sampler.run(sel, shots=a.shots)
jid = job.job_id() if callable(getattr(job, "job_id", None)) else "FAKE"
print("job id:", jid, "| menunggu hasil (bisa antri)...")
res = job.result()

usage = None
if not a.fake:
    # detik QPU yang ditagihkan: metrics() paling andal; job.usage() bisa terbaca 0 bila dipanggil terlalu dini
    try: usage = job.metrics().get("usage", {}).get("qpu_charge_time_seconds")
    except Exception: usage = None
    if not usage:
        try: usage = job.usage()
        except Exception: usage = None
counts = {c: counts_to_module(res[i].data.meas.get_counts()) for i, c in enumerate(use)}

# ---------- simpan ----------
out = {"tag": tag, "job_id": jid, "backend": backend_name, "shots": a.shots, "waktu_kirim": t0,
       "qiskit": qiskit.__version__, "qiskit_ibm_runtime": qiskit_ibm_runtime.__version__,
       "usage_seconds": usage, "transpiled": {c: info[c] for c in use}, "counts_modul_q0_kiri": counts}
json.dump(out, open(f"{D}/{tag}.json", "w"), indent=1)
with open(f"{D}/{tag}_transpiled.qpy", "wb") as f: qpy.dump(sel, f)
if not a.fake:
    try:  # data kalibrasi saat eksekusi untuk qubit yang dipakai
        props = backend.properties().to_dict()
        json.dump(props, open(f"{D}/{tag}_kalibrasi.json", "w"), default=str)
    except Exception as e:
        print("kalibrasi via properties() gagal:", e, "-> simpan manual dari dashboard IBM")
json.dump(cfg, open(cfg_path, "w"), indent=1)
with open(f"{D}/log_eksekusi.csv", "a") as f:
    f.write(f"{t0},{jid},{backend_name},{'+'.join(use)},{a.shots},{usage},{tag}\n")
print("selesai. usage (detik):", usage, "-> tersimpan di", D)
if a.mode == "uji" and usage:
    n = len(CIRCUITS)
    print(f"Perkiraan kasar: 5 repetisi x 8 rangkaian ~ {usage/2*n*5/60:.1f} menit (jatah 10 menit; N=8 lebih mahal, beri margin)")
