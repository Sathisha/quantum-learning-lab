"""Checks every number on concept 26 (compiling for real chips) and the new
sections of concepts 22 (QFT circuit qubit by qubit) and 24 (phase estimation in depth).
Pure NumPy + itertools, no Qiskit needed.   Run:  python compiling-and-qpe-check.py
"""
import heapq, itertools, math, random
import numpy as np

ok = 0
def check(name, cond):
    global ok
    assert cond, name
    ok += 1
    print("ok ", name)

# ---------- Concept 26: routing on a line ----------
def fewest_swaps(talks, n, seating=None):
    """True minimum number of adjacent SWAPs so every pair in `talks` (in order) is adjacent
    when its turn comes. seating[k] = seat of qubit k. Dijkstra over (gate index, seating)."""
    starts = [tuple(seating)] if seating is not None else list(itertools.permutations(range(n)))
    q = [(0, 0, s) for s in starts]; seen = set()
    while q:
        c, i, seat = heapq.heappop(q)
        if (i, seat) in seen: continue
        seen.add((i, seat))
        if i == len(talks): return c, seat
        a, b = talks[i]
        if abs(seat[a] - seat[b]) == 1:
            heapq.heappush(q, (c, i + 1, seat)); continue
        for p in range(n - 1):
            s = list(seat); x, y = s.index(p), s.index(p + 1); s[x], s[y] = p + 1, p
            heapq.heappush(q, (c + 1, i, tuple(s)))

# Dinner table: A-D, B-C, A-C
dinner = [(0, 3), (1, 2), (0, 2)]
check("dinner seated A B C D needs 2 swaps", fewest_swaps(dinner, 4, (0, 1, 2, 3))[0] == 2)
# seating D A C B : seats  A=1, B=3, C=2, D=0
check("dinner seated D A C B needs 0 swaps", fewest_swaps(dinner, 4, (1, 3, 2, 0))[0] == 0)

# GHZ-4 star: q0 talks to q1, q2, q3
star = [(0, 1), (0, 2), (0, 3)]
check("GHZ-4 star, trivial seating: 2 swaps", fewest_swaps(star, 4, (0, 1, 2, 3))[0] == 2)
check("GHZ-4 star, best seating: 1 swap", fewest_swaps(star, 4)[0] == 1)
chain = [(0, 1), (1, 2), (2, 3)]
check("GHZ-4 chain on a line: 0 swaps", fewest_swaps(chain, 4, (0, 1, 2, 3))[0] == 0)
check("2 swaps = 6 extra CNOTs on a 3-CNOT circuit", 2 * 3 == 6)

# Seating poll: CX q0-q3, q0-q1, q1-q2
poll = [(0, 3), (0, 1), (1, 2)]
A = fewest_swaps(poll, 4, (0, 1, 2, 3))[0]
B = fewest_swaps(poll, 4, (1, 2, 3, 0))[0]       # layout q3 q0 q1 q2 -> seat of q0=1,q1=2,q2=3,q3=0
C = fewest_swaps(poll, 4, (0, 3, 2, 1))[0]       # layout q0 q3 q2 q1
print("   poll swaps A, B, C =", A, B, C)
check("poll: layout q3 q0 q1 q2 needs none", B == 0)
check("poll: identity layout needs more than q3 q0 q1 q2", A > B)

# 20 qubits: 20! seatings
check("20! ≈ 2.4e18", abs(math.factorial(20) / 2.4e18 - 1) < 0.02)

# Greedy vs look-ahead: line of 5, gates CX(q4,q0) then CX(q1,q4)
talks = [(4, 0), (1, 4)]
def greedy(talks, n, rng):
    seat, sw = list(range(n)), 0
    for a, b in talks:
        while abs(seat[a] - seat[b]) > 1:
            opts = []
            for p in range(n - 1):
                s = list(seat); x, y = s.index(p), s.index(p + 1); s[x], s[y] = p + 1, p
                if abs(s[a] - s[b]) < abs(seat[a] - seat[b]): opts.append(s)
            seat = rng.choice(opts); sw += 1
    return sw
res = sorted({greedy(talks, 5, random.Random(k)) for k in range(400)})
print("   greedy outcomes:", res)
check("greedy uses between 3 and 6 swaps", res[0] == 3 and res[-1] == 6)
check("true minimum is 3", fewest_swaps(talks, 5, range(5))[0] == 3)

