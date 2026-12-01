"""Pustaka rangkaian Grover untuk Proyek F (EL4143). Konvensi modul: bitstring q0 di kiri.
Kerangka oracle/diffuser diadaptasi dari Modul Proyek UAS F (EL4143), Bagian 5.3."""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

# Kode rangkaian inti: (target, k)
CIRCUITS = {
    "G1": ("00", 1), "G2": ("01", 1), "G3": ("10", 1), "G4": ("11", 1),
    "G5": ("111", 1), "G6": ("111", 2), "G7": ("010", 1), "G8": ("010", 2),
}

# Pengayaan P2: pemindaian k=0..4 untuk N=8, target 111
P2 = {f"P2k{k}": ("111", k) for k in range(5)}

def controlled_z(qc, n):
    if n == 2:
        qc.cz(0, 1)
    elif n == 3:
        qc.ccz(0, 1, 2)
    else:  # n >= 4: H pada qubit terakhir, mcx, H lagi (Pengayaan P1)
        qc.h(n - 1); qc.mcx(list(range(n - 1)), n - 1); qc.h(n - 1)

def oracle(qc, target):
    zeros = [i for i, b in enumerate(target) if b == "0"]
    if zeros: qc.x(zeros)
    controlled_z(qc, len(target))
    if zeros: qc.x(zeros)

def diffuser(qc, n):
    qc.h(range(n)); qc.x(range(n))
    controlled_z(qc, n)
    qc.x(range(n)); qc.h(range(n))

def grover(target, k, measure=True):
    n = len(target)
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for _ in range(k):
        oracle(qc, target)
        diffuser(qc, n)
    if measure:
        qc.measure_all()
    return qc

def to_module(bitstring):
    """Qiskit little-endian (q_{n-1}..q0) -> konvensi modul (q0 di kiri)."""
    return bitstring.replace(" ", "")[::-1]

def counts_to_module(counts):
    out = {}
    for b, c in counts.items():
        m = to_module(b)
        out[m] = out.get(m, 0) + c
    return out

def ideal_probs(target, k):
    sv = Statevector.from_instruction(grover(target, k, measure=False))
    return {to_module(b): p for b, p in sv.probabilities_dict().items()}

def p_theory(N, k):
    th = np.arcsin(1 / np.sqrt(N))
    return float(np.sin((2 * k + 1) * th) ** 2)

def p_classical(N, k):
    return (k + 1) / N
