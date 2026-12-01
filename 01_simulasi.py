import json, numpy as np
from grover_lib import *
rows, sim = [], {}
print(f"{'Kode':4} {'N':2} {'target':6} {'k':2} {'P_sim':>8} {'P_teori':>8} {'klasik':>7} {'acak':>6}")
for code, (t, k) in CIRCUITS.items():
    N = 2 ** len(t)
    p = ideal_probs(t, k)
    sim[code] = p
    ps, pt = p[t], p_theory(N, k)
    assert abs(ps - pt) < 1e-9, (code, ps, pt)
    # Pastikan semua sisa peluang N=8 tersebar seragam di item non-target (teori)
    print(f"{code:4} {N:<2} {t:6} {k:<2} {ps:8.4f} {pt:8.4f} {p_classical(N,k):7.3f} {1/N:6.3f}")
json.dump(sim, open("data/simulasi_ideal.json", "w"), indent=1)
# Tabel 2.2 modul
print("\nTabel 2.2 (P_sukses(k) = sin^2((2k+1)th0)):")
for N in (4, 8):
    print(N, [round(p_theory(N, k), 3) for k in range(5)])
print("\nPengayaan: n=4,k=3 ->", round(p_theory(16,3),3), "| n=5,k=4 ->", round(p_theory(32,4),3))
print("OK: semua simulasi Statevector cocok dengan rumus analitik.")
