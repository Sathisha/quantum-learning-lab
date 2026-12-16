"""Verify the numbers on concept 30 and the additions to concept 25. NumPy only."""
import numpy as np
ok = n = 0
def check(name, cond):
    global ok, n; n += 1; ok += bool(cond)
    print("  ok  " if cond else "FAIL  ", name)
S = lambda th, k: np.sin((2*k+1)*th)**2
th = lambda p: np.arcsin(np.sqrt(p))
# concept 25
for N in (5, 16, 100):
    for q in range(N-1):
        check(f"classical bound N={N} q={q}", np.isclose(q/N + (N-q)/N/(N-q), (q+1)/N))
for N, t, k, lo, hi in [(1024,1,25,.999,1),(1024,4,12,.9998,1),(1024,4,25,0,.005),(2**20,1,804,.99999,1)]:
    check(f"N={N} t={t} k={k}", lo <= S(th(t/N), k) <= hi)
for N in (8, 64, 1024):
    for t in range(1, N//2):
        a = th(t/N); k = int(np.round(np.pi/(4*a)-.5))
        check(f"stopping guarantee N={N} t={t}", S(a, k) >= 1 - t/N - 1e-12)
a = .37; c, s = np.cos(2*a), np.sin(2*a)
check("D.Z is rotation by 2 theta", np.allclose(np.array([[c,s],[s,-c]]) @ np.diag([1,-1]), [[c,-s],[s,c]]))
v = np.full(16, .25); v[3] *= -1; w = 2*v.mean() - v
check("16-item mean 7/32", np.isclose(v.mean(), 7/32))
check("16-item marked 11/16", np.isclose(w[3], 11/16) and np.isclose(w[0], 3/16))
check("t=N/2 flat", all(np.isclose(S(np.pi/4, k), .5) for k in range(30)))
check("t=3N/4 one round -> 0", np.isclose(S(np.pi/3, 1), 0))
# concept 30
t1 = th(.01)
check("7 rounds 99.5%", round(100*S(t1,7),1) == 99.5)
check("15 rounds 0.13%", round(100*S(t1,15),2) == 0.13)
check("M=3 values", [round(100*S(t1,k),1) for k in range(3)] == [1.0, 8.8, 23.1])
check("M=3 average 10.9%", round(100*np.mean([S(t1,k) for k in range(3)]),1) == 10.9)
for p in np.linspace(.001, .75, 60):
    x = th(p); M0 = int(np.ceil(1/np.sin(2*x)))
    for M in range(M0, M0+40):
        P = np.mean([S(x,k) for k in range(M)])
        check(f"lemma closed form + bound p={p:.3f} M={M}", np.isclose(P, .5-np.sin(4*M*x)/(4*M*np.sin(2*x))) and P >= .25-1e-12) if M == M0 or M % 13 == 0 else None
check("804 rounds t=4 ~ 1e-6", S(th(4/2**20), 804) < 1e-5)
psi = np.array([.5, np.sqrt(3)/4, .25, 1/np.sqrt(2)]); g = np.array([0,1,1,0], bool)
Z = np.diag(np.where(g, -1, 1)); R = 2*np.outer(psi, psi) - np.eye(4)
u = R @ Z @ psi
check("worked example output", np.allclose(u, [0, np.sqrt(3)/2, .5, 0]))
check("second round -> 1/4", np.isclose(((R@Z@u)[g]**2).sum(), .25))
# exercises
check("ex1 79 rounds", round(np.pi/4*100) == 79)
check("ex2 0.625", np.isclose(np.mean([S(th(.25),k) for k in range(2)]), .625))
check("ex3 M=6", int(np.ceil(1/np.sin(2*t1))) == 6)
x = th(.05)
check("ex4 k=3", int(np.round(np.pi/(4*x)-.5)) == 3 and S(x,3) > .9999)
check("ex6 floor", abs(2**20/12 - 87400) < 100 and abs(np.pi/4*2**20 - 823600) < 100)
for N in (4, 16, 256):
    m = np.random.dirichlet(np.ones(N))
    check(f"Cauchy-Schwarz step N={N}", np.sqrt(m).sum() <= np.sqrt(N) + 1e-12)
print(f"\n{ok}/{n} checks passed"); raise SystemExit(ok != n)
