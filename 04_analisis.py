"""Analisis data Grover G1-G8 (Modul F, Bagian 7). Pemakaian: python 04_analisis.py data   (atau data_fake untuk uji pipeline)"""
import sys, json, glob, os, numpy as np
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from grover_lib import CIRCUITS, ideal_probs, p_classical

D = sys.argv[1] if len(sys.argv) > 1 else "data"
FAKE = "fake" in D
reps = [json.load(open(f)) for f in sorted(glob.glob(f"{D}/rep[0-9].json")+glob.glob(f"{D}/rep[0-9][0-9].json"))]
R = len(reps); assert R >= 2, "butuh >=2 repetisi"
codes = list(CIRCUITS)
os.makedirs("figs", exist_ok=True); sfx = "_FAKE" if FAKE else ""

def dist(counts, n):
    tot = sum(counts.values()); return {k: v / tot for k, v in counts.items()}, tot

def allkeys(n): return [format(i, f"0{n}b") for i in range(2**n)]

P = {c: [] for c in codes}; shots = reps[0]["shots"]; mean_dist = {}
for c in codes:
    t, k = CIRCUITS[c]; n = len(t); ds = []
    for r in reps:
        d, tot = dist(r["counts_modul_q0_kiri"][c], n); ds.append(d); P[c].append(d.get(t, 0.0))
    mean_dist[c] = {b: np.mean([d.get(b, 0) for d in ds]) for b in allkeys(n)}
sim = {c: ideal_probs(*CIRCUITS[c]) for c in codes}

rows = []
def stat(x):
    x = np.array(x); sd = x.std(ddof=1); return x.mean(), sd, sd / np.sqrt(len(x))
def verdict(m, se, N, k):
    if m - (k + 1) / N > 2 * se: return "melampaui klasik"
    if m - 1 / N > 2 * se: return "lebih baik dari acak, belum melampaui klasik"
    if 1 / N - m > 2 * se: return "lebih buruk dari acak"
    return "tidak berbeda dari acak"
def tvd(p, q): return 0.5 * sum(abs(p.get(b, 0) - q.get(b, 0)) for b in set(p) | set(q))

for c in codes:
    t, k = CIRCUITS[c]; N = 2 ** len(t); m, sd, se = stat(P[c])
    sig = np.sqrt(m * (1 - m) / shots)
    rows.append(dict(kode=c, N=N, target=t, k=k, ideal=sim[c][t], rep=P[c], mean=m, sd=sd, se=se,
                     sd_shot=sig, tvd=tvd(mean_dist[c], sim[c]), acak=1 / N, klasik=p_classical(N, k),
                     kesimpulan=verdict(m, se, N, k)))
# rata-rata N=4 per repetisi
avg4 = [np.mean([P[c][i] for c in codes[:4]]) for i in range(R)]
m4, sd4, se4 = stat(avg4)
row4 = dict(kode="Rata2 N=4", N=4, target="-", k=1, ideal=1.0, rep=avg4, mean=m4, sd=sd4, se=se4,
            sd_shot=np.sqrt(m4 * (1 - m4) / (shots * 4)), tvd=np.mean([r["tvd"] for r in rows[:4]]),
            acak=.25, klasik=.5, kesimpulan=verdict(m4, se4, 4, 1))

# --- tabel markdown ---
hdr = "| Rangk. | N | Target | k | P ideal | " + " | ".join(f"Rep{i+1}" for i in range(R)) + " | Rata-rata ± SE | SD | σ_shot | TVD | Acak | Klasik | Kesimpulan |"
lines = [hdr, "|" + "---|" * (hdr.count("|") - 1)]
for r in rows[:4] + [row4] + rows[4:]:
    lines.append(f"| {r['kode']} | {r['N']} | {r['target']} | {r['k']} | {r['ideal']:.3f} | " +
                 " | ".join(f"{x:.3f}" for x in r["rep"]) +
                 f" | {r['mean']:.3f} ± {r['se']:.3f} | {r['sd']:.3f} | {r['sd_shot']:.3f} | {r['tvd']:.3f} | {r['acak']:.3f} | {r['klasik']:.3f} | {r['kesimpulan']} |")
open(f"tabel_ringkasan{sfx}.md", "w", encoding="utf-8").write("\n".join(lines)); print("\n".join(lines))

# --- grafik batang ---
fig, ax = plt.subplots(figsize=(9, 4.5)); x = np.arange(len(codes)); w = .38
ax.bar(x - w/2, [r["ideal"] for r in rows], w, label="Simulasi ideal", color="#9aa5b1")
ax.bar(x + w/2, [r["mean"] for r in rows], w, yerr=[r["sd"] for r in rows], capsize=3, label=f"Eksperimen (rata-rata ± SD, n={R})", color="#2a6fdb")
for i, r in enumerate(rows):
    ax.hlines(r["klasik"], i - .45, i + .45, colors="#d97706", linestyles="--", lw=1.2, label="Klasik (k+1)/N" if i == 0 else None)
    ax.hlines(r["acak"], i - .45, i + .45, colors="#c0392b", linestyles=":", lw=1.2, label="Acak 1/N" if i == 0 else None)
ax.set_xticks(x); ax.set_xticklabels([f"{r['kode']}\n{r['target']}, k={r['k']}" for r in rows]); ax.set_ylabel("P_sukses"); ax.set_ylim(0, 1.25)
ax.legend(fontsize=8, ncol=2); ax.set_title("Grover: simulasi vs QPU" + (" — DATA UJI SIMULASI NOISE, BUKAN HASIL QPU" if FAKE else ""), fontsize=10)
fig.tight_layout(); fig.savefig(f"figs/bar_sim_vs_exp{sfx}.png", dpi=200)

# --- perkiraan kasar dari data kalibrasi (Bagian 7.1 no.6) ---
def calib_estimate(tag):
    from qiskit import qpy
    props = json.load(open(f"{D}/{tag}_kalibrasi.json")); circ = qpy.load(open(f"{D}/{tag}_transpiled.qpy", "rb"))
    g2 = {}
    for g in props["gates"]:
        if len(g["qubits"]) == 2:
            e = [p["value"] for p in g["parameters"] if p["name"] == "gate_error"]
            if e: g2[(g["qubits"][0], g["qubits"][1])] = e[0]
    ro = {i: next((p["value"] for p in q if p["name"] == "readout_error"), 0) for i, q in enumerate(props["qubits"])}
    out = {}
    for c, qc in zip(codes, circ):
        f = 1.0
        for inst in qc.data:
            if inst.operation.name in ("cz", "ecr", "cx"):
                a, b = [qc.find_bit(q).index for q in inst.qubits]; f *= 1 - g2.get((a, b), g2.get((b, a), np.median(list(g2.values()))))
            elif inst.operation.name == "measure":
                f *= 1 - ro[qc.find_bit(inst.qubits[0]).index]
        out[c] = sim[c][CIRCUITS[c][0]] * f
    return out
try:
    est = calib_estimate("rep1"); print("\nPerkiraan dari kalibrasi (orde besar saja):", {c: round(v, 3) for c, v in est.items()})
    json.dump(est, open(f"estimasi_kalibrasi{sfx}.json", "w"), indent=1)
except Exception as e: print("\n(estimasi kalibrasi dilewati:", e, ")")