def dist(seat, a, b): return abs(seat[a] - seat[b])
def after_swap(seat, x, y):
    s = list(seat); i, j = s.index(x), s.index(y); s[i], s[j] = y, x; return s
s1 = after_swap(list(range(5)), 0, 1)    # swap physical 0,1  (move q0 right)
s2 = after_swap(list(range(5)), 3, 4)    # swap physical 3,4  (move q4 left)
sc1 = dist(s1, 4, 0) + 0.5 * dist(s1, 1, 4)
sc2 = dist(s2, 4, 0) + 0.5 * dist(s2, 1, 4)
print("   scores: move q0 right", sc1, " move q4 left", sc2)
check("score move q0 right = 3 + ½·4 = 5", sc1 == 5)
check("score move q4 left = 3 + ½·2 = 4", sc2 == 4)

def lookahead(talks, n):
    """Simplified SABRE step: score = front distance + 0.5 * next distance; pick lowest."""
    seat, sw, i = list(range(n)), 0, 0
    log = []
    while i < len(talks):
        a, b = talks[i]
        if dist(seat, a, b) == 1: i += 1; continue
        best = None
        for p in range(n - 1):
            s = list(seat); x, y = s.index(p), s.index(p + 1); s[x], s[y] = p + 1, p
            sc = dist(s, a, b) + (0.5 * dist(s, *talks[i + 1]) if i + 1 < len(talks) else 0)
            if best is None or sc < best[0]: best = (sc, s)
        seat = best[1]; sw += 1; log.append(best[0])
    return sw, log
sw, log = lookahead(talks, 5)
print("   look-ahead scores per step:", log)
check("look-ahead finishes in 3 swaps", sw == 3)
check("look-ahead step scores 4, 2.5, 1.5", log == [4, 2.5, 1.5])

# Routing tax on the 3+4 adder (slide numbers): 35 CNOTs + 3 per SWAP
check("11 swaps on a line: 35 + 33 = 68 CNOTs", 35 + 3 * 11 == 68)
check("6 swaps (SABRE): 35 + 18 = 53 CNOTs", 35 + 3 * 6 == 53)
check("53/35 ≈ +51%", round((53 / 35 - 1) * 100) == 51)
check("26 swaps (careless): 35 + 78 = 113 CNOTs, > 3x", 35 + 3 * 26 == 113 and 113 / 35 > 3)

# Gate rewrites
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
def Rz(t): return np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])
SX = 0.5 * np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]])
def eq_up_to_phase(A, B):
    k = np.argmax(abs(B)); ph = A.flat[k] / B.flat[k]
    return abs(abs(ph) - 1) < 1e-9 and np.allclose(A, ph * B)
check("H = Rz(π/2) SX Rz(π/2) up to global phase", eq_up_to_phase(Rz(np.pi/2) @ SX @ Rz(np.pi/2), H))
I2 = np.eye(2); CZ = np.diag([1, 1, 1, -1])
CNOT = np.array([[1,0,0,0],[0,1,0,0],[0,0,0,1],[0,0,1,0]])
check("CNOT = (I⊗H) CZ (I⊗H)", np.allclose(np.kron(I2, H) @ CZ @ np.kron(I2, H), CNOT))
SWAP = np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]])
CNOTr = np.array([[1,0,0,0],[0,0,0,1],[0,0,1,0],[0,1,0,0]])
check("SWAP = 3 alternating CNOTs", np.allclose(CNOT @ CNOTr @ CNOT, SWAP))
check("SWAP then CNOT (same pair) needs only 2 CNOTs: CNOT·SWAP = CNOTr·CNOT",
      np.allclose(CNOT @ SWAP, CNOTr @ CNOT) or np.allclose(SWAP @ CNOT, CNOT @ CNOTr))
check("Two CNOTs on the same pair cancel", np.allclose(CNOT @ CNOT, np.eye(4)))

# ---------- Concept 22: QFT qubit by qubit ----------
def F(N):
    w = np.exp(2j*np.pi/N); return np.array([[w**(g*x) for x in range(N)] for g in range(N)]) / np.sqrt(N)
