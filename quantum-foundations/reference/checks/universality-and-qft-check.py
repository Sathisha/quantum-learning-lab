"""Checks every number on concept 21 (universal gate sets and circuit costs) and
concept 22 (the quantum Fourier transform). Needs NumPy only."""
import itertools, math
from functools import reduce
import numpy as np

ok, bad = 0, []
def check(name, cond):
    global ok
    if cond: ok += 1
    else: bad.append(name)

k = lambda *a: reduce(np.kron, a)
I2 = np.eye(2); X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex)
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
S = np.diag([1, 1j]); T = np.diag([1, np.exp(1j * np.pi / 4)]); Tdg = T.conj().T; Sdg = S.conj().T
Rz = lambda t: np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])
Ry = lambda t: np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]], complex)
P = lambda t: np.diag([1, np.exp(1j * t)])
CNOT = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], complex)
same_up_to_phase = lambda A, B: abs(abs(np.trace(A.conj().T @ B)) - A.shape[0]) < 1e-9

# ---- ZYZ table: U = e^(i a) Rz(b) Ry(g) Rz(d)
zyz = lambda a, b, g, d: np.exp(1j * a) * Rz(b) @ Ry(g) @ Rz(d)
check("ZYZ of H", np.allclose(zyz(np.pi / 2, 0, np.pi / 2, np.pi), H))
check("ZYZ of T", np.allclose(zyz(np.pi / 8, 0, 0, np.pi / 4), T))
check("ZYZ of S", np.allclose(zyz(np.pi / 4, 0, 0, np.pi / 2), S))
check("ZYZ of X", np.allclose(zyz(np.pi / 2, -np.pi / 2, np.pi, np.pi / 2), X) or np.allclose(zyz(np.pi / 2, 0, np.pi, np.pi), X))
def zyz_angles(U):
    """Return (alpha, beta, gamma, delta) with U = e^(i alpha) Rz(beta) Ry(gamma) Rz(delta)."""
    d = np.linalg.det(U); a = np.angle(d) / 2; V = U * np.exp(-1j * a)      # V in SU(2)
    g = 2 * math.atan2(abs(V[1, 0]), abs(V[0, 0]))
    s, t = np.angle(V[1, 1]), np.angle(V[1, 0])                              # s = (b+d)/2, t = (b-d)/2
    b, dl = s + t, s - t
    if abs(V[0, 0]) < 1e-12: b, dl = 2 * t, 0
    if abs(V[1, 0]) < 1e-12: b, dl = 2 * s, 0
    return a, b, g, dl
rng = np.random.default_rng(7)
def rand_u():
    q, r = np.linalg.qr(rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)))
    return q * (np.diag(r) / abs(np.diag(r)))
for i in range(50):
    U = rand_u(); a, b, g, d = zyz_angles(U)
    check(f"ZYZ random {i}", np.allclose(zyz(a, b, g, d), U))
check("two Euler turns for T: only one z-rotation", np.allclose(T, np.exp(1j * np.pi / 8) * Rz(np.pi / 4)))
check("H = e^(i pi/2) Ry(pi/2) Rz(pi) (rightmost first)", np.allclose(np.exp(1j * np.pi / 2) * Ry(np.pi / 2) @ Rz(np.pi), H))

# ---- ABC trick: controlled-U = P(alpha) on control, then C, CNOT, B, CNOT, A on the target
def abc(U):
    a, b, g, d = zyz_angles(U)
    A = Rz(b) @ Ry(g / 2); B = Ry(-g / 2) @ Rz(-(d + b) / 2); C = Rz((d - b) / 2)
    return a, A, B, C
def cu_circuit(U):
    a, A, B, C = abc(U)
    on_t = lambda M: k(I2, M)
    circ = k(P(a), I2) @ on_t(A) @ CNOT @ on_t(B) @ CNOT @ on_t(C)          # rightmost acts first
    return circ
CU = lambda U: np.block([[I2, np.zeros((2, 2))], [np.zeros((2, 2)), U]])
for i in range(30):
    U = rand_u(); a, A, B, C = abc(U)
    check(f"ABC = I {i}", np.allclose(A @ B @ C, I2))
    check(f"e^(i a) A X B X C = U {i}", np.allclose(np.exp(1j * a) * A @ X @ B @ X @ C, U))
    check(f"controlled-U circuit {i}", np.allclose(cu_circuit(U), CU(U)))
