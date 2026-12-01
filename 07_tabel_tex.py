"""Hasilkan tabel LaTeX untuk laporan langsung dari data/ (tanpa angka yang diketik manual).
Pemakaian: python 07_tabel_tex.py data  -> docs/sections/gen_*.tex"""
import sys, json, glob, csv, os, numpy as np
from grover_lib import CIRCUITS, P2, ideal_probs, p_classical

D = sys.argv[1] if len(sys.argv) > 1 else "data"
OUT = "docs/sections"; os.makedirs(OUT, exist_ok=True)
def f(x, d=3): return f"{x:.{d}f}".replace(".", ",")
def w(name, s): open(f"{OUT}/gen_{name}.tex", "w", encoding="utf-8").write(s)
def load(pat): return [json.load(open(p)) for p in sorted(glob.glob(f"{D}/{pat}"))]
reps = load("rep[0-9].json"); p2 = load("p2rep[0-9].json"); R = len(reps)
shots = reps[0]["shots"]
def tvd(p, q): return 0.5 * sum(abs(p.get(b, 0) - q.get(b, 0)) for b in set(p) | set(q))
def verdict(m, se, N, k):
    if m - (k + 1) / N > 2 * se: return "melampaui klasik"
    if m - 1 / N > 2 * se: return "di atas acak, belum melampaui klasik"
    if 1 / N - m > 2 * se: return "lebih buruk dari acak"
    return "tidak beda dari acak"

# ---- tabel ringkasan G1-G8 ----
rows, perrep = [], []
for c, (t, k) in CIRCUITS.items():
    N = 2 ** len(t); n = len(t); ds = []; P = []
    for r in reps:
        cnt = r["counts_modul_q0_kiri"][c]; tot = sum(cnt.values()); ds.append({b: v / tot for b, v in cnt.items()}); P.append(cnt.get(t, 0) / tot)
    md = {b: np.mean([d.get(b, 0) for d in ds]) for b in [format(i, f"0{n}b") for i in range(N)]}
    m, sd = np.mean(P), np.std(P, ddof=1); se = sd / np.sqrt(R); ideal = ideal_probs(t, k)
    rows.append((c, N, t, k, ideal[t], m, sd, se, np.sqrt(m * (1 - m) / shots), tvd(md, ideal), 1 / N, p_classical(N, k), verdict(m, se, N, k)))
    perrep.append((c, P))
s = "\\begin{table}[H]\n\\centering\n\\caption{Peluang sukses per rangkaian (rata-rata 5 repetisi, %d shot). SE $=SD/\\sqrt{5}$; $\\sigma_{\\text{shot}}=\\sqrt{P(1-P)/N_{\\text{shot}}}$; TVD terhadap simulasi ideal.}\n\\label{tab:ringkasan}\n\\footnotesize\n\\begin{tabular}{@{}lcclcccccccl@{}}\n\\toprule\n" % shots
s += "Kode & $N$ & Target & $k$ & Ideal & $\\bar P$ & SD & SE & $\\sigma_{\\text{shot}}$ & TVD & Acak / Klasik & Kesimpulan \\\\\n\\midrule\n"
for r in rows:
    s += f"{r[0]} & {r[1]} & {r[2]} & {r[3]} & {f(r[4])} & {f(r[5])} & {f(r[6])} & {f(r[7])} & {f(r[8])} & {f(r[9])} & {f(r[10])} / {f(r[11])} & {r[12]} \\\\\n"
s += "\\bottomrule\n\\end{tabular}\n\\end{table}\n"
w("ringkasan", s)

# ---- tabel per repetisi ----
s = "\\begin{table}[H]\n\\centering\n\\caption{$P_{\\text{sukses}}$ tiap repetisi (waktu kirim sesuai log).}\n\\label{tab:perrep}\n\\footnotesize\n\\begin{tabular}{@{}l" + "c" * R + "@{}}\n\\toprule\n"
s += "Kode & " + " & ".join(f"Rep {i+1}" for i in range(R)) + " \\\\\n\\midrule\n"
for c, P in perrep: s += f"{c} & " + " & ".join(f(x) for x in P) + " \\\\\n"
s += "\\midrule\nWaktu kirim & " + " & ".join(r["waktu_kirim"][11:16] for r in reps) + " \\\\\n\\bottomrule\n\\end{tabular}\n\\end{table}\n"
w("perrep", s)

