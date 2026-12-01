"""Gambar untuk laporan: diagram G1-G8 (logis), contoh pasca-transpilasi (dari data/rep1_transpiled.qpy), dan layout fisik.
Pemakaian: python 06_gambar.py data   -> figs/diagram_*.png, figs/layout_fisik.png"""
import sys, json, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from qiskit import qpy
from grover_lib import CIRCUITS, grover

D = sys.argv[1] if len(sys.argv) > 1 else "data"
os.makedirs("figs", exist_ok=True)

# 1) rangkaian logis (sebelum transpilasi), tanpa pengukuran agar ringkas
for c, (t, k) in CIRCUITS.items():
    grover(t, k, measure=False).draw("mpl", fold=-1, filename=f"figs/diagram_{c}_logis.png", scale=0.7)
    plt.close("all")

# 2) pasca-transpilasi (rep 1): G1 dan G5 sebagai contoh; sisanya diringkas di tabel
circ = dict(zip(CIRCUITS, qpy.load(open(f"{D}/rep1_transpiled.qpy", "rb"))))
for c in ("G1", "G5"):
    circ[c].draw("mpl", fold=45, idle_wires=False, filename=f"figs/diagram_{c}_transpilasi.png", scale=0.6)
    plt.close("all")

# 3) layout fisik: rantai qubit yang dipakai + galat CZ dari kalibrasi rep1
props = json.load(open(f"{D}/rep1_kalibrasi.json"))
g2 = {}
for g in props["gates"]:
    if len(g["qubits"]) == 2:
        e = [p["value"] for p in g["parameters"] if p["name"] == "gate_error"]
        if e: g2[tuple(g["qubits"])] = e[0]
def ro(i): return next(p["value"] for p in props["qubits"][i] if p["name"] == "readout_error")
chains = {"G1-G4 (N=4)": [0, 1], "G6-G8 (N=8)": [69, 70, 71], "G5 (N=8)": [141, 142, 143]}
fig, ax = plt.subplots(figsize=(8, 3.2)); ax.axis("off"); x0 = 0
for name, ch in chains.items():
    ax.text(x0 + (len(ch) - 1) / 2, 0.75, name, ha="center", fontsize=9, weight="bold")
    for j, q in enumerate(ch):
        ax.scatter(x0 + j, 0, s=1100, color="#2a6fdb", zorder=3)
        ax.text(x0 + j, 0, f"q{q}", ha="center", va="center", color="white", fontsize=9, zorder=4)
        ax.text(x0 + j, -0.38, f"RO {ro(q)*100:.1f}%", ha="center", fontsize=7)
        if j:
            e = g2.get((ch[j - 1], q), g2.get((q, ch[j - 1])))
            ax.plot([x0 + j - 1, x0 + j], [0, 0], color="#6b7785", lw=2, zorder=1)
            ax.text(x0 + j - 0.5, 0.17, f"CZ {e*100:.2f}%", ha="center", fontsize=7)
    x0 += len(ch) + 0.8
ax.set_xlim(-0.6, x0 - 0.4); ax.set_ylim(-0.7, 1.0)
fig.tight_layout(); fig.savefig("figs/layout_fisik.png", dpi=200)
print("selesai: figs/diagram_*_logis.png, diagram_G1/G5_transpilasi.png, layout_fisik.png")