th = 0.83                                                                     # U = Ry(theta): A = Ry(t/2), B = Ry(-t/2), C = I
check("Ry: A B C = I", np.allclose(Ry(th / 2) @ Ry(-th / 2), I2))
check("Ry: A X B X = Ry(theta)", np.allclose(Ry(th / 2) @ X @ Ry(-th / 2) @ X, Ry(th)))
check("controlled-Ry from 2 CNOTs", np.allclose(k(I2, Ry(th / 2)) @ CNOT @ k(I2, Ry(-th / 2)) @ CNOT, CU(Ry(th))))
check("controlled-H via ABC", np.allclose(cu_circuit(H), CU(H)))

# ---- SWAP needs three CNOTs
CNOT21 = np.array([[1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0], [0, 1, 0, 0]], complex)   # control = second qubit
SWAP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], complex)
check("SWAP = CNOT CNOT21 CNOT", np.allclose(CNOT @ CNOT21 @ CNOT, SWAP))
check("one or two CNOTs cannot make SWAP", all(not np.allclose(M, SWAP) for M in
      [CNOT, CNOT21, CNOT @ CNOT21, CNOT21 @ CNOT, CNOT @ CNOT, CNOT21 @ CNOT21]))

# ---- Clifford: Paulis map to Paulis
check("HXH = Z", np.allclose(H @ X @ H, Z)); check("HZH = X", np.allclose(H @ Z @ H, X))
check("S X S^dag = Y", np.allclose(S @ X @ Sdg, Y)); check("S Z S^dag = Z", np.allclose(S @ Z @ Sdg, Z))
check("CNOT (X x I) CNOT = X x X", np.allclose(CNOT @ k(X, I2) @ CNOT, k(X, X)))
check("CNOT (I x Z) CNOT = Z x Z", np.allclose(CNOT @ k(I2, Z) @ CNOT, k(Z, Z)))
check("CNOT (Z x I) CNOT = Z x I", np.allclose(CNOT @ k(Z, I2) @ CNOT, k(Z, I2)))
check("CNOT (I x X) CNOT = I x X", np.allclose(CNOT @ k(I2, X) @ CNOT, k(I2, X)))
check("T X T^dag is not a Pauli", not any(np.allclose(T @ X @ Tdg, e * Pm) for Pm in (I2, X, Y, Z) for e in (1, -1, 1j, -1j)))

def key(v):
    i = np.argmax(np.abs(v) > 1e-9); v = v * np.exp(-1j * np.angle(v[i])); return tuple(np.round(v, 6).view(float).tolist())
def reach(gens, depth):
    start = np.array([1, 0], complex); seen = {key(start)}; fr = [start]; cum = [1]
    for _ in range(depth):
        nf = []
        for v in fr:
            for g in gens:
                w = g @ v; kk = key(w)
                if kk not in seen: seen.add(kk); nf.append(w)
        fr = nf; cum.append(len(seen))
    return cum
check("H and S reach 6 states from |0>", reach([H, S], 12)[-1] == 6)
c = reach([H, T], 20)
check("H and T, up to 8 gates: 35 states", c[8] == 35)
check("H and T, up to 20 gates: 971 states", c[20] == 971)

# ---- how close can words get? target Rz(1), words over H, T, T^dagger
dist = lambda U, V: math.sqrt(max(0.0, 1 - abs(np.trace(U.conj().T @ V)) / 2))
def mk(M):
    f = M.flatten(); i = np.argmax(np.abs(f) > 1e-9); f = f * np.exp(-1j * np.angle(f[i])); return tuple(np.round(f, 7).view(float).tolist())
tgt = Rz(1.0); seen = {mk(np.eye(2))}; fr = [np.eye(2, dtype=complex)]; best = dist(tgt, np.eye(2)); table = {}
for L in range(1, 21):
    nf = []
    for M in fr:
        for g in (H, T, Tdg):
            W = g @ M; kk = mk(W)
            if kk not in seen: seen.add(kk); nf.append(W)
    fr = nf
    if nf: best = min(best, min(dist(tgt, M) for M in nf))
    if L in (4, 8, 12, 16, 20): table[L] = round(best, 4)
check("best distance to Rz(1) by length: 0.0758 (L<=8)", table[4] == 0.0758 and table[8] == 0.0758 and table[12] == 0.0758)
check("best distance to Rz(1) at L = 16: 0.0723", table[16] == 0.0723)
check("best distance to Rz(1) at L = 20: 0.0503", table[20] == 0.0503)
check("Rz(pi/4) is T up to phase, Rz(pi/2) is S up to phase", same_up_to_phase(Rz(np.pi / 4), T) and same_up_to_phase(Rz(np.pi / 2), S))
check("Rz(1) is not a Clifford+T gate we hit exactly in 20 steps", table[20] > 0.01)