w8 = np.exp(2j*np.pi/8)
col5 = F(8)[:, 5] * np.sqrt(8)
check("F8|5>: amplitude of |k> is ω^(5k)", np.allclose(col5, [w8**(5*k) for k in range(8)]))
check("ω^10 = ω^2 and ω^35 = ω^3 for N = 8", np.isclose(w8**10, w8**2) and np.isclose(w8**35, w8**3))
check("ω^(N/2) = −1", np.isclose(w8**4, -1))
check("F4|1> ∝ (1, i, −1, −i)", np.allclose(F(4)[:, 1] * 2, [1, 1j, -1, -1j]))
# product form, output gamma0 (MSB) depends only on x0 (LSB)
def product_form(x, n):
    N = 2**n; w = np.exp(2j*np.pi/N); v = np.array([1.0+0j])
    for j in range(n):                       # gamma_j, MSB first, weight 2^(n-1-j)
        v = np.kron(v, np.array([1, w**(2**(n-1-j) * x)]) / np.sqrt(2))
    return v
check("product form = F_N|x> for n = 3, all x", all(np.allclose(product_form(x, 3), F(8)[:, x]) for x in range(8)))
for x in range(8):
    x0 = x & 1
    f0 = np.array([1, w8**(4*x)]) / np.sqrt(2)
    assert np.allclose(f0, np.array([1, (-1)**x0]) / np.sqrt(2))
check("first output qubit = H|x0>", True)
check("gate count 1 + 2 + ... + n = n(n+1)/2 (n=3: 6, n=10: 55)", sum(range(1, 4)) == 6 and sum(range(1, 11)) == 55)
check("R2 = 90°, R3 = 45°", np.isclose(np.angle(np.exp(2j*np.pi/4)), np.pi/2) and np.isclose(np.angle(np.exp(2j*np.pi/8)), np.pi/4))

# ---------- Concept 24: phase estimation in depth ----------
def qpe_probs(phi, t):
    N = 2**t; y = np.arange(N)
    reg = np.exp(2j*np.pi*phi*y) / np.sqrt(N)
    return np.abs(F(N).conj().T @ reg)**2
p = qpe_probs(5/16, 4)
check("φ = 5/16, t = 4 reads 5 with certainty", np.isclose(p[5], 1))
p = qpe_probs(1/3, 4)
print("   φ=1/3, t=4:", np.round(p, 3))
check("φ = 1/3, t = 4: P(5) ≈ 0.68", abs(p[5] - 0.68) < 0.01)
check("φ = 1/3, t = 4: P(6) ≈ 0.17", abs(p[6] - 0.17) < 0.01)
check("4/π² ≈ 0.405", abs(4/np.pi**2 - 0.405) < 0.001)
worst = min(qpe_probs(f, t)[int(round(f*2**t)) % 2**t] for t in (2, 3, 4, 5) for f in np.linspace(0, 1, 401))
check("nearest outcome never below 4/π²", worst >= 4/np.pi**2 - 1e-9)

# Two bits by hand: φ = 0.φ1φ2 ; U² gives phase φ2/2 -> reads φ2; then U with -90° fix if φ2 = 1
for phi1 in (0, 1):
    for phi2 in (0, 1):
        phi = phi1/2 + phi2/4
        # second step: control has (|0> + e^{2πiφ}|1>)/√2 ; undo φ2/4 with rotation -90° if φ2
        c = np.array([1, np.exp(2j*np.pi*phi)]) / np.sqrt(2)
        if phi2: c = np.diag([1, np.exp(-1j*np.pi/2)]) @ c
        out = H @ c
        assert np.isclose(abs(out[phi1])**2, 1)
        c2 = np.array([1, np.exp(2j*np.pi*2*phi)]) / np.sqrt(2)
        assert np.isclose(abs((H @ c2)[phi2])**2, 1)
check("two-bit phase read bit by bit, with −90° correction", True)
check("U³ multiplies φ by 3: no clean bit shift (3·0.01₂ = 0.11₂)", (3 * 0.25) % 1 == 0.75)

# Cycle example: permutation 0->1->2->0, 3->4->5->3
P = np.zeros((6, 6))
for a, b in [(0,1),(1,2),(2,0),(3,4),(4,5),(5,3)]: P[b, a] = 1
check("cycle permutation is unitary", np.allclose(P.T @ P, np.eye(6)))
th = 2*np.pi/3
v = np.array([1, np.exp(1j*th), np.exp(2j*th), 0, 0, 0])
# P sends e_a to e_b with b = a+1 (in the cycle). Eigenvector with eigenvalue e^{-iθ} or e^{iθ}?
lam = (P @ v)[1] / v[1]
check("|0> + e^{iθ}|1> + e^{2iθ}|2> is an eigenvector, θ = 120°", np.allclose(P @ v, lam * v))
check("its eigenvalue is a cube root of unity (cycle length 3)", np.isclose(lam**3, 1) and not np.isclose(lam, 1))
ev = np.linalg.eigvals(P)
check("all eigenvalues of the permutation lie on the unit circle", np.allclose(abs(ev), 1))
seq = [1]; 
while True:
    seq.append(seq[-1] * 3 % 16)
    if seq[-1] == 1: break
