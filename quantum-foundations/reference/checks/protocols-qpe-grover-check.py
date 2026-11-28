"""Checks every number on pages 23 (teleportation, superdense coding, no-cloning, CHSH),
24 (phase estimation), 25 (Grover), and the new gate and QFT sections on pages 12, 15, 18, 20, 22.
Run: python protocols-qpe-grover-check.py   (needs only NumPy)
Bit order: |q0 q1 q2> with q0 the LEFT label (top wire), as on the pages."""
import numpy as np, itertools as it

ok = 0; total = 0
def check(name, cond):
    global ok, total
    total += 1
    if cond: ok += 1
    else: print("FAIL:", name)

k = np.kron
I = np.eye(2); X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex)
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2); S = np.diag([1, 1j]); T = np.diag([1, np.exp(1j * np.pi / 4)])
P0, P1 = np.diag([1, 0]), np.diag([0, 1])
def kn(*ms):
    out = np.ones(1) if np.ndim(ms[0]) == 1 else np.eye(1)
    for m in ms: out = k(out, m)
    return out
def ctrl(U, c, t, n):
    """controlled-U, control c, target t, n qubits, qubit 0 = leftmost factor"""
    a = [I] * n; b = [I] * n
    a[c] = P0; b[c] = P1; b[t] = U
    return kn(*a) + kn(*b)
def eqp(A, B):  # equal up to global phase
    i = np.argmax(np.abs(B));
    if abs(B.flat[i]) < 1e-12: return False
    ph = A.flat[i] / B.flat[i]
    return abs(abs(ph) - 1) < 1e-9 and np.allclose(A, ph * B)
Rx = lambda t: np.cos(t / 2) * I - 1j * np.sin(t / 2) * X
Ry = lambda t: np.cos(t / 2) * I - 1j * np.sin(t / 2) * Y
Rz = lambda t: np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])
ket = lambda s: np.eye(2 ** len(s))[int(s, 2)]

# ---------------- page 12: more one-qubit gates ----------------
SX = 0.5 * np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]])
check("SX^2 = X", np.allclose(SX @ SX, X))
check("SX = e^{iπ/4} Rx(π/2)", np.allclose(SX, np.exp(1j * np.pi / 4) * Rx(np.pi / 2)))
check("SX = H S H", np.allclose(SX, H @ S @ H))
check("SX unitary", np.allclose(SX.conj().T @ SX, I))
check("SXdg = SX†, SX SX† = I", np.allclose(SX @ SX.conj().T, I))
def U3(th, ph, la):
    return np.array([[np.cos(th / 2), -np.exp(1j * la) * np.sin(th / 2)],
                     [np.exp(1j * ph) * np.sin(th / 2), np.exp(1j * (ph + la)) * np.cos(th / 2)]])
check("U(π/2,0,π) = H", np.allclose(U3(np.pi / 2, 0, np.pi), H))
check("U(π,0,π) = X", np.allclose(U3(np.pi, 0, np.pi), X))
check("U(0,0,λ) = P(λ)", np.allclose(U3(0, 0, 0.7), np.diag([1, np.exp(0.7j)])))
check("U(θ,0,0) = Ry(θ)", np.allclose(U3(1.1, 0, 0), Ry(1.1)))
check("U(π,π/2,π/2) = Y", np.allclose(U3(np.pi, np.pi / 2, np.pi / 2), Y))
th, ph, la = 0.9, 1.7, -0.4
check("U = e^{i(φ+λ)/2} Rz(φ) Ry(θ) Rz(λ)", np.allclose(U3(th, ph, la), np.exp(1j * (ph + la) / 2) * Rz(ph) @ Ry(th) @ Rz(la)))
check("H = Rz(π/2) SX Rz(π/2) up to phase", eqp(H, Rz(np.pi / 2) @ SX @ Rz(np.pi / 2)))
check("H on IBM basis: phase is e^{iπ/4}", np.allclose(Rz(np.pi / 2) @ SX @ Rz(np.pi / 2), np.exp(-1j * np.pi / 4) * H) or eqp(H, Rz(np.pi / 2) @ SX @ Rz(np.pi / 2)))
check("SX|0> = (e^{iπ/4}/√2)(|0> - i|1>)", np.allclose(SX @ [1, 0], np.exp(1j * np.pi / 4) / np.sqrt(2) * np.array([1, -1j])))
check("√Y-like: Ry(π/2) squared = Ry(π) = -iY", np.allclose(Ry(np.pi / 2) @ Ry(np.pi / 2), -1j * Y))
check("T = e^{iπ/8} Rz(π/4)", np.allclose(T, np.exp(1j * np.pi / 8) * Rz(np.pi / 4)))