# ---- tabel transpilasi (rep 1) ----
s = "\\begin{table}[H]\n\\centering\n\\caption{Hasil transpilasi (repetisi 1, backend %s): jumlah gerbang CZ, kedalaman, dan qubit fisik.}\n\\label{tab:transpilasi}\n\\footnotesize\n\\begin{tabular}{@{}lcccl@{}}\n\\toprule\nKode & CZ & Kedalaman & Gerbang 1-qubit (rz+sx+x) & Qubit fisik \\\\\n\\midrule\n" % reps[0]["backend"].replace("_", "\\_")
for c in CIRCUITS:
    v = reps[0]["transpiled"][c]; o = v["ops"]; one = sum(o.get(g, 0) for g in ("rz", "sx", "x"))
    s += f"{c} & {o.get('cz', 0)} & {v['depth']} & {one} & {', '.join(map(str, v['layout']))} \\\\\n"
s += "\\bottomrule\n\\end{tabular}\n\\end{table}\n"
w("transpilasi", s)

# ---- tabel P2 ----
s = "\\begin{table}[H]\n\\centering\n\\caption{Pengayaan P2: pemindaian $k$ ($N=8$, target 111, %d repetisi $\\times$ %d shot).}\n\\label{tab:p2}\n\\footnotesize\n\\begin{tabular}{@{}cccccccl@{}}\n\\toprule\n$k$ & CZ (rep 2--5) & Ideal & $\\bar P$ & SD & SE & Acak / Klasik & Kesimpulan \\\\\n\\midrule\n" % (len(p2), p2[0]["shots"])
for c, (t, k) in P2.items():
    P = [r["counts_modul_q0_kiri"][c].get(t, 0) / sum(r["counts_modul_q0_kiri"][c].values()) for r in p2]
    m, sd = np.mean(P), np.std(P, ddof=1); se = sd / np.sqrt(len(P)); cz = p2[-1]["transpiled"][c]["ops"].get("cz", 0)
    s += f"{k} & {cz} & {f(ideal_probs(t,k)[t])} & {f(m)} & {f(sd)} & {f(se)} & {f(1/8)} / {f(min(p_classical(8,k),1))} & {verdict(m, se, 8, k)} \\\\\n"
s += "\\bottomrule\n\\end{tabular}\n\\end{table}\n"
w("p2", s)

# ---- tabel kalibrasi qubit terpakai (rep 1) ----
cal = json.load(open(f"{D}/rep1_kalibrasi.json"))
def q(i, n): return next((x["value"] for x in cal["qubits"][i] if x["name"] == n), float("nan"))
s = "\\begin{table}[H]\n\\centering\n\\caption{Kalibrasi qubit yang dipakai (snapshot terakhir diperbarui %s). RO = galat pembacaan; $P(0|1)$ dan $P(1|0)$ = peluang salah baca.}\n\\label{tab:kalibrasi}\n\\footnotesize\n\\begin{tabular}{@{}lccccc@{}}\n\\toprule\nQubit & $T_1$ ($\\mu$s) & $T_2$ ($\\mu$s) & RO (\\%%) & $P(0|1)$ (\\%%) & $P(1|0)$ (\\%%) \\\\\n\\midrule\n" % cal["last_update_date"][:16]
for i in (0, 1, 69, 70, 71, 141, 142, 143):
    s += f"{i} & {f(q(i,'T1'),0)} & {f(q(i,'T2'),0)} & {f(q(i,'readout_error')*100,2)} & {f(q(i,'prob_meas0_prep1')*100,2)} & {f(q(i,'prob_meas1_prep0')*100,2)} \\\\\n"
g2 = {}
for g in cal["gates"]:
    if len(g["qubits"]) == 2:
        e = [p["value"] for p in g["parameters"] if p["name"] == "gate_error"]
        if e: g2[tuple(g["qubits"])] = e[0]
s += "\\midrule\n\\multicolumn{6}{@{}l@{}}{Galat CZ: " + "; ".join(f"({a},{b}) {f(g2[(a,b)]*100,2)}\\%" for a, b in [(0, 1), (69, 70), (70, 71), (141, 142), (142, 143)]) + ". Median seluruh chip: " + f(np.median(list(g2.values()))*100, 2) + "\\%.} \\\\\n\\bottomrule\n\\end{tabular}\n\\end{table}\n"
w("kalibrasi", s)

# ---- log eksekusi ----
s = "\\begin{table}[H]\n\\centering\n\\caption{Log eksekusi (\\texttt{data/log\\_eksekusi.csv}).}\n\\label{tab:log}\n\\scriptsize\n\\begin{tabular}{@{}llcccl@{}}\n\\toprule\nWaktu kirim & Job ID & Backend & Shot & Usage (s) & Tag \\\\\n\\midrule\n"
for row in csv.reader(open(f"{D}/log_eksekusi.csv")):
    wk, jid, be, circs, sh, us, tag = row
    s += f"{wk.replace('T', ' ')} & \\texttt{{{jid}}} & {be.replace('_', chr(92)+'_')} & {sh} & {us} & {tag} \\\\\n"
