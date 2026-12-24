"""Checks the numbers on page 31 (amplitude estimation and quantum counting) and
the sections added with it: data loading (25), minimum finding (26), forecasting
a noisy run (28).   NumPy only.   Run:  python amplitude-estimation-check.py
"""
import math
import numpy as np

ok = 0
def check(name, cond):
    global ok
    assert cond, name
    ok += 1
    print("ok ", name)

near = lambda x, y, t=1e-9: abs(x - y) <= t
dec = lambda y, M: math.sin(math.pi * y / M) ** 2
theta = lambda a: math.asin(math.sqrt(a))

def simulate(a, m):
    """Full state-vector run: A = Ry(2 theta) on one work qubit, m counting qubits."""
    M, th = 2 ** m, theta(a)
    R = lambda ang: np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    psi = np.array([math.cos(th), math.sin(th)])
    reg = np.array([R(2 * th * k) @ psi for k in range(M)]) / math.sqrt(M)      # controlled powers of Q
    iqft = np.exp(-2j * math.pi * np.outer(np.arange(M), np.arange(M)) / M) / math.sqrt(M)
    return (abs(iqft @ reg) ** 2).sum(axis=1)

def peaks(a, m):
    """The closed formula used by the widgets."""
    M, ph = 2 ** m, theta(a) / math.pi
    def F(p):
        d = p - np.arange(M) / M
        s = np.sin(math.pi * d)
        with np.errstate(all="ignore"):
            return np.where(abs(s) < 1e-12, 1.0, (np.sin(math.pi * M * d) / (M * s)) ** 2)
    return (F(ph) + F(1 - ph)) / 2

# --- Q, its eigenvectors, and Q = -A S0 A^dagger Sgood
for a in (0.08, 0.3, 0.5, 0.9):
    th = theta(a); c, s = math.cos(2 * th), math.sin(2 * th)
    Q = np.array([[c, -s], [s, c]], complex)
    psi = np.array([math.cos(th), math.sin(th)], complex)
    refl = (2 * np.outer(psi, psi) - np.eye(2)) @ np.diag([1, -1])
    check(f"a={a}: two reflections = rotation by 2 theta", np.allclose(Q, refl))
    A = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    check(f"a={a}: -A S0 A^T Sgood = Q", np.allclose(-A @ np.diag([-1, 1]) @ A.T @ np.diag([1, -1]), Q))
    p, q = np.array([1, -1j]) / math.sqrt(2), np.array([1, 1j]) / math.sqrt(2)
    check(f"a={a}: eigenvalues e^(+-2i theta)", np.allclose(Q @ p, np.exp(2j * th) * p) and np.allclose(Q @ q, np.exp(-2j * th) * q))
    check(f"a={a}: start state is an equal mix", np.allclose((np.exp(1j * th) * p + np.exp(-1j * th) * q) / math.sqrt(2), psi))

# --- distribution, promise, sharper bound
for a in (0.02, 0.146, 0.27, 0.35, 0.5, 0.77, 0.99):
    for m in (3, 5, 7):
        M = 2 ** m; P = simulate(a, m)
        check(f"a={a} m={m}: formula = simulation", np.allclose(P, peaks(a, m)))
        hit = lambda b: sum(P[y] for y in range(M) if abs(dec(y, M) - a) <= b + 1e-12)
        check(f"a={a} m={m}: pi/M promise", hit(math.pi / M) >= 8 / math.pi ** 2 - 1e-9)
        check(f"a={a} m={m}: sharper bound", hit(2 * math.pi * math.sqrt(a * (1 - a)) / M + math.pi ** 2 / M ** 2) >= 8 / math.pi ** 2 - 1e-9)
check("8/pi^2 = 0.81", near(8 / math.pi ** 2, 0.81, 0.001))
check("y and M-y decode alike", all(near(dec(y, 64), dec(64 - y, 64)) for y in range(65)))

