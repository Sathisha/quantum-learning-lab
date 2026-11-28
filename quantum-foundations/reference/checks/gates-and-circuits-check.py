"""Verify the worked results on the gates-and-circuits material: page 12 (rotation gates, Pauli algebra),
page 18 (multi-qubit gates and circuit identities) and page 19 (reversible logic and oracles)."""
import numpy as np
from functools import reduce
ok, bad = 0, []
def check(name, cond):
    global ok
    if cond: ok += 1
    else: bad.append(name)
C, s2 = np.allclose, np.sqrt(2)
kron = lambda *a: reduce(np.kron, a)
k0, k1 = np.array([1, 0]), np.array([0, 1]); kp, km = (k0+k1)/s2, (k0-k1)/s2; kpi, kmi = (k0+1j*k1)/s2, (k0-1j*k1)/s2
I = np.eye(2); X = np.array([[0, 1], [1, 0]]); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1])
H = np.array([[1, 1], [1, -1]])/s2; S = np.diag([1, 1j]); Sd = S.conj().T; T = np.diag([1, np.exp(1j*np.pi/4)])
P = lambda f: np.diag([1, np.exp(1j*f)])
Rx = lambda t: np.cos(t/2)*I - 1j*np.sin(t/2)*X
Ry = lambda t: np.cos(t/2)*I - 1j*np.sin(t/2)*Y
Rz = lambda t: np.cos(t/2)*I - 1j*np.sin(t/2)*Z
def equiv(A, B):                     # equal up to a global phase
    i = np.unravel_index(np.argmax(abs(B)), B.shape); ph = A[i]/B[i]
    return np.isclose(abs(ph), 1) and C(A, ph*B)
P0, P1 = np.diag([1, 0]), np.diag([0, 1])
# ---- 12 Pauli algebra, order, rotations ----
check("12 X²=Y²=Z²=I", all(C(M@M, I) for M in (X, Y, Z)))
check("12 XY=iZ, YZ=iX, ZX=iY", C(X@Y, 1j*Z) and C(Y@Z, 1j*X) and C(Z@X, 1j*Y))
check("12 anticommute", C(X@Z, -Z@X) and C(X@Y, -Y@X) and C(Y@Z, -Z@Y))
check("12 Y on basis", C(Y@k0, 1j*k1) and C(Y@k1, -1j*k0))
check("12 order: HS|0>=|+>, SH|0>=|+i>", C(H@S@k0, kp) and C(S@H@k0, kpi))
check("12 Rx = e^(-iθX/2)", all(C(Rx(t), np.cos(t/2)*I - 1j*np.sin(t/2)*X) for t in (0.3, 1.7)))
check("12 Ry matrix real", C(Ry(0.8), [[np.cos(.4), -np.sin(.4)], [np.sin(.4), np.cos(.4)]]))
check("12 Rz = e^(-iφ/2) P(φ)", C(Rz(0.9), np.exp(-0.45j)*P(0.9)))
check("12 Ry(θ)|0> real amplitudes", C(Ry(1.1)@k0, [np.cos(.55), np.sin(.55)]))
check("12 poll A,B,C same; D not", equiv(S, Rz(np.pi/2)) and equiv(Z, Rz(np.pi)) and equiv(X, Rx(np.pi)) and not equiv(H, Ry(np.pi/2)))
check("12 Rz(π)=-iZ, Rx(π)=-iX, Rz(π/2)=e^(-iπ/4)S", C(Rz(np.pi), -1j*Z) and C(Rx(np.pi), -1j*X) and C(Rz(np.pi/2), np.exp(-1j*np.pi/4)*S))
check("12 Ry(π/2)|1> = -|->, H|1> = |->", C(Ry(np.pi/2)@k1, -km) and C(H@k1, km))
check("12 H = X·Ry(π/2)", C(X@Ry(np.pi/2), H))
check("12 T = e^(iπ/8) diag(e^-iπ/8, e^iπ/8)", C(T, np.exp(1j*np.pi/8)*np.diag([np.exp(-1j*np.pi/8), np.exp(1j*np.pi/8)])))
check("12 H T|+>... qiskit statevector [0.707, 0.5+0.5j]", C(T@H@k0, [1/s2, 0.5+0.5j]))
# every 2x2 unitary = e^(iα) R_n(θ)
rng = np.random.default_rng(3); allrot = True
for _ in range(30):
    A = rng.normal(size=(2, 2)) + 1j*rng.normal(size=(2, 2)); U, _ = np.linalg.qr(A)
    a = np.angle(np.linalg.det(U))/2; V = np.exp(-1j*a)*U          # det V = 1
    c = V.trace().real/2; th = 2*np.arccos(np.clip(c, -1, 1))
    n = np.array([(V@X).trace(), (V@Y).trace(), (V@Z).trace()])*1j/2/np.sin(th/2)
    allrot &= np.allclose(n.imag, 0) and np.isclose(np.linalg.norm(n.real), 1) and C(V, np.cos(th/2)*I - 1j*np.sin(th/2)*(n.real[0]*X+n.real[1]*Y+n.real[2]*Z))