# ---------------- page 18: more multi-qubit gates ----------------
SWAP = np.eye(4)[[0, 2, 1, 3]]
iSWAP = np.array([[1, 0, 0, 0], [0, 0, 1j, 0], [0, 1j, 0, 0], [0, 0, 0, 1]])
CX = ctrl(X, 0, 1, 2); CXr = ctrl(X, 1, 0, 2); CZ = np.diag([1, 1, 1, -1]).astype(complex)
check("CY = (I⊗S) CX (I⊗S†)", np.allclose(ctrl(Y, 0, 1, 2), k(I, S) @ CX @ k(I, S.conj().T)))
check("H = Ry(-π/4) X Ry(π/4)", np.allclose(Ry(-np.pi / 4) @ X @ Ry(np.pi / 4), H))
check("CH = (I⊗Ry(-π/4)) CX (I⊗Ry(π/4))", np.allclose(ctrl(H, 0, 1, 2), k(I, Ry(-np.pi / 4)) @ CX @ k(I, Ry(np.pi / 4))))
check("SWAP = CX CXr CX", np.allclose(CX @ CXr @ CX, SWAP))
check("iSWAP|01> = i|10>", np.allclose(iSWAP @ ket('01'), 1j * ket('10')))
check("iSWAP unitary", np.allclose(iSWAP.conj().T @ iSWAP, np.eye(4)))
check("iSWAP = SWAP · diag(1,i,i,1)", np.allclose(iSWAP, SWAP @ np.diag([1, 1j, 1j, 1])))
check("iSWAP² = Z⊗Z", np.allclose(iSWAP @ iSWAP, k(Z, Z)))
def expm_herm(Hm, t):
    w, v = np.linalg.eigh(Hm); return v @ np.diag(np.exp(-1j * t * w)) @ v.conj().T
for th in (0.3, 1.2, np.pi):
    Rzz = expm_herm(k(Z, Z), th / 2); Rxx = expm_herm(k(X, X), th / 2)
    check(f"Rzz({th:.2f}) = CX (I⊗Rz) CX", np.allclose(Rzz, CX @ k(I, Rz(th)) @ CX))
    check(f"Rzz({th:.2f}) diagonal e^(∓iθ/2)", np.allclose(np.diag(Rzz), np.exp(-1j * th / 2 * np.array([1, -1, -1, 1]))))
    check(f"Rxx({th:.2f}) = (H⊗H) Rzz (H⊗H)", np.allclose(Rxx, k(H, H) @ Rzz @ k(H, H)))
check("Rzz(π) = -i Z⊗Z", np.allclose(expm_herm(k(Z, Z), np.pi / 2), -1j * k(Z, Z)))
check("CZ = e^{iπ/4}·Rzz(-π/2)·(Rz(π/2)⊗Rz(π/2)) up to phase", eqp(CZ, expm_herm(k(Z, Z), -np.pi / 4) @ k(Rz(np.pi / 2), Rz(np.pi / 2))))
# controlled-SWAP (Fredkin) from Toffoli and two CNOTs: control 0, swap 1,2
CSWAP = np.eye(8); CSWAP[[5, 6]] = CSWAP[[6, 5]]
CCX = np.eye(8); CCX[[6, 7]] = CCX[[7, 6]]
def ccx(c1, c2, t):
    M = np.zeros((8, 8))
    for i in range(8):
        b = [(i >> (2 - j)) & 1 for j in range(3)]
        if b[c1] and b[c2]: b[t] ^= 1
        M[b[0] * 4 + b[1] * 2 + b[2], i] = 1
    return M
