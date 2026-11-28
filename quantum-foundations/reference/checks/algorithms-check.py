"""Checks every number on concept 20 (Bernstein-Vazirani and Simon). Needs NumPy only."""
import itertools, math, random
from functools import reduce
import numpy as np

ok, bad = 0, []
def check(name, cond):
    global ok
    if cond: ok += 1
    else: bad.append(name)

k = lambda *a: reduce(np.kron, a)
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
Hn = lambda n: reduce(np.kron, [H] * n)
dot = lambda s, x: bin(s & x).count("1") % 2          # bitwise dot product mod 2

# ---- Hadamard identity: H^n|x> = 2^(-n/2) sum_z (-1)^(x.z) |z>
for n in (1, 2, 3, 4):
    for x in range(2**n):
        e = np.zeros(2**n); e[x] = 1
        want = np.array([(-1)**dot(x, z) for z in range(2**n)]) / np.sqrt(2**n)
        check(f"hadamard identity n={n} x={x}", np.allclose(Hn(n) @ e, want))

# ---- cancelling lemma: sum_x (-1)^(u.x) = 2^n if u = 0, else 0
for n in (1, 2, 3, 4):
    for u in range(2**n):
        t = sum((-1)**dot(u, x) for x in range(2**n))
        check(f"cancelling lemma n={n} u={u}", t == (2**n if u == 0 else 0))

# ---- Bernstein-Vazirani: one query returns s with certainty (full state-vector run, helper qubit included)
def bv_run(n, s):
    X = np.array([[0, 1], [1, 0]])
    state = np.zeros(2**(n + 1)); state[1] = 1                     # |0...0>|1>
    state = k(Hn(n), H) @ state
    U = np.zeros((2**(n + 1), 2**(n + 1)))                         # |x>|y> -> |x>|y xor s.x>
    for x in range(2**n):
        for y in (0, 1):
            U[(x << 1) | (y ^ dot(s, x)), (x << 1) | y] = 1
    state = U @ state
    state = k(Hn(n), np.eye(2)) @ state
    p = np.array([state[2*z]**2 + state[2*z + 1]**2 for z in range(2**n)])
    return p
for n in (1, 2, 3, 4, 5):
    for s in range(2**n):
        p = bv_run(n, s)
        check(f"BV n={n} s={s:0{n}b}", np.isclose(p[s], 1) and np.isclose(p.sum(), 1))

# ---- worked example n=3, s=101
s = 0b101
signs = ["+" if dot(s, x) == 0 else "-" for x in range(8)]
check("BV example signs", "".join(signs) == "+-+--+-+")
amp = [sum((-1)**dot(s, x) * (-1)**dot(z, x) for x in range(8)) / 8 for z in range(8)]
check("BV example final amplitudes", np.allclose(amp, [1 if z == s else 0 for z in range(8)]))
check("dot 110.011 = 1", dot(0b110, 0b011) == 1)
check("xor 101^110 = 011", 0b101 ^ 0b110 == 0b011)

# ---- randomised Deutsch-Jozsa: error with k distinct random queries on a balanced function
def err_exact(n, kq):
    N, h = 2**n, 2**(n - 1)
    return 2 * math.comb(h, kq) / math.comb(N, kq)
check("DJ randomised n=3 k=2", math.isclose(err_exact(3, 2), 12/28))
check("DJ randomised n=3 k=3", math.isclose(err_exact(3, 3), 8/56))
for n, kq in ((3, 2), (3, 3), (6, 5), (10, 10), (12, 20)):
    check(f"DJ error <= 2^(1-k) n={n} k={kq}", err_exact(n, kq) <= 2.0**(1 - kq))
check("2^(1-5) = 1/16", 2.0**(1 - 5) == 1/16)
check("2^(1-10) = 1/512", 2.0**(1 - 10) == 1/512)
check("2^(1-20) ~ 1.9e-6", abs(2.0**(1 - 20) - 1.9e-6) < 0.05e-6)
check("DJ classical n=10 / n=100", 2**9 + 1 == 513 and 2**99 + 1 > 6e29)

# ---- Simon, n=3, s=110: full circuit with a two-to-one f
n, s = 3, 0b110
labels = {}
f = {}
pool = [0b101, 0b010, 0b111, 0b000]
for x in range(8):
    r = min(x, x ^ s)
    if r not in labels: labels[r] = pool[len(labels)]
    f[x] = labels[r]
check("Simon table", f[0b000] == f[0b110] == 0b101 and f[0b001] == f[0b111] == 0b010
      and f[0b010] == f[0b100] == 0b111 and f[0b011] == f[0b101] == 0b000)