check("12 every U = e^(iα) R_n(θ)", allrot)
# ---- 18 multi-qubit gates ----
CX = kron(P0, I) + kron(P1, X); CX21 = kron(I, P0) + kron(X, P1); CZ = np.diag([1, 1, 1, -1])
check("18 CZ = P0⊗I+P1⊗Z = I⊗P0+Z⊗P1", C(CZ, kron(P0, I)+kron(P1, Z)) and C(CZ, kron(I, P0)+kron(Z, P1)))
check("18 CNOT = (I⊗H)CZ(I⊗H)", C(kron(I, H)@CZ@kron(I, H), CX))
U = Ry(0.7)@Rz(0.4); CU = kron(P0, I) + kron(P1, U)
check("18 CU block form", C(CU[:2, :2], I) and C(CU[2:, 2:], U) and C(CU[:2, 2:], 0))
w, V = np.linalg.eig(U); u = V[:, 0]; al, be = 0.6, 0.8j
check("18 kickback onto control", C(CU@np.kron(al*k0+be*k1, u), np.kron(al*k0+be*w[0]*k1, u)))
CP = lambda f: np.diag([1, 1, 1, np.exp(1j*f)]); SW = np.eye(4)[[0, 2, 1, 3]]
check("18 CP symmetric", C(SW@CP(0.7)@SW, CP(0.7)) and C(SW@CZ@SW, CZ))
TOF = kron(np.eye(4) - kron(P1, P1), I) + kron(P1, P1, X)
check("18 Toffoli swaps 110<->111 only", C(TOF, np.eye(8)[[0, 1, 2, 3, 4, 5, 7, 6]]))
open_ctrl = kron(X, I, I)@TOF@kron(X, I, I)
check("18 open control fires on 0", C(open_ctrl@np.eye(8)[2], np.eye(8)[3]) and C(open_ctrl@np.eye(8)[6], np.eye(8)[6]))
def meas(U, psi):                    # measure in basis {U|k>}: apply U†, then Z
    return np.abs(U.conj().T@psi)**2
check("18 Y basis via S† then H", C(S@H@k0, kpi) and C(S@H@k1, kmi) and C((H@Sd)@kpi, k0))
check("18 same state, three bases", C(meas(I, kp), [.5, .5]) and C(meas(H, kp), [1, 0]) and C(meas(S@H, kp), [.5, .5])
      and C(meas(I, kpi), [.5, .5]) and C(meas(H, kpi), [.5, .5]) and C(meas(S@H, kpi), [1, 0]))
# deferred measurement: H on q0, measure, classically controlled X on q1  vs  CNOT then measure
psi = CX@np.kron(H@k0, k0); quantum = np.abs(psi)**2
classical = np.zeros(4)
for m, pm in enumerate(np.abs(H@k0)**2): classical[2*m + m] += pm   # outcome m, then X^m on q1 from |0>
check("18 deferred measurement same stats", C(quantum, classical) and C(quantum, [.5, 0, 0, .5]))
check("18 one-wire identities", C(H@X@H, Z) and C(H@Z@H, X) and C(H@Y@H, -Y) and C(T@T, S) and C(S@S, Z) and C(S@Sd, I) and C(S@X@Sd, Y))
check("18 turn a CNOT round", C(kron(H, H)@CX@kron(H, H), CX21))
check("18 SWAP = three CNOTs", C(CX@CX21@CX, SW))
check("18 Pauli pushing", C(CX@kron(X, I)@CX, kron(X, X)) and C(CX@kron(I, Z)@CX, kron(Z, Z)) and C(CX@kron(I, X)@CX, kron(I, X)) and C(CX@kron(Z, I)@CX, kron(Z, I)))
# ---- 19 reversible logic ----
def run(gates, bits):                # classical reversible simulation; gate = (controls, target)
    b = list(bits)
    for ctr, t in gates:
        if all(b[c] for c in ctr): b[t] ^= 1
    return b
check("19 Toffoli is a permutation, self-inverse", C(TOF@TOF, np.eye(8)) and sorted(np.argmax(TOF, 0)) == list(range(8)))
FRED = np.eye(8)[[0, 1, 2, 3, 4, 6, 5, 7]]
check("19 Fredkin swaps x,y if c=1", C(FRED@FRED, np.eye(8)))
check("19 AND/NAND/OR from Toffoli", all(run([((0, 1), 2)], [a, b, 0])[2] == (a & b) and run([((0, 1), 2)], [a, b, 1])[2] == 1-(a & b)
                                         and run([((), 0), ((), 1), ((0, 1), 2), ((), 0), ((), 1)], [a, b, 1]) == [a, b, a | b] for a in (0, 1) for b in (0, 1)))