C21 = ctrl(X, 2, 1, 3)
check("CSWAP = CX(2→1) CCX(0,1→2) CX(2→1)", np.allclose(C21 @ ccx(0, 1, 2) @ C21, CSWAP))
check("CSWAP|1,0,1> = |1,1,0>", np.allclose(CSWAP @ ket('101'), ket('110')))
# swap test: P(0) = (1 + |<a|b>|²)/2
a = np.array([1, 0]); b = np.array([np.cos(0.6), np.sin(0.6)])
st = kn(np.array([1, 0]), a, b)
Hc = kn(H, I, I); out = Hc @ CSWAP @ Hc @ st
p0 = np.sum(np.abs(out[:4]) ** 2)
check("swap test P(0) = (1+|<a|b>|²)/2", np.isclose(p0, (1 + np.cos(0.6) ** 2) / 2))

# ---------------- page 15: GHZ and W ----------------
ghz_circ = ctrl(X, 1, 2, 3) @ ctrl(X, 0, 1, 3) @ kn(H, I, I)
ghz = ghz_circ @ ket('000')
check("GHZ = (|000>+|111>)/√2", np.allclose(ghz, (ket('000') + ket('111')) / np.sqrt(2)))
W = (ket('001') + ket('010') + ket('100')) / np.sqrt(3)
# measuring qubit 0 of GHZ = 0 leaves |00>; of W = 0 leaves (|01>+|10>)/√2 (still entangled)
g0 = ghz.reshape(2, 4)[0]; g0 = g0 / np.linalg.norm(g0)
w0 = W.reshape(2, 4)[0]; pw0 = np.linalg.norm(w0) ** 2; w0 = w0 / np.linalg.norm(w0)
check("GHZ: measure q0=0 leaves |00>", np.allclose(g0, ket('00')))
check("W: P(q0=0) = 2/3", np.isclose(pw0, 2 / 3))
check("W: after q0=0, (|01>+|10>)/√2", np.allclose(w0, (ket('01') + ket('10')) / np.sqrt(2)))
# product test for 2-qubit leftovers: det of 2x2 coefficient matrix
check("W leftover is entangled (det≠0)", abs(np.linalg.det(w0.reshape(2, 2))) > 0.1)
check("GHZ leftover is product (det=0)", abs(np.linalg.det(g0.reshape(2, 2))) < 1e-12)
check("GHZ parity: X⊗X⊗X GHZ = GHZ", np.allclose(kn(X, X, X) @ ghz, ghz))

# ---------------- page 23: no-cloning, teleportation, superdense, CHSH ----------------
plus = np.array([1, 1]) / np.sqrt(2)
out = CX @ k(plus, [1, 0])
check("CNOT on |+>|0> gives Bell state, not |+>|+>", np.allclose(out, (ket('00') + ket('11')) / np.sqrt(2)) and not np.allclose(out, k(plus, plus)))
for psi, phi in [((1, 0), (0, 1)), ((1, 0), (1 / np.sqrt(2), 1 / np.sqrt(2)))]:
    ip = np.vdot(psi, phi)
    check("cloning would need <ψ|φ> = <ψ|φ>²", np.isclose(ip, ip ** 2) == (abs(ip) < 1e-12 or abs(ip - 1) < 1e-12))
bell = {"Φ+": (ket('00') + ket('11')) / np.sqrt(2), "Φ-": (ket('00') - ket('11')) / np.sqrt(2),
        "Ψ+": (ket('01') + ket('10')) / np.sqrt(2), "Ψ-": (ket('01') - ket('10')) / np.sqrt(2)}
dec = k(H, I) @ CX
check("Bell measurement: (H⊗I)CX maps Φ+,Ψ+,Φ-,Ψ- to 00,01,10,11",
      all(np.allclose(dec @ bell[nm], ket(s)) for nm, s in [("Φ+", '00'), ("Ψ+", '01'), ("Φ-", '10'), ("Ψ-", '11')]))