print("   powers of 3 mod 16:", seq)
check("multiplying by 3 mod 16 cycles through 4 numbers (1, 3, 9, 11)", len(seq) - 1 == 4 and sorted(seq[:-1]) == [1, 3, 9, 11])
check("6 × 6 = 36 ≡ 0 (mod 18), so 6 has no inverse mod 18", 36 % 18 == 0 and all((6*k) % 18 != 1 for k in range(18)))
check("3 × 3 = 9 ≡ 1 (mod 8): 3 is its own inverse mod 8", 9 % 8 == 1)

# Non-eigenvector inputs
X = np.array([[0, 1], [1, 0]])
vals, vecs = np.linalg.eigh(X)
c = vecs.conj().T @ np.array([1, 0])
check("X with input |0>: phases 0 and ½, each with probability ½", np.allclose(sorted(abs(c)**2), [0.5, 0.5]))
vals = np.linalg.eigvalsh(SWAP)
check("SWAP eigenvalues: +1 three times, −1 once", sorted(np.round(vals).astype(int).tolist()) == [-1, 1, 1, 1])
vals, vecs = np.linalg.eigh(SWAP)
c = vecs.conj().T @ np.kron([1, 0], [0, 1])          # |01>
p_minus = sum(abs(c[k])**2 for k in range(4) if np.isclose(vals[k], -1))
check("SWAP with input |01>: phase ½ (eigenvalue −1) half the time", np.isclose(p_minus, 0.5))
def p_phase0(a, b):
    v = np.kron(a, b); vals, vecs = np.linalg.eigh(SWAP); c = vecs.conj().T @ v
    return sum(abs(c[k])**2 for k in range(4) if np.isclose(vals[k], 1))
rng = np.random.default_rng(1)
for _ in range(20):
    a = rng.normal(size=2) + 1j*rng.normal(size=2); a /= np.linalg.norm(a)
    b = rng.normal(size=2) + 1j*rng.normal(size=2); b /= np.linalg.norm(b)
    assert np.isclose(p_phase0(a, b), (1 + abs(np.vdot(a, b))**2) / 2)
check("swap-test rule: P(phase 0) = (1 + |⟨α|β⟩|²)/2", True)
check("identical states: P(phase 0) = 1; orthogonal: ½",
      np.isclose(p_phase0(np.array([1,0]), np.array([1,0])), 1) and np.isclose(p_phase0(np.array([1,0]), np.array([0,1])), 0.5))
check("one counting qubit, φ = 1/3: P(0) = cos²(60°) = ¼", np.isclose(np.cos(np.pi/3)**2, 0.25))

seq=[1]
while True:
    seq.append(seq[-1]*7 % 15)
    if seq[-1]==1: break
check("7 mod 15 cycles 1, 7, 4, 13", seq[:-1]==[1,7,4,13])
check("swap test: P(0) = 0.8 gives overlap 0.6", np.isclose(2*0.8-1, 0.6))
check("φ = 3/4 read bit by bit gives 11", (0.75*2) % 1 == 0.5)
# concept 26 exercises
check("ring of 6: 6 connections", 6*2//2 == 6)
check("20 CNOTs + 4 SWAPs = 32 (+60%)", 20+3*4 == 32 and np.isclose(32/20, 1.6))
check("12 CNOTs + 5 SWAPs = 27", 12+3*5 == 27)
check("chain q0-q2-q3-q1 needs no swaps", fewest_swaps([(0,2),(2,3),(3,1)], 4, (0,3,1,2))[0] == 0)
check("dinner seated B C A D needs 0 swaps", fewest_swaps(dinner, 4, (2,0,1,3))[0] == 0)
# concept 22 additions
check("QFT circuit, n = 3 without swaps: 3 H + 3 controlled R", 3 + 3 == 6)
print(f"\nAll {ok} checks passed.")