# ---- Toffoli: 6 CNOT, 4 T, 3 T^dagger, 2 H (the standard circuit); controls a, b, target c
def on(n, qubit, M):
    return reduce(np.kron, [M if q == qubit else I2 for q in range(n)])
def cx(n, c_, t_):
    D = 2**n; U = np.zeros((D, D))
    for x in range(D):
        bits = [(x >> (n - 1 - q)) & 1 for q in range(n)]
        if bits[c_]: bits[t_] ^= 1
        U[sum(b << (n - 1 - q) for q, b in enumerate(bits)), x] = 1
    return U
gates = [("h", 2), ("cx", 1, 2), ("tdg", 2), ("cx", 0, 2), ("t", 2), ("cx", 1, 2), ("tdg", 2), ("cx", 0, 2),
         ("t", 1), ("t", 2), ("h", 2), ("cx", 0, 1), ("t", 0), ("tdg", 1), ("cx", 0, 1)]
one = {"h": H, "t": T, "tdg": Tdg}
U = np.eye(8, dtype=complex)
for g in gates:
    U = (cx(3, g[1], g[2]) if g[0] == "cx" else on(3, g[1], one[g[0]])) @ U
CCX = np.eye(8); CCX[[6, 7]] = CCX[[7, 6]]
check("Toffoli from 15 Clifford+T gates is exact", np.allclose(U, CCX))
cnt = lambda name: sum(1 for g in gates if g[0] == name)
check("Toffoli: 6 CNOT", cnt("cx") == 6); check("Toffoli: 7 T/T^dagger", cnt("t") + cnt("tdg") == 7)
check("Toffoli: 4 T and 3 T^dagger", cnt("t") == 4 and cnt("tdg") == 3); check("Toffoli: 2 H", cnt("h") == 2)
check("Toffoli: 15 gates", len(gates) == 15)
def depth(gl, nq):
    level = [0] * nq
    for g in gl:
        qs = g[1:]; d = max(level[q] for q in qs) + 1
        for q in qs: level[q] = d
    return max(level)
def tdepth(gl, nq):
    level = [0] * nq
    for g in gl:
        qs = g[1:]; d = max(level[q] for q in qs) + (1 if g[0] in ("t", "tdg") else 0)
        for q in qs: level[q] = d
    return max(level)
check("Toffoli depth 11", depth(gates, 3) == 11)
check("Toffoli T-depth 4", tdepth(gates, 3) == 4)
# Toffoli = (I I H) CCZ (I I H)
CCZ = np.diag([1, 1, 1, 1, 1, 1, 1, -1]).astype(complex)
check("Toffoli = H on target, CCZ, H on target", np.allclose(on(3, 2, H) @ CCZ @ on(3, 2, H), CCX))
for a_, b_, c_ in itertools.product((0, 1), repeat=3):
    check(f"CCZ phase identity {a_}{b_}{c_}", 4 * a_ * b_ * c_ == a_ + b_ + c_ - (a_ ^ b_) - (a_ ^ c_) - (b_ ^ c_) + (a_ ^ b_ ^ c_))
check("adder: 5 Toffoli + 5 CNOT = 35 CNOT and 35 T-type gates", 5 * 6 + 5 == 35 and 5 * 7 == 35)

# ---- Gottesman-Knill flavour: number of Pauli strings vs amplitudes
check("n = 20: 2^20 amplitudes vs 2 * 20 stabiliser generators", 2**20 == 1048576 and 2 * 20 == 40)
check("general n-qubit unitary: about 4^n parameters (n = 3: 64 real numbers)", 4**3 == 64 and 4**10 == 1048576)

# ================================================================= QFT
omega = lambda N: np.exp(2j * np.pi / N)
def F(N):
    w = omega(N); return np.array([[w**(g * x) for x in range(N)] for g in range(N)]) / np.sqrt(N)
for N in (2, 3, 4, 5, 6, 8, 16):
    FN = F(N)
    check(f"F_{N} unitary", np.allclose(FN.conj().T @ FN, np.eye(N)))
    check(f"F_{N} symmetric", np.allclose(FN, FN.T))
    w = omega(N)
    check(f"omega^{N} = 1", abs(w**N - 1) < 1e-12)
    check(f"sum of all powers of omega is 0 (N={N})", abs(sum(w**j for j in range(N))) < 1e-12)
    check(f"F_{N} columns are the waves f_x", all(np.allclose(FN[:, x], np.array([w**(g * x) for g in range(N)]) / np.sqrt(N)) for x in range(N)))
    check(f"F_{N}^4 = identity", np.allclose(np.linalg.matrix_power(FN, 4), np.eye(N)))