s += "\\bottomrule\n\\end{tabular}\n\\end{table}\n"
w("log", s)

# ---- counts mentah (lampiran) ----
s = ""
for r in reps:
    s += f"\\paragraph{{{r['tag']} ({r['job_id']}).}} \\scriptsize\n"
    for c in CIRCUITS:
        cnt = r["counts_modul_q0_kiri"][c]
        s += f"\\texttt{{{c}}}: " + ", ".join(f"{b}:{v}" for b, v in sorted(cnt.items())) + "\\\\\n"
    s += "\\normalsize\n"
w("counts", s)
print("tabel ditulis ke", OUT)

# ---- model depolarisasi global: P = lam*P_ideal + (1-lam)/N ; lam = A (1-eps)^nCZ ----
def lam_of(P, ideal, N): return (P - 1 / N) / (ideal - 1 / N)
mrows = []
for c in ("G5", "G6", "G7", "G8"):
    t, k = CIRCUITS[c]; P = np.mean([r["counts_modul_q0_kiri"][c].get(t, 0) / shots for r in reps])
    cz = reps[0]["transpiled"][c]["ops"].get("cz", 0); i = ideal_probs(t, k)[t]; mrows.append((f"{c} (rep 1--5)", cz, i, P, lam_of(P, i, 8)))
ns, ls = [], []
for c, (t, k) in P2.items():
    if k == 0: continue
    sub = p2[1:]                                   # rep 2-5: transpilasi seragam (layout terkunci)
    P = np.mean([r["counts_modul_q0_kiri"][c].get(t, 0) / r["shots"] for r in sub]); cz = sub[0]["transpiled"][c]["ops"].get("cz", 0)
    i = ideal_probs(t, k)[t]; l = lam_of(P, i, 8); ns.append(cz); ls.append(l); mrows.append((f"P2, $k={k}$ (rep 2--5)", cz, i, P, l))
b, a = np.polyfit(ns, np.log(ls), 1); eps = 1 - np.exp(b); A = np.exp(a)
BS = chr(92)  # backslash
EOL = " " + BS + BS + "\n"
hdr = [r"\begin{table}[H]", r"\centering",
       r"\caption{Faktor reduksi $\lambda=(P-1/N)/(P_{\text{ideal}}-1/N)$ terhadap jumlah CZ. Regresi $\ln\lambda$ terhadap $n_{CZ}$ pada P2 ($k=1$--$4$, rep 2--5): $\epsilon_{\text{eff}}=" + f(eps * 100, 2) + r"\%$ per CZ, $A=" + f(A) + "$.}",
       r"\label{tab:model}", r"\footnotesize", r"\begin{tabular}{@{}lcccc@{}}", r"\toprule"]
s = "\n".join(hdr) + "\n" + r"Sumber & CZ & $P_{\text{ideal}}$ & $\bar P$ & $\lambda$" + EOL + r"\midrule" + "\n"
for name, cz, i, P, l in mrows: s += f"{name} & {cz} & {f(i)} & {f(P)} & {f(l)}" + EOL
s += "\n".join([r"\bottomrule", r"\end{tabular}", r"\end{table}"]) + "\n"
w("model", s)

# ---- G5 vs P2 k=1 (rangkaian logis sama) menurut waktu ----
ev = [(r["waktu_kirim"], r["counts_modul_q0_kiri"]["G5"].get("111", 0) / r["shots"], r["transpiled"]["G5"]["ops"].get("cz", 0), "G5") for r in reps]
ev += [(r["waktu_kirim"], r["counts_modul_q0_kiri"]["P2k1"].get("111", 0) / r["shots"], r["transpiled"]["P2k1"]["ops"].get("cz", 0), "P2 $k=1$") for r in p2]
ev.sort()
hdr = [r"\begin{table}[H]", r"\centering",
       r"\caption{Rangkaian logis yang sama (111, $k=1$) menurut urutan waktu kirim: G5 dan P2 $k=1$.}",
       r"\label{tab:waktu}", r"\footnotesize", r"\begin{tabular}{@{}llcc@{}}", r"\toprule"]
s = "\n".join(hdr) + "\n" + r"Waktu kirim & Rangkaian & CZ & $P(111)$" + EOL + r"\midrule" + "\n"
for t, P, cz, n in ev: s += f"{t[11:]} & {n} & {cz} & {f(P)}" + EOL
s += "\n".join([r"\bottomrule", r"\end{tabular}", r"\end{table}"]) + "\n"
w("waktu", s)
print("model dan waktu ditulis; eps_eff=%.4f A=%.3f" % (eps, A))
