"""Checks every number claimed in the 'In real life' sections added to pages 16, 20, 22, 24, 25, 27 and 30.
Run: python algorithm-animations-check.py   (needs only NumPy)
Bit order: q0 is the LEFT label (most significant bit), as on the pages."""
import numpy as np, itertools as it
from math import gcd, asin, sqrt, pi
ok = 0; total = 0
def check(name, cond):
    global ok, total
    total += 1
    if cond: ok += 1
    else: print("FAIL:", name)

H1 = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
def Hn(n):
    M = np.eye(1)
    for _ in range(n): M = np.kron(M, H1)
    return M
def parity(v): return bin(v).count('1') & 1

# ---- page 16: Deutsch-Jozsa, 3 bits ----
fs = {'const0': lambda x: 0, 'const1': lambda x: 1, 'parity': lambda x: parity(x), 'bit0': lambda x: (x >> 2) & 1,
      'major': lambda x: int(bin(x).count('1') >= 2)}
H3 = Hn(3)
for name, f in fs.items():
    a = H3 @ (np.array([(-1) ** f(x) for x in range(8)]) / np.sqrt(8))
    p0 = a[0] ** 2
    ones = sum(f(x) for x in range(8))
    check("DJ %s P(000)" % name, abs(p0 - (1.0 if ones in (0, 8) else 0.0)) < 1e-9 if ones in (0, 4, 8) else True)
a = H3 @ (np.array([(-1) ** ((x >> 2) & (x >> 1) & 1) for x in range(8)]) / np.sqrt(8))
check("DJ AND (broken promise) P(000) = 0.25", abs(a[0] ** 2 - 0.25) < 1e-9)
check("DJ classical worst case 2^(n-1)+1 = 5 for n=3", 2 ** 2 + 1 == 5)

# ---- page 20: BV and Simon ----
H4 = Hn(4)
for s in range(16):
    a = H4 @ (np.array([(-1) ** parity(s & x) for x in range(16)]) / 4)
    check("BV s=%d" % s, abs(abs(a[s]) - 1) < 1e-9)
# Simon: toy Even-Mansour, n=3
P = [1, 0, 3, 4, 2, 6, 7, 5]; k1, k2 = 6, 3
E = [P[x ^ k1] ^ k2 for x in range(8)]
f = [E[x] ^ P[x] for x in range(8)]
check("Simon toy P is a permutation", sorted(P) == list(range(8)))
check("Simon toy f = [5,6,2,1,2,1,5,6]", f == [5, 6, 2, 1, 2, 1, 5, 6])
check("Simon toy f(x) = f(x^k1)", all(f[x] == f[x ^ k1] for x in range(8)))
check("Simon toy f exactly 2-to-1", all(f.count(v) == 2 for v in set(f)))
check("Simon toy E table", E == [4, 6, 1, 5, 0, 7, 2, 3])
# output distribution of first register after H, oracle, H
state = np.zeros((8, 8))
for x in range(8): state[x, f[x]] = 1 / sqrt(8)
state = H3 @ state
px = (state ** 2).sum(axis=1)
allowed = [y for y in range(8) if parity(y & k1) == 0]
check("Simon: only y with y.s=0 survive, 1/4 each", all(abs(px[y] - (0.25 if y in allowed else 0)) < 1e-9 for y in range(8)))
for s in (6, 5, 3, 7):
    piv = next(i for i in range(3) if (s >> (2 - i)) & 1)
    g = [x ^ (s if (x >> (2 - piv)) & 1 else 0) for x in range(8)]
    check("Simon plain s=%s collapses pairs" % bin(s), all(g[x] == g[x ^ s] for x in range(8)) and all(g.count(v) == 2 for v in set(g)))

# ---- page 22: QFT on 4 qubits equals the DFT; peaks spaced N/r ----
N = 16
F = np.array([[np.exp(2j * pi * j * k / N) for k in range(N)] for j in range(N)]) / 4
def cp(c, t, th, n):
    U = np.eye(2 ** n, dtype=complex)
    for b in range(2 ** n):
        if (b >> (n - 1 - c)) & 1 and (b >> (n - 1 - t)) & 1: U[b, b] = np.exp(1j * th)
    return U
def h_on(q, n):
    M = np.eye(1)
    for i in range(n): M = np.kron(M, H1 if i == q else np.eye(2))
    return M
def swap(a, b, n):
    U = np.zeros((2 ** n, 2 ** n))
    for s in range(2 ** n):
        bits = [(s >> (n - 1 - i)) & 1 for i in range(n)]
        bits[a], bits[b] = bits[b], bits[a]
        U[sum(v << (n - 1 - i) for i, v in enumerate(bits)), s] = 1
    return U
Q = np.eye(16, dtype=complex)
for j in range(4):
    Q = h_on(j, 4) @ Q
    for m in range(j + 1, 4): Q = cp(m, j, pi / 2 ** (m - j), 4) @ Q
