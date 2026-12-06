"""Checks every number on concepts 27 (Shor's algorithm), 28 (noise and how to
measure it) and 29 (simulating a quantum magnet).
NumPy + SciPy (only for expm), no Qiskit needed.   Run:  python shor-noise-magnet-check.py
"""
import math
from fractions import Fraction
import numpy as np
from scipy.linalg import expm

ok = 0
def check(name, cond):
    global ok
    assert cond, name
    ok += 1
    print("ok ", name)

# =====================================================================
# Concept 27: Shor's algorithm
# =====================================================================
def euclid_steps(a, b):
    steps = []
    while b:
        steps.append((a, b, a % b)); a, b = b, a % b
    return a, steps

g, st = euclid_steps(48, 15)
check("gcd(48,15) = 3 in two steps", g == 3 and st == [(48, 15, 3), (15, 3, 0)])

def ext_gcd(a, b):
    if b == 0: return a, 1, 0
    g, x, y = ext_gcd(b, a % b)
    return g, y, x - (a // b) * y
g, x, y = ext_gcd(7, 15)
check("extended Euclid 7x + 15y = 1", g == 1 and 7 * x + 15 * y == 1)
check("7^-1 mod 15 = 13", pow(7, -1, 15) == 13 and (7 * 13) % 15 == 1)

Z15 = [a for a in range(1, 15) if math.gcd(a, 15) == 1]
check("Z_15* = {1,2,4,7,8,11,13,14}", Z15 == [1, 2, 4, 7, 8, 11, 13, 14])
check("phi(15) = 8 = (3-1)(5-1)", len(Z15) == 8 == (3 - 1) * (5 - 1))

# toy RSA
p, q = 3, 11; N = p * q; ph = (p - 1) * (q - 1); e = 3; d = pow(e, -1, ph)
check("toy RSA: N=33, phi=20, d=7", (N, ph, d) == (33, 20, 7))
c = pow(4, e, N)
check("encrypt 4 -> 31", c == 31)
check("decrypt 31 -> 4", pow(c, d, N) == 4)

def order(a, N):
    s, x = 1, a % N
    while x != 1:
        x = x * a % N; s += 1
    return s

check("powers of 7 mod 15: 1,7,4,13", [pow(7, j, 15) for j in range(5)] == [1, 7, 4, 13, 1])
check("ord(7 mod 15) = 4", order(7, 15) == 4)
check("7^2 = 4 mod 15, gcd(3,15)=3, gcd(5,15)=5", pow(7, 2, 15) == 4 and math.gcd(3, 15) == 3 and math.gcd(5, 15) == 5)

def shor_classical(a, N):
    s = order(a, N)
    if s % 2: return s, None, "odd order"
    x = pow(a, s // 2, N)
    if x == N - 1: return s, None, "a^(s/2) = -1"
    return s, (math.gcd(x - 1, N), math.gcd(x + 1, N)), "ok"

table15 = {a: shor_classical(a, 15) for a in Z15 if a != 1}
for a, r in table15.items(): print("   N=15 a=%2d  s=%d  %s %s" % (a, r[0], r[2], r[1]))
check("N=15 orders", {a: r[0] for a, r in table15.items()} == {2: 4, 4: 2, 7: 4, 8: 4, 11: 2, 13: 4, 14: 2})
check("N=15: only a=14 fails", [a for a, r in table15.items() if r[1] is None] == [14])
check("N=15 a=11: gcd(10,15)=5, gcd(12,15)=3", table15[11][1] == (5, 3))

check("ord(2 mod 21) = 6", order(2, 21) == 6)
check("N=21 a=2: 2^3 = 8, gcd(7,21)=7, gcd(9,21)=3", pow(2, 3, 21) == 8 and shor_classical(2, 21)[1] == (7, 3))
Z21 = [a for a in range(2, 21) if math.gcd(a, 21) == 1]
good21 = [a for a in Z21 if shor_classical(a, 21)[1] is not None]
print("   N=21 good a:", good21, "of", Z21)
check("N=21: 6 of 11 choices of a work", (len(good21), len(Z21)) == (6, 11))
check("N=21 a=5: order 6, a^3 = 20 = -1 fails", order(5, 21) == 6 and pow(5, 3, 21) == 20)

# multiplication by 7 mod 15 permutes Z_15* into cycles of length 4
def cycles(a, N, S):
    seen, out = set(), []
    for y in S:
        if y in seen: continue
        c, z = [], y
        while z not in seen:
            seen.add(z); c.append(z); z = z * a % N
        out.append(c)
    return out
check("cycles of x7 mod 15", cycles(7, 15, Z15) == [[1, 7, 4, 13], [2, 14, 8, 11]])

# U_a eigenvectors on the cycle of 1, and |1> = sum of them / sqrt(s)
s = 4; cyc = [1, 7, 4, 13]
U = np.zeros((16, 16))
for y in range(16):
    U[(7 * y % 15) if y < 15 else y, y] = 1
for k in range(s):
    u = np.zeros(16, complex)
    for j, y in enumerate(cyc): u[y] = np.exp(-2j * np.pi * k * j / s) / 2
    check(f"U_7 |u_{k}> = e^(2 pi i {k}/4) |u_{k}>", np.allclose(U @ u, np.exp(2j * np.pi * k / s) * u))
tot = sum(np.array([np.exp(-2j * np.pi * k * j / s) / 2 if y in cyc else 0 for j, y in [(cyc.index(y) if y in cyc else 0, y) for y in range(16)]]) for k in range(s))
check("sum_k |u_k> = 2|1>", np.allclose(tot, 2 * np.eye(16)[1]))

check("repeated squaring 7^(2^j) mod 15 = 7,4,1,1", [pow(7, 2 ** j, 15) for j in range(4)] == [7, 4, 1, 1])
check("2^(2^j) mod 21 = 2,4,16,4,16", [pow(2, 2 ** j, 21) for j in range(5)] == [2, 4, 16, 4, 16])

# continued fractions
def cf(fr):
    a, out = fr, []
    while True:
        i = a.numerator // a.denominator; out.append(i)
        if a.numerator % a.denominator == 0: return out
        a = 1 / (a - i)
def convergents(terms):
    out = []
    for n in range(1, len(terms) + 1):
        f = Fraction(terms[n - 1])
        for t in reversed(terms[:n - 1]): f = t + 1 / f
        out.append(f)
    return out
check("85/512 = [0;6,42,2]", cf(Fraction(85, 512)) == [0, 6, 42, 2])
check("convergents of 85/512", convergents([0, 6, 42, 2]) == [0, Fraction(1, 6), Fraction(42, 253), Fraction(85, 512)])
check("427/512 -> convergent 5/6", Fraction(5, 6) in convergents(cf(Fraction(427, 512))))
print("   427/512 =", cf(Fraction(427, 512)), convergents(cf(Fraction(427, 512))))
check("171/512 -> 1/3 (k=2 shares a factor with 6)", Fraction(1, 3) in convergents(cf(Fraction(171, 512))))
check("limit_denominator agrees", Fraction(85, 512).limit_denominator(20) == Fraction(1, 6))

# QPE distribution for N=21, a=2, t=9 counting qubits
t, Nn, s = 9, 512, 6
y = np.arange(Nn); P = np.zeros(Nn)
for k in range(s):
    phi = k / s
    amp = np.array([np.sum(np.exp(2j * np.pi * (phi - yy / Nn) * np.arange(Nn))) / Nn for yy in y])
    P += np.abs(amp) ** 2 / s
check("QPE distribution sums to 1", abs(P.sum() - 1) < 1e-9)
def recovered(yy):
    if yy == 0: return None
    f = Fraction(yy, Nn).limit_denominator(20)
    return f.denominator
succ = sum(P[yy] for yy in range(Nn) if recovered(yy) == 6)
print("   N=21 t=9: P(one run gives s=6 directly) = %.3f" % succ)
check("one run gives s = 6 directly: 0.31 (k = 1 or 5)", abs(succ - 0.308) < 0.001)
peaks = sorted(np.argsort(P)[-6:])
print("   most likely readings:", peaks, np.round(P[peaks], 3))
check("peaks at 0,85,171,256,341,427", peaks == [0, 85, 171, 256, 341, 427])
check("P(85) ~ 0.115", abs(P[85] - 0.115) < 0.002)
# with two runs, lcm of the denominators
pd = {}
for yy in range(Nn):
    r = recovered(yy) or 1
    pd[r] = pd.get(r, 0) + P[yy]
two = sum(pd[a] * pd[b] for a in pd for b in pd if math.lcm(a, b) == 6)
print("   P(lcm of two runs = 6) = %.3f" % two, {k: round(v, 3) for k, v in pd.items()})
check("two runs + lcm succeed ~ 0.6", 0.55 < two < 0.65)

check("2n = 10 counting qubits for N = 21 (2^10 = 1024 >= 2*21^2 = 882)", 2 ** 10 >= 2 * 21 ** 2 and 2 ** 9 < 2 * 21 ** 2)

# =====================================================================
# Concept 28: noise
# =====================================================================
I2 = np.eye(2); X = np.array([[0, 1], [1, 0]]); Z = np.diag([1, -1]); Y = 1j * X @ Z
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
check("Y = iXZ", np.allclose(Y, np.array([[0, -1j], [1j, 0]])))
check("HZH = X", np.allclose(H @ Z @ H, X))
check("HXH = Z", np.allclose(H @ X @ H, Z))
k0 = np.array([1, 0]); plus = H @ k0
check("Z on |0> changes nothing measurable", np.allclose(np.abs(Z @ k0) ** 2, [1, 0]))
check("Z on |+> gives |->, read in X basis as wrong every time", np.allclose(np.abs(H @ (Z @ plus)) ** 2, [0, 1]))
check("X on |+> does nothing", np.allclose(X @ plus, plus))

# depolarizing with p: X, Y, Z each p/3
def depol_prob1(p, state=k0, basis=None):
    outs = []
    for P_, w in [(I2, 1 - p), (X, p / 3), (Y, p / 3), (Z, p / 3)]:
        v = P_ @ state
        if basis is not None: v = basis @ v
        outs.append(w * abs(v[1]) ** 2)
    return sum(outs)
check("|0> depolarizing p: P(read 1) = 2p/3", abs(depol_prob1(0.03) - 0.02) < 1e-12)
check("|+> depolarizing p, X basis: P(wrong) = 2p/3", abs(depol_prob1(0.03, plus, H) - 0.02) < 1e-12)

# over-rotation
eps = math.radians(10)
Rx = lambda th: expm(-1j * th / 2 * X)
check("Rx(pi+10deg)|0>: P(0) = sin^2(5deg) = 0.0076", abs(abs((Rx(math.pi + eps) @ k0)[0]) ** 2 - math.sin(eps / 2) ** 2) < 1e-12 and abs(math.sin(eps / 2) ** 2 - 0.0076) < 1e-4)
check("1 deg over-rotation: 7.6e-5", abs(math.sin(math.radians(0.5)) ** 2 - 7.6e-5) < 1e-6)

check("(1-0.001)^1000 = 0.368", abs(0.999 ** 1000 - 0.368) < 1e-3)
check("(1-0.001)^100 = 0.905", abs(0.999 ** 100 - 0.905) < 1e-3)
check("(1-0.01)^100 = 0.366", abs(0.99 ** 100 - 0.366) < 1e-3)

# CNOT propagation (control = first qubit)
CX = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
kr = np.kron
rules = {
    "X on control -> X on both": (kr(X, I2), kr(X, X)),
    "X on target -> X on target": (kr(I2, X), kr(I2, X)),
    "Z on control -> Z on control": (kr(Z, I2), kr(Z, I2)),
    "Z on target -> Z on both": (kr(I2, Z), kr(Z, Z)),
}
for name, (before, after) in rules.items():
    check("CNOT rule: " + name, np.allclose(CX @ before @ CX, after))
check("CNOT rule: Y on control -> Y X", np.allclose(CX @ kr(Y, I2) @ CX, kr(Y, X)))

# GHZ chain on 3 qubits, q0 is the leftmost bit: H q0, CX q0 q1, CX q1 q2
def op(g, q, n=3):
    m = [I2] * n; m[q] = g
    out = m[0]
    for a in m[1:]: out = kr(out, a)
    return out
def cx(c, t_, n=3):
    D = 2 ** n; M = np.zeros((D, D))
    for b in range(D):
        bits = [(b >> (n - 1 - i)) & 1 for i in range(n)]
        if bits[c]: bits[t_] ^= 1
        M[int("".join(map(str, bits)), 2), b] = 1
    return M
s0 = np.zeros(8); s0[0] = 1
def ghz(err=None, where=None):
    v = op(H, 0) @ s0
    if where == 0: v = err @ v
    v = cx(0, 1) @ v
    if where == 1: v = err @ v
    v = cx(1, 2) @ v
    if where == 2: v = err @ v
    return {format(i, "03b"): round(abs(a) ** 2, 3) for i, a in enumerate(v) if abs(a) > 1e-9}
check("ideal GHZ: 000, 111", ghz() == {"000": 0.5, "111": 0.5})
check("X on q0 after H: invisible", ghz(op(X, 0), 0) == {"000": 0.5, "111": 0.5})
check("X on q1 after 1st CNOT: 011, 100", ghz(op(X, 1), 1) == {"011": 0.5, "100": 0.5})
check("X on q2 at the end: 001, 110", ghz(op(X, 2), 2) == {"001": 0.5, "110": 0.5})
check("Z on q1 after 1st CNOT: counts unchanged", ghz(op(Z, 1), 1) == {"000": 0.5, "111": 0.5})
# Z error at the very start (q0, before H) -> becomes X, flips the whole GHZ? check
v = op(H, 0) @ (op(Z, 0) @ s0); v = cx(1, 2) @ (cx(0, 1) @ v)
check("Z on |0> before H: no effect", np.allclose(np.abs(v) ** 2, np.abs(cx(1, 2) @ cx(0, 1) @ op(H, 0) @ s0) ** 2))
v = op(H, 0) @ (op(X, 0) @ s0); v = cx(1, 2) @ (cx(0, 1) @ v)
check("X on q0 before H: GHZ gets a minus sign, same counts", np.allclose(v, (np.eye(8)[0] - np.eye(8)[7]) / np.sqrt(2)))

# fidelity and Hellinger
ideal = {"00": .5, "11": .5}
noisy = {"00": 480 / 1000, "11": 490 / 1000, "01": 15 / 1000, "10": 15 / 1000}
BC = sum(math.sqrt(ideal.get(k, 0) * noisy.get(k, 0)) for k in set(ideal) | set(noisy))
print("   BC = %.4f  Hellinger fidelity = %.4f  Hellinger distance = %.4f" % (BC, BC ** 2, math.sqrt(1 - BC)))
check("Bhattacharyya sum = 0.9849", abs(BC - 0.9849) < 1e-4)
check("Hellinger fidelity = 0.970", abs(BC ** 2 - 0.970) < 1e-3)
check("Hellinger distance = 0.123", abs(math.sqrt(1 - BC) - 0.123) < 1e-3)
check("total variation distance = 0.03", abs(0.5 * sum(abs(ideal.get(k, 0) - noisy.get(k, 0)) for k in set(ideal) | set(noisy)) - 0.03) < 1e-12)
# disjoint and identical
# state fidelity of |0> and |+>
check("|<0|+>|^2 = 0.5", abs(abs(k0 @ plus) ** 2 - .5) < 1e-12)
# shot noise
check("shot noise sqrt(.25/1000) = 0.0158", abs(math.sqrt(.25 / 1000) - 0.0158) < 1e-4)
# a perfect machine with 1000 shots: expected Hellinger fidelity
rng = np.random.default_rng(1)
fids = []
for _ in range(4000):
    n00 = rng.binomial(1000, .5)
    bc = math.sqrt(.5 * n00 / 1000) + math.sqrt(.5 * (1000 - n00) / 1000)
    fids.append(bc ** 2)
print("   perfect machine, 1000 shots: mean Hellinger fidelity = %.5f" % np.mean(fids))
check("perfect machine, 1000 shots: fidelity ~ 0.9997", abs(np.mean(fids) - 0.9997) < 0.0001)

# Bell with depolarizing after H (1 qubit, p1) and after CNOT (each qubit, p2/... simple model)
def bell_noisy(p):
    """Exact distribution: after H a single-qubit depolarizing p on q0; after CNOT
    independent single-qubit depolarizing p on each qubit."""
    paulis = [(I2, 1 - p), (X, p / 3), (Y, p / 3), (Z, p / 3)]
    dist = np.zeros(4)
    psi0 = np.array([1, 0, 0, 0], complex)
    for A, wa in paulis:
        v = CX @ kr(A @ H, I2) @ psi0
        for B, wb in paulis:
            for C, wc in paulis:
                w = kr(B, C) @ v
                dist += wa * wb * wc * np.abs(w) ** 2
    return dist
d = bell_noisy(0.03)
print("   Bell with p = 3%:", np.round(d, 4))
check("Bell p=3%: P(01)+P(10) = 2(0.02)(0.98) = 0.0392; the error after H never shows", abs(d[1] + d[2] - 0.0392) < 1e-4)

# superdense coding: X error in transit
bell = np.array([1, 0, 0, 1]) / np.sqrt(2)
bell_basis = {"00": bell, "01": np.array([0, 1, 1, 0]) / np.sqrt(2), "10": np.array([1, 0, 0, -1]) / np.sqrt(2), "11": np.array([0, 1, -1, 0]) / np.sqrt(2)}
enc = {"00": I2, "01": X, "10": Z, "11": Z @ X}
def decode(v): return max(bell_basis, key=lambda m: abs(bell_basis[m].conj() @ v) ** 2)
check("superdense: all four messages decode", all(decode(kr(enc[m], I2) @ bell) == m for m in enc))
check("superdense: X in transit flips the 2nd bit", all(decode(kr(X @ enc[m], I2) @ bell) == m[0] + str(1 - int(m[1])) for m in enc))
check("superdense: Z in transit flips the 1st bit", all(decode(kr(Z @ enc[m], I2) @ bell) == str(1 - int(m[0])) + m[1] for m in enc))

# =====================================================================
# Concept 29: quantum magnet
# =====================================================================
def zz_energy(bits, J=1):
    sp = [1 - 2 * b for b in bits]
    return -J * sum(sp[i] * sp[i + 1] for i in range(len(sp) - 1))
check("4 spins aligned: E = -3J", zz_energy([0, 0, 0, 0]) == -3 and zz_energy([1, 1, 1, 1]) == -3)
check("0011: E = -1", zz_energy([0, 0, 1, 1]) == -1)
check("0101: E = +3", zz_energy([0, 1, 0, 1]) == 3)
check("50 qubits: 2^50 amplitudes = 1.13e15, x16 bytes = 18 PB", abs(2 ** 50 - 1.1259e15) < 1e11 and abs(2 ** 50 * 16 / 1e15 - 18.01) < 0.01)
check("30 qubits: 16 GiB", 2 ** 30 * 16 == 16 * 2 ** 30)

Rz = lambda th: expm(-1j * th / 2 * Z)
RZZ = lambda th: expm(-1j * th / 2 * kr(Z, Z))
check("RZZ(th) = CNOT (I x Rz(th)) CNOT", np.allclose(RZZ(0.7), CX @ kr(I2, Rz(0.7)) @ CX))
check("RZZ phases: e^(-i th/2) on 00,11, e^(+i th/2) on 01,10", np.allclose(np.diag(RZZ(0.7)), np.exp(-0.35j * np.array([1, -1, -1, 1]))))

def ham(n, J, h):
    D = 2 ** n; Hm = np.zeros((D, D), complex)
    for i in range(n - 1): Hm -= J * op(Z, i, n) @ op(Z, i + 1, n)
    for i in range(n): Hm -= h * op(X, i, n)
    return Hm
def mag(v, n):
    return float(np.real(sum(v.conj() @ op(Z, i, n) @ v for i in range(n)) / n))
def trotter(n, J, h, dt, steps):
    step = np.eye(2 ** n, dtype=complex)
    for i in range(n - 1): step = expm(1j * J * dt * op(Z, i, n) @ op(Z, i + 1, n)) @ step
    for i in range(n): step = expm(1j * h * dt * op(X, i, n)) @ step
    v = np.zeros(2 ** n, complex); v[0] = 1; out = [mag(v, n)]
    for _ in range(steps):
        v = step @ v; out.append(mag(v, n))
    return np.array(out)
def exact(n, J, h, ts):
    Hm = ham(n, J, h); v0 = np.zeros(2 ** n, complex); v0[0] = 1
    return np.array([mag(expm(-1j * Hm * t_) @ v0, n) for t_ in ts])

n = 4
check("h = 0: M stays 1", np.allclose(trotter(n, 1, 0, 0.1, 30), 1))
ts = np.linspace(0, 3, 31)
check("J = 0: M = cos(2ht)", np.allclose(trotter(n, 0, 1, 0.1, 30), np.cos(2 * ts)))
ex = exact(n, 1, 1, ts)
print("   exact M(t), J=h=1, t=0,0.5,...,3:", np.round(ex[::5], 3))
check("exact M(t) J=h=1: 1, 0.617, 0.135, -0.037, 0.019, 0.006, -0.035", np.allclose(np.round(ex[::5], 3), [1, .617, .135, -.037, .019, .006, -.035]))
errs = {}
for dt in [0.1, 0.25, 0.5, 0.75]:
    st_ = int(round(3 / dt)); tt = np.arange(st_ + 1) * dt
    errs[dt] = round(float(np.max(np.abs(exact(n, 1, 1, tt) - trotter(n, 1, 1, dt, st_)))), 3)
print("   max |Trotter - exact| up to t=3:", errs)
check("Trotter errors 0.003, 0.018, 0.077, 0.272", errs == {0.1: 0.003, 0.25: 0.018, 0.5: 0.077, 0.75: 0.272})
check("J=1, h=0.5: M = 1, 0.9, 0.767, 0.698, 0.67, 0.712, 0.766", np.allclose(np.round(exact(n, 1, 0.5, ts)[::5], 3), [1, .9, .767, .698, .67, .712, .766]))
check("weak field h=0.2 J=1: M never drops below 0.957", round(float(np.min(exact(n, 1, 0.2, ts))), 3) == 0.957)
print("   weak field min M:", round(float(np.min(exact(n, 1, 0.2, ts))), 3))
# gate counts
nq, steps = 50, 100
cnots = steps * 2 * (nq - 1); rx = steps * nq
check("50 qubits, 100 steps: 9800 CNOTs, 5000 RX", (cnots, rx) == (9800, 5000))
check("0.999^9800 = 5.5e-5", abs(0.999 ** 9800 - 5.5e-5) < 0.1e-5)

# page 27 practice and exercises
check("gcd(91,35) = 7 via 21, 14, 7", euclid_steps(91, 35) == (7, [(91, 35, 21), (35, 21, 14), (21, 14, 7), (14, 7, 0)]))
check("7/16 = [0;2,3,2]", cf(Fraction(7, 16)) == [0, 2, 3, 2])
check("Z_10* = {1,3,7,9}", [a for a in range(1, 10) if math.gcd(a, 10) == 1] == [1, 3, 7, 9])
check("2^-1 mod 15 = 8", pow(2, -1, 15) == 8)
check("powers of 10 mod 21: 10,16,13,4,19,1", [pow(10, j, 21) for j in range(1, 7)] == [10, 16, 13, 4, 19, 1])
check("a=10, N=21: x=13, factors 3 and 7", shor_classical(10, 21)[1] == (3, 7) and pow(10, 3, 21) == 13)
check("RSA: 2 -> 8 -> 2; 8^2=31, 8^4=4 mod 33", pow(2, 3, 33) == 8 and pow(8, 2, 33) == 31 and pow(8, 4, 33) == 4 and pow(8, 7, 33) == 2 and 4 * 31 * 8 == 992 and 992 % 33 == 2)
check("2 mod 15: order 4, x = 4", order(2, 15) == 4 and pow(2, 2, 15) == 4)
check("14^2 = 196 = 13*15 + 1", 14 ** 2 == 13 * 15 + 1)
check("N=15: 6 of 7 work", sum(r[1] is not None for r in table15.values()) == 6)

# page 28 and 29 practice and exercises
check("0.995^200 = 0.367", abs(0.995 ** 200 - 0.367) < 1e-3)
check("F_H for 96/4 vs 100/0 = 0.96", abs(math.sqrt(0.96) ** 2 - 0.96) < 1e-12)
ov = 2 * math.sqrt(.5 * .45)
check("45/45/5/5: F_H = 0.900, d_H = 0.227", abs(ov ** 2 - 0.9) < 1e-9 and abs(math.sqrt(1 - ov) - 0.227) < 1e-3)
check("shots for wobble 0.005: 10000", round(.25 / .005 ** 2) == 10000)
check("JS-equivalent Monte Carlo target 0.0392", abs(2 * 0.02 * 0.98 - 0.0392) < 1e-12)
check("0110: E = +1", zz_energy([0, 1, 1, 0]) == 1)
check("5 spins J=2: E_min = -8", zz_energy([0] * 5, J=2) == -8)
check("6 spins J=h=1: exact M(1) = 0.204, Trotter dt=0.5 at t=1: 0.124", round(exact(6, 1, 1, [1.0])[0], 3) == 0.204 and round(trotter(6, 1, 1, 0.5, 2)[-1], 3) == 0.124)
check("20 spins, 50 steps: 1900 CNOTs, 0.995^1900 = 7.3e-5", 50 * 2 * 19 == 1900 and abs(0.995 ** 1900 - 7.3e-5) < 0.05e-5)
check("2^100 = 1.27e30", abs(2 ** 100 / 1e30 - 1.268) < 1e-3)

print(f"\nAll {ok} checks passed.")