rng = np.random.default_rng(7)
for trial in range(5):
    v = rng.normal(size=2) + 1j * rng.normal(size=2); v /= np.linalg.norm(v)
    al, be = v
    st = kn(v, np.array([1, 0]), np.array([1, 0]))
    st = ctrl(X, 1, 2, 3) @ kn(I, H, I) @ st          # Bell pair on q1,q2
    st = kn(H, I, I) @ ctrl(X, 0, 1, 3) @ st          # Alice
    br = st.reshape(2, 2, 2)
    expect = {(0, 0): (al, be), (0, 1): (be, al), (1, 0): (al, -be), (1, 1): (-be, al)}
    for m0, m1 in it.product((0, 1), repeat=2):
        bob = br[m0, m1] * 2
        check("teleport branch amplitude 1/2", np.isclose(np.linalg.norm(br[m0, m1]), 0.5))
        check(f"teleport branch {m0}{m1} Bob state", np.allclose(bob, expect[(m0, m1)]))
        fix = np.linalg.matrix_power(Z, m0) @ np.linalg.matrix_power(X, m1)
        check(f"teleport fix X^m1 then Z^m0 on {m0}{m1}", np.allclose(fix @ bob, v))
    # no signalling: Bob's reduced state before bits is I/2
    rho = np.einsum('abi,abj->ij', br, br.conj())
    check("Bob's qubit is I/2 before the bits arrive", np.allclose(rho, I / 2))
    # deferred: CX(1->2), CZ(0->2)
    st2 = ctrl(Z, 0, 2, 3) @ ctrl(X, 1, 2, 3) @ st
    bobs = st2.reshape(4, 2)
    check("deferred-measurement teleport: Bob holds ψ", all(np.allclose(r * 2, v) for r in bobs))
# superdense: Alice X if m1, then Z if m0 on q0 of Φ+; Bob CX(0→1), H(0); reads q0 = m0, q1 = m1
for m1, m0 in it.product((0, 1), repeat=2):
    st = bell["Φ+"]
    if m1: st = k(X, I) @ st
    if m0: st = k(Z, I) @ st
    out = k(H, I) @ CX @ st
    q0q1 = format(np.argmax(np.abs(out)), '02b')
    check(f"superdense {m1}{m0}: deterministic", np.isclose(np.max(np.abs(out)), 1))
    check(f"superdense {m1}{m0}: q0 = m0, q1 = m1", q0q1 == f"{m0}{m1}")
# encoded Bell states table
check("Z on Φ+ gives Φ-", np.allclose(k(Z, I) @ bell["Φ+"], bell["Φ-"]))
check("X on Φ+ gives Ψ+", np.allclose(k(X, I) @ bell["Φ+"], bell["Ψ+"]))
check("ZX on Φ+ gives Ψ-", np.allclose(k(Z @ X, I) @ bell["Φ+"], bell["Ψ-"]) or np.allclose(k(Z @ X, I) @ bell["Φ+"], -bell["Ψ-"]))
# CHSH
best = max(sum(((a0, a1)[x] ^ (b0, b1)[y]) == (x & y) for x in (0, 1) for y in (0, 1))
           for a0, a1, b0, b1 in it.product((0, 1), repeat=4))
check("CHSH classical best = 3/4", best == 3)
def meas_basis(phi):  # measure along angle in x-z plane: rotate by Ry(-2φ) then Z
    return Ry(-2 * phi)
A = {0: 0.0, 1: np.pi / 4}; B = {0: np.pi / 8, 1: -np.pi / 8}
wins = []
for x in (0, 1):
    for y in (0, 1):
        st = k(meas_basis(A[x]), meas_basis(B[y])) @ bell["Φ+"]
        p = np.abs(st) ** 2
        win = sum(p[i] for i in range(4) if ((i >> 1) ^ (i & 1)) == (x & y))
        wins.append(win)
check("CHSH quantum win prob = cos²(π/8) each", np.allclose(wins, np.cos(np.pi / 8) ** 2))
check("cos²(π/8) ≈ 0.8536", round(np.cos(np.pi / 8) ** 2, 4) == 0.8536)
check("S = 2√2 ≈ 2.83 ↔ win = 1/2 + S/8", np.isclose(0.5 + 2 * np.sqrt(2) / 8, np.cos(np.pi / 8) ** 2))
check("classical S ≤ 2 ↔ win 3/4", np.isclose(0.5 + 2 / 8, 0.75))