# --- median of nine
g = 8 / math.pi ** 2
bad9 = sum(math.comb(9, k) * (1 - g) ** k * g ** (9 - k) for k in range(5, 10))
check(f"median of 9 fails < 2% ({bad9:.4f})", bad9 < 0.02)

# --- worked example
N, t = 2 ** 20, 245760; a = t / N; M = 256
check("a = 0.2344", near(a, 0.234375))
check("theta = 28.96 deg", near(math.degrees(theta(a)), 28.96, 0.01))
check("peaks at 41.18 and 214.82", near(M * theta(a) / math.pi, 41.18, 0.01))
P = simulate(a, 8); check("likeliest readings 41 and 215", {int(i) for i in np.argsort(P)[-2:]} == {41, 215})
check("decode 0.2325", near(dec(41, M), 0.2325, 1e-4))
check("count about 243,800, within 1%", near(N * dec(41, M), 243800, 60) and abs(N * dec(41, M) - t) / t < 0.01)
b = 2 * math.pi * math.sqrt(a * (1 - a)) / M + math.pi ** 2 / M ** 2
check("bound 0.0106, about 11,000 tickets", near(b, 0.0106, 1e-4) and near(b * N, 11000, 200))
se = math.sqrt(a * (1 - a) / 255); check("sampling 0.027, about 28,000", near(se, 0.027, 5e-4) and near(se * N, 28000, 300))

# --- quiz
check("quiz: 2048/8", 2048 * 0.125 == 256)
check("quiz: 127 calls", sum(2 ** j for j in range(7)) == 127)
check("quiz: 36 deg", near(36 / 180, 0.2))
check("quiz: y=5, m=5", near(dec(5, 32), 0.2222, 1e-4) and near(dec(27, 32), dec(5, 32)))
check("quiz: smallest m", min(m for m in range(20) if math.pi / 2 ** m <= 0.005) == 10)

# --- Hoeffding holds (exact binomial tail)
for a_, eps, d in ((0.3, 0.05, 0.1), (0.5, 0.04, 0.02)):
    K = math.ceil(math.log(2 / d) / (2 * eps ** 2))
    tail = sum(math.exp(math.lgamma(K + 1) - math.lgamma(k + 1) - math.lgamma(K - k + 1) + k * math.log(a_) + (K - k) * math.log(1 - a_)) for k in range(K + 1) if abs(k / K - a_) >= eps)
    check(f"Hoeffding K={K}: tail {tail:.4f} <= {d}", tail <= d)

# --- page 26: minimum finding scales like sqrt(N)
rng = np.random.default_rng(7)
def dh(N):
    r, q = int(rng.integers(1, N + 1)), 0
    while r > 1:
        th, M_ = theta((r - 1) / N), 1.0
        while True:
            k = int(rng.integers(0, math.ceil(M_))); q += k + 1
            if rng.random() < math.sin((2 * k + 1) * th) ** 2: break
            M_ = min(1.2 * M_, math.sqrt(N))
        r = int(rng.integers(1, r))
    return q
ratio = {n: np.mean([dh(2 ** n) for _ in range(600)]) / 2 ** (n / 2) for n in (8, 12, 16)}
print("    checks / sqrt(N):", {k: round(float(v), 2) for k, v in ratio.items()})
check("minimum finding: ratio stays bounded (< 22.5)", max(ratio.values()) < 22.5 and max(ratio.values()) / min(ratio.values()) < 1.6)

# --- page 25: loading N records is never cheaper than one average scan
check("one fresh search: loading alone beats nothing", all(2 ** n > 2 ** n / 2 for n in range(10, 35)))

# --- page 28: readout first, then two-qubit gates
loss = lambda q, g: (-g * math.log(1 - 0.004), -q * math.log(1 - 0.012))
check("5 qubits, 6 gates: readout dominates", loss(5, 6)[1] > loss(5, 6)[0])
check("5 qubits, 60 gates: two-qubit gates dominate", loss(5, 60)[0] > loss(5, 60)[1])
print(f"\nall {ok} checks passed")