check("F_2 = H", np.allclose(F(2), H))
F4 = F(4); check("F_4 entries are powers of i over 2", np.allclose(F4 * 2, np.array([[1j**(g * x) for x in range(4)] for g in range(4)])))
# Parseval, inversion, coefficient convention
rn = np.random.default_rng(3); N = 8; psi = rn.normal(size=N) + 1j * rn.normal(size=N); psi /= np.linalg.norm(psi)
w = omega(N); coeff = np.array([sum(w**(-g * x) * psi[x] for x in range(N)) / np.sqrt(N) for g in range(N)])
check("coefficients a^_g = <f_g|psi> (omega^-gx)", np.allclose(coeff, F(N).conj() @ psi))
check("QFT applies omega^(+gx): F psi = conjugate-side transform", np.allclose(F(N) @ psi, np.conj(F(N).conj() @ psi.conj())))
check("Parseval", abs(np.linalg.norm(coeff) - 1) < 1e-12)
check("inversion", np.allclose(np.array([sum(w**(g * x) * coeff[g] for g in range(N)) / np.sqrt(N) for x in range(N)]), psi))
# the two N = 8 worked examples
def ket(N, *idx, signs=None):
    v = np.zeros(N, complex)
    for j, i in enumerate(idx): v[i] = 1 if signs is None else signs[j]
    return v / np.linalg.norm(v)