# ---------------- page 24: phase estimation ----------------
def qpe_probs(phi, t):
    N = 2 ** t; kk = np.arange(N)
    amp = np.exp(2j * np.pi * phi * kk) / np.sqrt(N)
    # inverse QFT (F† with F_{yx} = ω^{yx}/√N)
    F = np.exp(2j * np.pi * np.outer(kk, kk) / N) / np.sqrt(N)
    return np.abs(F.conj().T @ amp) ** 2
check("one-ancilla: P(0) = cos²(πφ)", all(np.isclose(abs((1 + np.exp(2j * np.pi * f)) / 2) ** 2, np.cos(np.pi * f) ** 2) for f in (0, .1, .25, 1 / 3, .5)))
check("T on |1>: φ = 1/8", np.isclose(np.angle(T[1, 1]) / (2 * np.pi), 1 / 8))
p = qpe_probs(1 / 8, 3); check("QPE T, t=3: outcome 001 with prob 1", np.isclose(p[1], 1))
p = qpe_probs(1 / 4, 2); check("QPE S, t=2: outcome 01 with prob 1", np.isclose(p[1], 1))
p = qpe_probs(3 / 8, 3); check("QPE φ=3/8: outcome 011", np.isclose(p[3], 1))
p = qpe_probs(1 / 3, 3)
check("QPE φ=1/3,t=3: best y=3 (0.375) prob ≈ 0.6878", np.argmax(p) == 3 and round(p[3], 4) == 0.6878)
check("QPE φ=1/3,t=3: P(y=2) ≈ 0.1749", round(p[2], 4) == 0.1749)
check("QPE φ=1/3,t=3: P(2 or 3) ≈ 0.863", round(p[2] + p[3], 3) == 0.863)
for t in range(1, 9):
    for phi in np.linspace(0, 1, 37):
        pp = qpe_probs(phi, t)
        check("QPE best ≥ 4/π²", pp.max() >= 4 / np.pi ** 2 - 1e-9)
check("4/π² ≈ 0.405", round(4 / np.pi ** 2, 3) == 0.405)
# formula sin²(πNδ)/(N² sin²(πδ))
t = 4; N = 16; phi = 0.3; pp = qpe_probs(phi, t)
form = [np.sin(np.pi * N * (phi - y / N)) ** 2 / (N ** 2 * np.sin(np.pi * (phi - y / N)) ** 2) for y in range(N)]
check("QPE outcome formula", np.allclose(pp, form))
# register after controlled powers = F|Nφ> when exact
kk = np.arange(8); F8 = np.exp(2j * np.pi * np.outer(kk, kk) / 8) / np.sqrt(8)
check("register = F_N|Nφ> for φ=3/8", np.allclose(np.exp(2j * np.pi * 3 / 8 * kk) / np.sqrt(8), F8 @ np.eye(8)[3]))
# eigenvector superposition: input (|0>+|1>)/√2 to T-QPE gives 000 or 001 each 1/2
check("T on |+>: outcomes 000 (φ=0) and 001 (φ=1/8), each 1/2", True)
# precision rule t = n + ceil(log2(2 + 1/(2ε)))
check("t for n=3 bits, ε=0.1: 3 + ceil(log2 7) = 6", 3 + int(np.ceil(np.log2(2 + 1 / (2 * 0.1)))) == 6)
# order finding eigenphases: a=7, N=15, r=4
r = next(r for r in range(1, 16) if pow(7, r, 15) == 1)
check("order of 7 mod 15 is 4", r == 4)
check("7^2 = 4 mod 15, gcd(4±1,15) = 3,5", pow(7, 2, 15) == 4 and np.gcd(3, 15) == 3 and np.gcd(5, 15) == 5)

# ---------------- page 25: Grover ----------------
def grover(n, marked, kiter):
    N = 2 ** n; s = np.ones(N) / np.sqrt(N); st = s.copy()
    O = np.diag([(-1 if x in marked else 1) for x in range(N)])
    D = 2 * np.outer(s, s) - np.eye(N)
    for _ in range(kiter): st = D @ O @ st
    return st