check("Simon f two-to-one with period s", all(f[x] == f[x ^ s] for x in range(8)) and len(set(f.values())) == 4)
dim = 2**n * 2**n
state = np.zeros(dim)
state[0] = 1
state = k(Hn(n), np.eye(2**n)) @ state                           # H^n on the input register
U = np.zeros((dim, dim))
for x in range(2**n):
    for y in range(2**n):
        U[(x << n) | (y ^ f[x]), (x << n) | y] = 1
state = U @ state
state = k(Hn(n), np.eye(2**n)) @ state
pz = np.array([sum(state[(z << n) | y]**2 for y in range(2**n)) for z in range(2**n)])   # output register ignored
good = [z for z in range(8) if dot(s, z) == 0]
check("Simon allowed z", good == [0b000, 0b001, 0b110, 0b111])
check("Simon z uniform on s.z=0", np.allclose(pz[good], 1/4) and np.isclose(pz.sum(), 1))
# measuring the output register first gives the same distribution on z
pz2 = np.zeros(8)
for w in set(f.values()):
    branch = np.array([state[(z << n) | w] for z in range(8)])
    pz2 += branch**2
check("Simon: measuring output first changes nothing", np.allclose(pz, pz2))
# amplitude 1/sqrt(2^(n-1)) in magnitude on each allowed z, for each collapsed input
for x0 in range(8):
    psi = np.zeros(8); psi[x0] = psi[x0 ^ s] = 1/np.sqrt(2)
    out = Hn(3) @ psi
    check(f"Simon collapsed x0={x0}", np.allclose(np.abs(out[good]), 1/np.sqrt(4)) and np.allclose(out[[z for z in range(8) if z not in good]], 0))
# worked equations: z = 001 and 111 pin down s
cands = [c for c in range(1, 8) if dot(c, 0b001) == 0 and dot(c, 0b111) == 0]
check("Simon worked solve", cands == [0b110])
check("Simon: z=000 gives no information", [c for c in range(1, 8) if dot(c, 0) == 0] == list(range(1, 8)))
# n=2, s=11 practice answer
check("Simon n=2", [z for z in range(4) if dot(0b11, z) == 0] == [0b00, 0b11]
      and [c for c in range(1, 4) if dot(c, 0b11) == 0] == [0b11])

# ---- chance that m random allowed z's fail to pin s down is < 2^(n-1-m)
def rank_f2(vs):
    basis = []
    for v in vs:
        for b in basis: v = min(v, v ^ b)
        if v: basis.append(v)
    return len(basis)
def fail_prob(n, s, m):
    zs = [z for z in range(2**n) if dot(s, z) == 0]
    tot = fails = 0
    for combo in itertools.product(zs, repeat=m):
        tot += 1; fails += rank_f2(combo) < n - 1
    return fails / tot
for n_, s_ in ((3, 0b110), (4, 0b1011)):
    for m in (n_ - 1, n_, n_ + 1, n_ + 2):
        if len(([z for z in range(2**n_) if dot(s_, z) == 0])) ** m > 3_000_000: continue
        fp = fail_prob(n_, s_, m)
        check(f"Simon failure bound n={n_} m={m}", fp < 2.0**(n_ - 1 - m) or m == n_ - 1)
check("Simon n=3, 2 runs success 3/8", math.isclose(1 - fail_prob(3, 0b110, 2), 3/8))

# ---- classical Simon: pigeonhole and birthday numbers
check("Simon classical worst case n=3", 2**(3 - 1) + 1 == 5)
check("birthday 23 people", 1 - math.prod((365 - i) / 365 for i in range(23)) > 0.5)
check("birthday 22 people", 1 - math.prod((365 - i) / 365 for i in range(22)) < 0.5)
check("2^20 ~ 1e6, 2^50 ~ 1.1e15", abs(2**20 - 1.05e6) < 1e5 and abs(2**50 - 1.13e15) < 1e14)
# simulated classical collision search for n=16: queries until first collision is about 2^(n/2)
random.seed(1)
n = 16; sec = random.randrange(1, 2**n)
fn = lambda x: min(x, x ^ sec)
trials = []
for _ in range(200):
    seen = set(); q = 0
    while True:
        x = random.randrange(2**n); q += 1
        if fn(x) in seen and True: break
        seen.add(fn(x))
    trials.append(q)
mean = sum(trials) / len(trials)
check("collision search n=16 within factor 2 of 2^(n/2)=256", 128 < mean < 512)

print(f"{ok}/{ok+len(bad)} checks passed", "" if not bad else f"FAILED: {bad}")
