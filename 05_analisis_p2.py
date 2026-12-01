"""Analisis pengayaan P2: pemindaian k=0..4 untuk N=8 (target 111). Pemakaian: python 05_analisis_p2.py data"""
import sys, json, glob, os, numpy as np
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from qiskit import qpy
from grover_lib import P2, ideal_probs, p_classical

D = sys.argv[1] if len(sys.argv) > 1 else "data"
files = sorted(glob.glob(f"{D}/p2rep[0-9].json") + glob.glob(f"{D}/p2rep[0-9][0-9].json"))
reps = [json.load(open(f)) for f in files]; R = len(reps); assert R >= 3, "pengayaan butuh >=3 repetisi"
shots = reps[0]["shots"]; codes = list(P2); os.makedirs("figs", exist_ok=True)

def verdict(m, se, N, k):
    if m - (k + 1) / N > 2 * se: return "melampaui klasik"
    if m - 1 / N > 2 * se: return "lebih baik dari acak, belum melampaui klasik"
    if 1 / N - m > 2 * se: return "lebih buruk dari acak"
    return "tidak berbeda dari acak"

# estimasi kasar dari kalibrasi rep pertama (orde besar saja)
def estimate(tag):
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
                a, b = [qc.find_bit(q).index for q in inst.qubits]
                f *= 1 - g2.get((a, b), g2.get((b, a), np.median(list(g2.values()))))
            elif inst.operation.name == "measure":
                f *= 1 - ro[qc.find_bit(inst.qubits[0]).index]
        out[c] = f
    return out
try: est = estimate("p2rep1")
except Exception as e: est = {}; print("(estimasi kalibrasi dilewati:", e, ")")

rows = []
for c in codes:
    t, k = P2[c]; N = 2 ** len(t)
    P = []
    for r in reps:
        cnt = r["counts_modul_q0_kiri"][c]; P.append(cnt.get(t, 0) / sum(cnt.values()))
    P = np.array(P); m, sd = P.mean(), P.std(ddof=1); se = sd / np.sqrt(R)
    ideal = ideal_probs(t, k)[t]
    n2q = reps[0]["transpiled"][c]["n2q"]
    rows.append(dict(k=k, ideal=ideal, mean=m, sd=sd, se=se, sd_shot=np.sqrt(m * (1 - m) / shots), n2q=n2q,
                     acak=1 / N, klasik=p_classical(N, k), est=ideal * est[c] if c in est else None,
                     kes=verdict(m, se, N, k), rep=P.tolist()))

L = [f"Pemindaian k, N=8, target 111, {R} repetisi x {shots} shot, backend {reps[0]['backend']}", "",
     "| k | CZ pasca-transpilasi | P ideal | " + " | ".join(f"Rep{i+1}" for i in range(R)) + " | Rata-rata ± SE | SD | σ_shot | Acak | Klasik (k+1)/N | Estimasi kalibrasi | Kesimpulan |",
     "|" + "---|" * (R + 11)]
for r in rows:
    L.append(f"| {r['k']} | {r['n2q']} | {r['ideal']:.3f} | " + " | ".join(f"{p:.3f}" for p in r["rep"]) +
             f" | {r['mean']:.3f} ± {r['se']:.3f} | {r['sd']:.3f} | {r['sd_shot']:.3f} | {r['acak']:.3f} | {min(r['klasik'],1):.3f} | " +
             (f"{r['est']:.3f}" if r["est"] is not None else "-") + f" | {r['kes']} |")
open("tabel_p2.md", "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))

ks = [r["k"] for r in rows]
fig, ax = plt.subplots(figsize=(7.5, 4.3))
kk = np.linspace(0, 4, 200); th = np.arcsin(1 / np.sqrt(8))
ax.plot(kk, np.sin((2 * kk + 1) * th) ** 2, color="#9aa5b1", lw=1.2, label="Rumus ideal (kontinu)")
ax.plot(ks, [r["ideal"] for r in rows], "o", color="#6b7785", label="Simulasi ideal")
ax.errorbar(ks, [r["mean"] for r in rows], yerr=[r["sd"] for r in rows], fmt="s-", color="#2a6fdb", capsize=3, label=f"QPU (rata-rata ± SD, n={R})")
ax.plot(ks, [min(r["klasik"], 1) for r in rows], "--", color="#d97706", label="Klasik (k+1)/N")
ax.axhline(1 / 8, ls=":", color="#c0392b", label="Acak 1/N")
ax.set_xlabel("jumlah iterasi k"); ax.set_ylabel("P_sukses"); ax.set_ylim(0, 1.05); ax.set_xticks(ks)
ax.legend(fontsize=8); ax.set_title("Pengayaan P2: pemindaian k, N=8, target 111", fontsize=10)
fig.tight_layout(); fig.savefig("figs/p2_scan.png", dpi=200)