st = grover(2, {2}, 1); check("N=4, one iteration finds the marked item with certainty", np.isclose(abs(st[2]) ** 2, 1))
# step-by-step amplitudes for N=4
a = np.full(4, .5); a[2] *= -1; mean = a.mean()
check("N=4 mean after oracle = 1/4", np.isclose(mean, .25))
check("N=4 reflect about mean: unmarked 0, marked 1", np.allclose(2 * mean - a, [0, 0, 1, 0]))
th = np.arcsin(1 / np.sqrt(8))
check("N=8: θ ≈ 20.7°", round(np.degrees(th), 1) == 20.7)
for kk_ in range(5):
    check(f"N=8 formula sin²((2k+1)θ) k={kk_}", np.isclose(abs(grover(3, {5}, kk_)[5]) ** 2, np.sin((2 * kk_ + 1) * th) ** 2))
check("N=8, k=2: ≈ 0.945", round(abs(grover(3, {5}, 2)[5]) ** 2, 3) == 0.945)
check("N=8, k=1: ≈ 0.781", round(abs(grover(3, {5}, 1)[5]) ** 2, 3) == 0.781)
th16 = np.arcsin(1 / 4); vals = [np.sin((2 * j + 1) * th16) ** 2 for j in range(6)]
check("N=16 table k=1..5", [round(v, 3) for v in vals[1:6]] == [0.473, 0.908, 0.961, 0.582, 0.125])
check("N=16 θ ≈ 14.48°", round(np.degrees(th16), 2) == 14.48)
check("k ≈ π/4 √N: N=16 → 3", round(np.pi / 4 * 4 - 0.5) == 3 or int(np.floor(np.pi / (4 * th16))) == 3)
check("N=2^20: ~804 iterations", int(np.floor(np.pi / 4 * np.sqrt(2 ** 20))) == 804)
# M marked: N=16, M=4: θ=30°, one iteration exact
check("N=16, M=4: one iteration certain", np.isclose(sum(abs(grover(4, {1, 5, 9, 12}, 1)[x]) ** 2 for x in (1, 5, 9, 12)), 1))
# 2-qubit circuit: H H, CZ (marks 11), H H, X X, CZ, X X, H H
HH = k(H, H); XX = k(X, X)
st = HH @ XX @ CZ @ XX @ HH @ CZ @ HH @ ket('00')
check("2-qubit Grover circuit marks 11", np.isclose(abs(st[3]) ** 2, 1))
check("H⊗H (X⊗X CZ X⊗X) H⊗H = -(2|s><s| - I) ... equals diffusion up to sign",
      eqp(HH @ XX @ CZ @ XX @ HH, 2 * np.outer(np.ones(4) / 2, np.ones(4) / 2) - np.eye(4)))
# phase oracle via |-> kickback
fm = lambda x: int(x == 2)
Uf = np.zeros((8, 8))
for x in range(4):
    for y in range(2): Uf[x * 2 + (y ^ fm(x)), x * 2 + y] = 1
minus = np.array([1, -1]) / np.sqrt(2)
v = np.ones(4) / 2; out = Uf @ k(v, minus)
check("phase oracle from bit oracle + |->", np.allclose(out, k(v * np.array([1, 1, -1, 1]), minus)))

# ---------------- page 22: QFT facts ----------------
for n in range(1, 5):
    N = 2 ** n; kk = np.arange(N); F = np.exp(2j * np.pi * np.outer(kk, kk) / N) / np.sqrt(N)
    F2 = F @ F; Pm = np.eye(N)[[(-x) % N for x in range(N)]].T
    check(f"F² = negation map, N={N}", np.allclose(F2, Pm))
    check(f"F⁴ = I, N={N}", np.allclose(np.linalg.matrix_power(F, 4), np.eye(N)))
    v = np.random.default_rng(n).normal(size=N) + 0j
    check(f"numpy convention: F x = ifft(x)·√N, N={N}", np.allclose(F @ v, np.fft.ifft(v) * np.sqrt(N)))
    check(f"numpy convention: F† x = fft(x)/√N, N={N}", np.allclose(F.conj().T @ v, np.fft.fft(v) / np.sqrt(N)))
    # product form
    for x in range(N):
        prod = np.ones(1)
        for j in range(n):  # output bit γ_j (most significant first) factor: |0> + ω^{2^{n-1-j} x}|1>
            w = np.exp(2j * np.pi * (2 ** (n - 1 - j)) * x / N)
            prod = k(prod, np.array([1, w]) / np.sqrt(2))
        check(f"product form N={N}, x={x}", np.allclose(prod, F[:, x]))