maj = [((0, 1), 3), ((0, 2), 3), ((1, 2), 3)]
check("19 majority by ESOP", all(run(maj, [x1, x2, x3, 0])[3] == int(x1+x2+x3 >= 2) for x1 in (0, 1) for x2 in (0, 1) for x3 in (0, 1)))
and3 = [((0, 1), 3), ((3, 2), 4), ((0, 1), 3)]
check("19 3-input AND, clean ancilla", all(run(and3, [a, b, c, 0, 0]) == [a, b, c, 0, a & b & c] for a in (0, 1) for b in (0, 1) for c in (0, 1)))
# garbage kills interference: Deutsch-Jozsa with g(x) = x left in a register
n = 2; N = 2**n; Hn = kron(*[H]*n)
for f in ({0: 0, 1: 1, 2: 0, 3: 1}, {x: 0 for x in range(N)}):
    clean = Hn@(np.array([(-1)**f[x] for x in range(N)])/2)
    garbage = np.zeros((N, N), complex)
    for x in range(N): garbage[:, x] += Hn[:, x]*(-1)**f[x]/2       # amplitude for (z, junk=x)
    pz = (np.abs(garbage)**2).sum(1)
    if f[1] == 0: check("19 constant: clean reads 0, garbage noise", np.isclose(abs(clean[0])**2, 1) and C(pz, [1/N]*N))
    else: check("19 balanced: garbage gives uniform noise", C(pz, [1/N]*N))
# phase oracle marking |101>: X on middle, CCZ, X on middle
CCZ = np.diag([1]*7 + [-1]); orc = kron(I, X, I)@CCZ@kron(I, X, I)
st = orc@kron(H, H, H)@np.eye(8)[0]
check("19 mark |101>", C(st, np.array([1, 1, 1, 1, 1, -1, 1, 1])/np.sqrt(8)))
check("19 V-chain counts", [(n-2, 2*n-3) for n in (3, 4, 10)] == [(1, 3), (2, 5), (8, 17)])
def adder(a, b):
    q = dict(a0=a & 1, b0=b & 1, c1=0, a1=a >> 1 & 1, b1=b >> 1 & 1, c2=0, a2=a >> 2 & 1, b2=b >> 2 & 1, s3=0)
    tof = cx = 0
    def T_(x, y, t):
        nonlocal tof; tof += 1; q[t] ^= q[x] & q[y]
    def C_(x, t):
        nonlocal cx; cx += 1; q[t] ^= q[x]
    T_('a0', 'b0', 'c1'); C_('a0', 'b0')
    for i, cin, cout in ((1, 'c1', 'c2'), (2, 'c2', 's3')):
        T_(f'a{i}', f'b{i}', cout); C_(f'a{i}', f'b{i}'); T_(f'b{i}', cin, cout); C_(cin, f'b{i}')
    return q['b0'] + 2*q['b1'] + 4*q['b2'] + 8*q['s3'], tof, cx, q
check("19 adder all 64 sums", all(adder(a, b)[0] == a+b for a in range(8) for b in range(8)))
r, tof, cx, q = adder(3, 4); check("19 3+4 = 7 with 5 Toffolis, 5 CNOTs", r == 7 and tof == 5 and cx == 5)
r, *_, q = adder(3, 5); check("19 3+5 = 8, carries c1 c2 s3 = 1", r == 8 and q['c1'] == q['c2'] == q['s3'] == 1)

# Toffoli from Clifford+T: 6 CNOT, 4 T, 3 T†, 2 H
Td = T.conj().T
def g1(M, w): return kron(*[M if i == w else I for i in range(3)])
def cx(c, t): return sum(kron(*[(Pc if i == c else (X if (i == t and Pc is P1) else I)) for i in range(3)]) for Pc in (P0, P1))
seq = [g1(H, 2), cx(1, 2), g1(Td, 2), cx(0, 2), g1(T, 2), cx(1, 2), g1(Td, 2), cx(0, 2), g1(T, 1), g1(T, 2), g1(H, 2), cx(0, 1), g1(T, 0), g1(Td, 1), cx(0, 1)]
Mtot = reduce(lambda A, B: B @ A, seq, np.eye(8))
check("19 Toffoli = 6 CX + 7 T-type + 2 H", C(Mtot, TOF))
print(f"{ok}/{ok+len(bad)} checks passed" + ("" if not bad else f"  FAILED: {bad}"))