Q = swap(1, 2, 4) @ (swap(0, 3, 4) @ Q)
check("QFT circuit (H + controlled phases + swaps) = DFT matrix", np.allclose(Q, F))
check("QFT gate count 4 H + 6 CP + 2 swaps", 4 + (4 * 3 // 2) + 2 == 12)
for r in (2, 4, 8):
    for sh in range(r):
        v = np.zeros(16); v[sh::r] = 1; v /= np.linalg.norm(v)
        out = Q @ v
        peaks = [k for k in range(16) if abs(out[k]) > 1e-9]
        check("QFT period %d shift %d peaks" % (r, sh), peaks == list(range(0, 16, 16 // r)))

# ---- page 24: phase estimation, t = 4 ----
def qpe_probs(phi, t=4):
    T = 2 ** t
    amp = np.array([np.exp(2j * pi * phi * y) for y in range(T)]) / sqrt(T)
    Fi = np.array([[np.exp(-2j * pi * j * k / T) for k in range(T)] for j in range(T)]) / sqrt(T)
    return np.abs(Fi @ amp) ** 2
for phi, y in ((5 / 16, 5), (1 / 8, 2), (11 / 16, 11)):
    p = qpe_probs(phi); check("QPE exact phi=%s" % phi, abs(p[y] - 1) < 1e-9)
p = qpe_probs(1 / 3); check("QPE 1/3: 68% on y=5", abs(p[5] - 0.6849) < 5e-4)
p = qpe_probs(0.4); check("QPE 0.4: peak y=6", np.argmax(p) == 6)

# ---- page 25: Grover on three jobs ----
sols = [x for x in range(8) if ((x >> 2) & 1) != ((x >> 1) & 1) and ((x >> 1) & 1) != (x & 1) and (x & 1) == 1]
check("Three jobs: only 101 works", sols == [5])
a = np.ones(8) / sqrt(8); res = []
for rnd in range(3):
    a[5] *= -1; a = 2 * a.mean() - a; res.append(a[5] ** 2)
check("Grover N=8: 78.1%, 94.5%, 33.0%", np.allclose(res, [0.78125, 0.9453, 0.3301], atol=6e-4))
th = asin(sqrt(1 / 8)); check("Grover best rounds for N=8 is 2", round(pi / (4 * th) - 0.5) == 2)
# oracle circuit from the page: 4 CNOT compute, CCZ mark, uncompute, on |A B C h1 h2>
def idx(A, B, C, h1, h2): return (((A * 2 + B) * 2 + C) * 2 + h1) * 2 + h2
def cnot(c, t, n=5):
    U = np.zeros((2 ** n, 2 ** n))
    for s in range(2 ** n):
        b = [(s >> (n - 1 - i)) & 1 for i in range(n)]
        if b[c]: b[t] ^= 1
        U[sum(v << (n - 1 - i) for i, v in enumerate(b)), s] = 1
    return U
comp = cnot(1, 3) @ cnot(0, 3) @ cnot(2, 4) @ cnot(1, 4)
ccz = np.eye(32)
for s in range(32):
    b = [(s >> (4 - i)) & 1 for i in range(5)]
    if b[3] and b[4] and b[2]: ccz[s, s] = -1
O = comp.T @ ccz @ comp
phase_ok = True
for x in range(8):
    A, B, C = (x >> 2) & 1, (x >> 1) & 1, x & 1
    s = idx(A, B, C, 0, 0)
    phase_ok &= abs(O[s, s] - (-1 if x == 5 else 1)) < 1e-9
check("Oracle circuit flips only |101> and restores the helpers", phase_ok)
# AES numbers
check("AES-128 Grover 2^64 vs classical 2^127 (rule: halve exponent)", 128 // 2 == 64)

# ---- page 27: Shor N = 15 ----
def order(a, N=15):
    r, v = 1, a % N
    while v != 1: v = v * a % N; r += 1
    return r
check("orders mod 15", {a: order(a) for a in (2, 4, 7, 8, 11, 13, 14)} == {2: 4, 4: 2, 7: 4, 8: 4, 11: 2, 13: 4, 14: 2})
check("7: 7^2 = 4 mod 15, gcd(3,15)=3, gcd(5,15)=5", pow(7, 2, 15) == 4 and gcd(3, 15) == 3 and gcd(5, 15) == 5)
check("14 is the unlucky case", pow(14, 1, 15) == 14 and order(14) == 2)
check("4: gcds give 3 and 5", gcd(4 - 1, 15) == 3 and gcd(4 + 1, 15) == 5)
for a in (2, 4, 7, 8, 11, 13, 14):
    r = order(a)
    # counting register after the work register is traced out
    probs = np.zeros(16)
    for w in set(pow(a, x, 15) for x in range(16)):
        v = np.array([1.0 if pow(a, x, 15) == w else 0.0 for x in range(16)])
        out = F.conj() @ (v / np.linalg.norm(v)) if False else np.conj(F) @ (v / np.linalg.norm(v))
        probs += np.abs(out) ** 2 * (v.sum() / 16)
    peaks = [k for k in range(16) if probs[k] > 1e-9]
    check("Shor a=%d peaks at multiples of 16/r" % a, peaks == list(range(0, 16, 16 // r)))

# ---- page 30: amplitude amplification ----
for p, k, want in ((1 / 16, 3, 0.9613), (1 / 100, 7, 0.9953), (1 / 4, 1, 1.0)):
    th = asin(sqrt(p)); check("AA p=%s k=%d" % (p, k), abs(np.sin((2 * k + 1) * th) ** 2 - want) < 5e-4)
    check("AA p=%s k is the best count" % p, round(pi / (4 * th) - 0.5) == k)
check("AA p=1/16 one round too many drops to 58%", abs(np.sin(9 * asin(sqrt(1 / 16))) ** 2 - 0.5817) < 5e-4)
check("AA p=1/100: 7 rounds = 15 uses of A", 2 * 7 + 1 == 15)

print("%d/%d checks passed" % (ok, total))