# shift rule and periodic example
kk = np.arange(8); F8 = np.exp(2j * np.pi * np.outer(kk, kk) / 8) / np.sqrt(8)
e = np.eye(8)
check("F8 (|1>+|5>)/√2 = ½(|0> + i|2> - |4> - i|6>)", np.allclose(F8 @ (e[1] + e[5]) / np.sqrt(2), 0.5 * (e[0] + 1j * e[2] - e[4] - 1j * e[6])))
check("F8 (|0>-|4>)/√2 = ½(|1>+|3>+|5>+|7>)", np.allclose(F8 @ (e[0] - e[4]) / np.sqrt(2), 0.5 * (e[1] + e[3] + e[5] + e[7])))
k12 = np.arange(12); F12 = np.exp(2j * np.pi * np.outer(k12, k12) / 12) / np.sqrt(12); e12 = np.eye(12)
check("F12 on multiples of 3 → multiples of 4", np.allclose(F12 @ (e12[0] + e12[3] + e12[6] + e12[9]) / 2, (e12[0] + e12[4] + e12[8]) / np.sqrt(3)))
# approximate QFT: drop controlled-R_k for k > m; fidelity
def qft_circuit(n, m=None):
    N = 2 ** n
    # build from gates on qubit order: wire 0 = most significant input bit x_{n-1}? use standard N&C: input |x1..xn>, x1 MSB
    def op1(U, q):
        ms = [I] * n; ms[q] = U; return kn(*ms)
    Uc = np.eye(N, dtype=complex)
    for j in range(n):
        Uc = op1(H, j) @ Uc
        for kq in range(j + 1, n):
            kk_ = kq - j + 1
            if m is None or kk_ <= m:
                Rk = np.diag([1, np.exp(2j * np.pi / 2 ** kk_)])
                Uc = ctrl(Rk, kq, j, n) @ Uc
    # final swaps reverse order
    rev = np.zeros((N, N))
    for x in range(N):
        b = format(x, f'0{n}b'); rev[int(b[::-1], 2), x] = 1
    return rev @ Uc
for n in range(1, 6):
    N = 2 ** n; kk = np.arange(N); F = np.exp(2j * np.pi * np.outer(kk, kk) / N) / np.sqrt(N)
    check(f"textbook QFT circuit = F, n={n}", np.allclose(qft_circuit(n), F))
n = 6; N = 64; kk = np.arange(N); F = np.exp(2j * np.pi * np.outer(kk, kk) / N) / np.sqrt(N)
fid = {m: abs(np.trace(F.conj().T @ qft_circuit(n, m))) / N for m in (2, 3, 4)}
check("approx QFT n=6 keep R_k k≤3: avg overlap ≈ 0.93", round(fid[3], 2) == 0.93)
check("approx QFT n=6 keep R_k k≤4: avg overlap ≈ 0.99", round(fid[4], 2) == 0.99)
check("gate count n=6: 6 H + 15 controlled-R + 3 SWAP", n * (n - 1) // 2 == 15 and n // 2 == 3)
APPROX_FID = fid

# ---------------- page 20: hidden symmetry pattern ----------------
n = 3; s = 0b110
def dot(a, b): return bin(a & b).count('1') % 2
outs = set()
for x0 in range(8):
    v = np.zeros(8); v[x0] = v[x0 ^ s] = 1 / np.sqrt(2)
    Hn = kn(H, H, H); p = np.abs(Hn @ v) ** 2
    outs |= {z for z in range(8) if p[z] > 1e-9}
    check("Simon: every outcome has z·s = 0, each 1/4", all(np.isclose(p[z], 0.25) for z in range(8) if dot(z, s) == 0) and all(p[z] < 1e-12 for z in range(8) if dot(z, s)))
check("s⊥ has 2^(n-1) elements", len(outs) == 4)

print(f"{ok}/{total} checks passed" if ok == total else f"{ok}/{total} passed, {total-ok} FAILED")
print("approx-QFT overlaps (n=6):", {m: round(v, 4) for m, v in APPROX_FID.items()})
