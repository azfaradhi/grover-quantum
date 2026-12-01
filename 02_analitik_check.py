"""Verifikasi numerik butir Analitik A1 & A2 (bukan pengganti penurunan tulisan tangan)."""
import numpy as np
from qiskit.quantum_info import Operator
from qiskit import QuantumCircuit
from grover_lib import oracle, diffuser, to_module

def idx(target):  # indeks basis Qiskit untuk bitstring modul (q0 kiri)
    return int(target[::-1], 2)

def proj(target):
    n = len(target); v = np.zeros(2**n); v[idx(target)] = 1
    return np.outer(v, v)

np.set_printoptions(precision=3, suppress=True, linewidth=120)
# A1: N=4, target 11
n = 2; N = 4
s = np.ones(N) / 2
R1 = np.eye(N) - 2 * proj("11")
R2 = 2 * np.outer(s, s) - np.eye(N)
print("R1 =\n", R1, "\nR2 =\n", R2, "\nR2 R1 =\n", R2 @ R1)
psi = R2 @ R1 @ s
print("R2 R1 |s> =", psi, "(basis 00,10,01,11 urutan Qiskit; target 11 = indeks 3)")

# A2: oracle rangkaian == R1 (hingga fase global; di sini persis)
for t in ["01", "10", "00", "010", "111", "11"]:
    qc = QuantumCircuit(len(t)); oracle(qc, t)
    U = Operator(qc).data
    R = np.eye(2**len(t)) - 2 * proj(t)
    print(f"oracle target {t}: cocok R1 = {np.allclose(U, R)}")

# Diffuser = -R2
for n in (2, 3):
    qc = QuantumCircuit(n); diffuser(qc, n)
    U = Operator(qc).data; N = 2**n; s = np.ones(N)/np.sqrt(N)
    R2 = 2*np.outer(s, s) - np.eye(N)
    print(f"diffuser n={n}: = -R2 ? {np.allclose(U, -R2)}")