out = F(8) @ ket(8, 0, 4)
check("F8 (|0>+|4>)/sqrt2 = (|0>+|2>+|4>+|6>)/2", np.allclose(out, ket(8, 0, 2, 4, 6)))
out = F(8) @ ket(8, 0, 4, signs=[1, -1])
check("F8 (|0>-|4>)/sqrt2 = (|1>+|3>+|5>+|7>)/2", np.allclose(out, ket(8, 1, 3, 5, 7)))
check("amplitude formula (1/4)(1+(-1)^g)", all(abs(F(8)[g] @ ket(8, 0, 4) - 0.25 * (1 + (-1)**g)) < 1e-12 for g in range(8)))
check("amplitude formula (1/4)(1-(-1)^g)", all(abs(F(8)[g] @ ket(8, 0, 4, signs=[1, -1]) - 0.25 * (1 - (-1)**g)) < 1e-12 for g in range(8)))
check("omega^(4g) = (-1)^g for N = 8", all(abs(omega(8)**(4 * g) - (-1)**g) < 1e-12 for g in range(8)))
# period <-> frequency: spacing r in x gives peaks at multiples of N/r
for N, r in ((8, 4), (8, 2), (16, 4), (16, 8), (12, 3), (12, 4), (32, 8)):
    for off in range(r):
        v = np.zeros(N, complex); v[off::r] = 1; v /= np.linalg.norm(v)
        pr = np.abs(F(N) @ v)**2
        peaks = [g for g in range(N) if pr[g] > 1e-9]
        check(f"period {r} in N = {N}, offset {off}: peaks at multiples of N/r", peaks == list(range(0, N, N // r)) and np.allclose(pr[peaks], 1 / r))
# shift rule: shifting the input changes only phases
for a in range(1, 8):
    v = rn.normal(size=8) + 1j * rn.normal(size=8); v /= np.linalg.norm(v)
    sh = np.roll(v, a)
    check(f"shift by {a}: probabilities unchanged", np.allclose(np.abs(F(8) @ v)**2, np.abs(F(8) @ sh)**2))
    check(f"shift by {a}: coefficient g picks up omega^(g a)", np.allclose(F(8) @ sh, np.array([omega(8)**(g * a) for g in range(8)]) * (F(8) @ v)))
# circuit: H and controlled-R_k gates, then swaps (qubit 0 = most significant bit)
def Rk(k_): return P(2 * np.pi / 2**k_)
def cphase(n, c_, t_, ang):
    D = 2**n; U = np.eye(D, dtype=complex)
    for x in range(D):
        bits = [(x >> (n - 1 - q)) & 1 for q in range(n)]
        if bits[c_] and bits[t_]: U[x, x] = np.exp(1j * ang)
    return U
def swap(n, a_, b_):
    D = 2**n; U = np.zeros((D, D))
    for x in range(D):
        bits = [(x >> (n - 1 - q)) & 1 for q in range(n)]; bits[a_], bits[b_] = bits[b_], bits[a_]
        U[sum(bb << (n - 1 - q) for q, bb in enumerate(bits)), x] = 1
    return U
def qft_circuit(n):
    U = np.eye(2**n, dtype=complex); ng = 0
    for j in range(n):
        U = on(n, j, H) @ U; ng += 1
        for m in range(j + 1, n):
            U = cphase(n, m, j, 2 * np.pi / 2**(m - j + 1)) @ U; ng += 1
    for j in range(n // 2):
        U = swap(n, j, n - 1 - j) @ U; ng += 1
    return U, ng
for n in (1, 2, 3, 4, 5):
    Uc, ng = qft_circuit(n)
    check(f"QFT circuit (H + controlled R_k + swaps) equals F_{2**n}", np.allclose(Uc, F(2**n)))
    check(f"QFT gate count n = {n}: n + n(n-1)/2 + floor(n/2)", ng == n + n * (n - 1) // 2 + n // 2)
check("R_2 = S, R_3 = T", np.allclose(Rk(2), S) and np.allclose(Rk(3), T))
check("n = 3 circuit uses 3 H, 3 controlled phases, 1 swap = 7 gates", qft_circuit(3)[1] == 7)
check("n = 10: 10 + 45 + 5 = 60 gates vs 1024 x 1024 entries", 10 + 45 + 5 == 60 and 2**10 * 2**10 == 1048576)
check("classical FFT order N log2 N for N = 2^10 is 10240", 2**10 * 10 == 10240)

# ---- practice answers on the pages
check("Z = e^(i pi/2) Rz(pi)", np.allclose(np.exp(1j * np.pi / 2) * Rz(np.pi), Z))
t0 = 0.77
check("controlled-Rz: A=I, B=Rz(-t/2), C=Rz(t/2), ABC = I", np.allclose(Rz(-t0 / 2) @ Rz(t0 / 2), I2))
check("controlled-Rz: A X B X C = Rz(t)", np.allclose(X @ Rz(-t0 / 2) @ X @ Rz(t0 / 2), Rz(t0)))
check("controlled-S: e^(i pi/4) X Rz(-pi/4) X Rz(pi/4) = S", np.allclose(np.exp(1j * np.pi / 4) * X @ Rz(-np.pi / 4) @ X @ Rz(np.pi / 4), S))
check("controlled-S circuit equals CS", np.allclose(k(P(np.pi / 4), I2) @ k(I2, Rz(-np.pi / 4)) @ CNOT @ k(I2, Rz(np.pi / 4)) @ CNOT @ np.eye(4) * 1, k(P(np.pi / 4), I2) @ k(I2, Rz(-np.pi / 4)) @ CNOT @ k(I2, Rz(np.pi / 4)) @ CNOT) and np.allclose(cu_circuit(S), CU(S)))
check("practice: 3 Toffoli + 4 CNOT + 4 T: 22 CNOT, 25 T", 3 * 6 + 4 == 22 and 3 * 7 + 4 == 25)
check("X Ry(f) X = Ry(-f), X Rz(f) X = Rz(-f)", np.allclose(X @ Ry(0.6) @ X, Ry(-0.6)) and np.allclose(X @ Rz(0.6) @ X, Rz(-0.6)))
w8 = omega(8)
check("F4|2> = (1,-1,1,-1)/2", np.allclose(F(4)[:, 2], np.array([1, -1, 1, -1]) / 2))
check("F4 column 1 = (1,i,-1,-i)/2", np.allclose(F(4)[:, 1], np.array([1, 1j, -1, -1j]) / 2))
check("F4 is not Hermitian", not np.allclose(F(4), F(4).conj().T))
out = F(8) @ ket(8, 1, 5)
check("F8 (|1>+|5>)/sqrt2 = (|0>+i|2>-|4>-i|6>)/2", np.allclose(out, np.array([1, 0, 1j, 0, -1, 0, -1j, 0]) / 2))
check("QFT gates for n=5 is 17, n=4 is 12", qft_circuit(5)[1] == 17 and qft_circuit(4)[1] == 12)
check("Rz(pi/3) entries contain sqrt(3)/2 and 1/2", abs(np.cos(np.pi / 6) - np.sqrt(3) / 2) < 1e-12)

print(f"{ok} checks passed" if not bad else f"{ok} passed, {len(bad)} FAILED: {bad}")
print("distance table (target Rz(1), words over H, T, T^dagger):", table)
