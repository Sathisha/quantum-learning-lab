"""Check every matrix and circuit on reference/qiskit-gates.html against Qiskit itself.

Run:  python quantum-foundations/reference/checks/qiskit-gates-check.py
Needs: pip install qiskit   (tested with Qiskit 2.x)

Each block prints OK or stops with an AssertionError naming what failed.
"""
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Operator, Statevector
from qiskit.circuit.library import QFTGate, UnitaryGate
from qiskit.transpiler import generate_preset_pass_manager

s2 = 1 / np.sqrt(2)
w8 = np.exp(1j * np.pi / 4)  # e^(i pi/4)


def op1(name, *params):
    qc = QuantumCircuit(1)
    getattr(qc, name)(*params, 0)
    return Operator(qc).data


def same(a, b, what, up_to_phase=False):
    a, b = np.asarray(a, complex), np.asarray(b, complex)
    if up_to_phase:
        k = np.flatnonzero(np.abs(b) > 1e-9)[0]
        ph = a.flat[k] / b.flat[k]
        assert abs(abs(ph) - 1) < 1e-9, what
        a = a / ph
    assert np.allclose(a, b, atol=1e-9), f"{what}\n{np.round(a, 3)}\n!=\n{np.round(b, 3)}"


# ---------- 1. One-qubit fixed gates ----------
I2 = np.eye(2)
X = np.array([[0, 1], [1, 0]])
Y = np.array([[0, -1j], [1j, 0]])
Z = np.array([[1, 0], [0, -1]])
H = s2 * np.array([[1, 1], [1, -1]])
S = [[1, 0], [0, 1j]]
T = [[1, 0], [0, w8]]
SX = 0.5 * np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]])
for name, m in [("id", I2), ("x", X), ("y", Y), ("z", Z), ("h", H), ("s", S), ("t", T), ("sx", SX)]:
    same(op1(name), m, name)
same(op1("sdg"), np.conj(np.array(S)).T, "sdg = S dagger")
same(op1("tdg"), np.conj(np.array(T)).T, "tdg = T dagger")
same(op1("sxdg"), np.conj(SX).T, "sxdg")
same(np.array(SX) @ SX, X, "SX squared is X")
same(np.array(S) @ S, Z, "S squared is Z")
same(np.array(T) @ T, S, "T squared is S")
print("1. one-qubit fixed gates OK")

# ---------- 2. Rotations and the general gate ----------
th, ph, la = 0.7, 1.1, -0.4
c, s = np.cos(th / 2), np.sin(th / 2)
same(op1("rx", th), [[c, -1j * s], [-1j * s, c]], "rx")
same(op1("ry", th), [[c, -s], [s, c]], "ry")
same(op1("rz", th), [[np.exp(-1j * th / 2), 0], [0, np.exp(1j * th / 2)]], "rz")
same(op1("p", th), [[1, 0], [0, np.exp(1j * th)]], "p")
same(op1("u", th, ph, la), [[c, -np.exp(1j * la) * s], [np.exp(1j * ph) * s, np.exp(1j * (ph + la)) * c]], "u")
same(op1("rz", th), op1("p", th), "rz equals p up to a global phase", up_to_phase=True)
same(op1("p", np.pi / 2), S, "p(pi/2) = S")
same(op1("p", np.pi / 4), T, "p(pi/4) = T")
same(op1("p", np.pi), Z, "p(pi) = Z")
same(op1("u", np.pi / 2, 0, np.pi), H, "u(pi/2, 0, pi) = H")
same(op1("ry", np.pi), Y, "ry(pi) = Y up to phase", up_to_phase=True)
print("2. rotations and U OK")

# ---------- 3. Two-qubit gates (textbook order: first qubit written on the left) ----------
# Textbook CNOT with the control written first is qc.cx(1, 0) in Qiskit, because Qiskit
# writes qubit 0 on the RIGHT of the ket |q1 q0>.
def op2(fn):
    qc = QuantumCircuit(2)
    fn(qc)
    return Operator(qc).data

CNOT_text = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]]
same(op2(lambda q: q.cx(1, 0)), CNOT_text, "cx(1,0) = textbook CNOT")
same(op2(lambda q: q.cz(0, 1)), np.diag([1, 1, 1, -1]), "cz")
same(op2(lambda q: q.cz(0, 1)), op2(lambda q: q.cz(1, 0)), "cz is symmetric")
same(op2(lambda q: q.cp(th, 0, 1)), np.diag([1, 1, 1, np.exp(1j * th)]), "cp")
same(op2(lambda q: q.swap(0, 1)), [[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], "swap")
same(op2(lambda q: q.iswap(0, 1)), [[1, 0, 0, 0], [0, 0, 1j, 0], [0, 1j, 0, 0], [0, 0, 0, 1]], "iswap")
same(op2(lambda q: q.rzz(th, 0, 1)), np.diag(np.exp(-1j * th / 2 * np.array([1, -1, -1, 1]))), "rzz")
same(op2(lambda q: q.cy(1, 0)), np.block([[np.eye(2), np.zeros((2, 2))], [np.zeros((2, 2)), Y]]), "cy(1,0)")
same(op2(lambda q: q.ch(1, 0)), np.block([[np.eye(2), np.zeros((2, 2))], [np.zeros((2, 2)), H]]), "ch(1,0)")
Ry = op1("ry", th)
same(op2(lambda q: q.cry(th, 1, 0)), np.block([[np.eye(2), np.zeros((2, 2))], [np.zeros((2, 2)), Ry]]), "cry(1,0)")
# Identities
same(op2(lambda q: (q.cx(0, 1), q.cx(1, 0), q.cx(0, 1))), op2(lambda q: q.swap(0, 1)), "SWAP = 3 CNOTs")
same(op2(lambda q: (q.h(1), q.cx(0, 1), q.h(1))), op2(lambda q: q.cz(0, 1)), "CZ = H CX H")
same(op2(lambda q: (q.h(0), q.h(1), q.cx(0, 1), q.h(0), q.h(1))), op2(lambda q: q.cx(1, 0)), "H x H flips CNOT direction")
print("3. two-qubit gates OK")

# ---------- 4. Three-qubit and multi-controlled ----------
def op3(fn, n=3):
    qc = QuantumCircuit(n)
    fn(qc)
    return Operator(qc).data

TOF = np.eye(8); TOF[[6, 7]] = TOF[[7, 6]]
same(op3(lambda q: q.ccx(2, 1, 0)), TOF, "ccx(2,1,0) = textbook Toffoli")
same(op3(lambda q: q.mcx([0, 1], 2)), op3(lambda q: q.ccx(0, 1, 2)), "mcx with 2 controls = ccx")
same(op3(lambda q: q.ccz(0, 1, 2)), np.diag([1] * 7 + [-1]), "ccz")
same(op3(lambda q: (q.h(2), q.ccx(0, 1, 2), q.h(2))), op3(lambda q: q.ccz(0, 1, 2)), "CCZ = H Toffoli H")
FRED = np.eye(8); FRED[[5, 6]] = FRED[[6, 5]]
same(op3(lambda q: q.cswap(2, 1, 0)), FRED, "cswap(2,1,0) = textbook Fredkin")
mc = QuantumCircuit(4); mc.mcx([0, 1, 2], 3)
v = Statevector.from_label("0111").evolve(mc)  # q0=q1=q2=1
assert np.isclose(abs(v.data[int("1111", 2)]), 1), "mcx 3 controls flips target"
print("4. three-qubit and multi-controlled OK")

# ---------- 5. Building your own gates ----------
g = UnitaryGate(H, label="myH")
qc = QuantumCircuit(1); qc.append(g, [0])
same(Operator(qc).data, H, "UnitaryGate")
qc = QuantumCircuit(1); qc.h(0); qc.s(0)
inv = qc.inverse()
same(Operator(inv).data, np.conj(Operator(qc).data).T, "inverse() is the dagger")
same(Operator(inv).data, H @ op1("sdg"),"inverse of (H then S) is S-dagger then H")
cS = QuantumCircuit(1); cS.s(0)
cSg = cS.to_gate(label="S").control(1)
q2 = QuantumCircuit(2); q2.append(cSg, [0, 1])
same(Operator(q2).data, op2(lambda q: q.cp(np.pi / 2, 0, 1)), "controlled S = cp(pi/2)")
pw = QuantumCircuit(1); pw.append(cS.to_gate().power(2), [0])
same(Operator(pw).data, Z, "S.power(2) = Z")
print("5. custom, inverse, control, power OK")

# ---------- 6. Recipes: entangled states ----------
def sv(qc):
    return Statevector.from_instruction(qc).data

def ket(n, amps):
    v = np.zeros(2 ** n, complex)
    for bits, a in amps.items():
        v[int(bits, 2)] = a
    return v

bell = {"00": (0, 0), "01": (1, 0), "10": (0, 1), "11": (1, 1)}
targets = {
    "00": ket(2, {"00": s2, "11": s2}),   # Phi+
    "01": ket(2, {"00": s2, "11": -s2}),  # Phi-  (Z on q0 after)
    "10": ket(2, {"01": s2, "10": s2}),   # Psi+  (X first on q1)
    "11": ket(2, {"01": s2, "10": -s2}),  # Psi-
}
for key, (z, x) in bell.items():
    qc = QuantumCircuit(2)
    if x: qc.x(1)
    if z: qc.x(0)
    qc.h(0); qc.cx(0, 1)
    same(sv(qc), targets[key], f"Bell from input |{key}>", up_to_phase=True)

ghz = ket(3, {"000": s2, "111": s2})
chain = QuantumCircuit(3); chain.h(0); chain.cx(0, 1); chain.cx(1, 2)
fan = QuantumCircuit(3); fan.h(0); fan.cx(0, 1); fan.cx(0, 2)
same(sv(chain), ghz, "GHZ chain")
same(sv(fan), ghz, "GHZ fan-out")
assert chain.depth() == fan.depth() == 3, "both GHZ versions have depth 3"
bad = QuantumCircuit(3); bad.h(0); bad.cx(1, 2); bad.cx(0, 1)
assert not np.allclose(sv(bad), ghz), "cx(1,2) before cx(0,1) must fail"

wst = QuantumCircuit(3)
wst.ry(2 * np.arccos(1 / np.sqrt(3)), 0)
wst.ch(0, 1)
wst.cx(1, 2); wst.cx(0, 1); wst.x(0)
same(sv(wst), ket(3, {"001": 1 / np.sqrt(3), "010": 1 / np.sqrt(3), "100": 1 / np.sqrt(3)}), "W state recipe")
print("6. Bell, GHZ (chain and fan-out), W OK")

# ---------- 7. Phase kickback ----------
kb = QuantumCircuit(2); kb.x(1); kb.h(0); kb.h(1); kb.cx(0, 1)
# control ends in |->, target stays |->
minus = s2 * np.array([1, -1])
same(sv(kb), np.kron(minus, minus), "kickback: control becomes |->")
print("7. phase kickback OK")

# ---------- 8. Teleportation with if_test, run on a simulator ----------
try:
    from qiskit_aer import AerSimulator
    have_aer = True
except ImportError:
    have_aer = False

tp = QuantumCircuit(3, 3)
tp.ry(1.2, 0)                 # the state to send
tp.h(1); tp.cx(1, 2)          # Bell pair between Alice (q1) and Bob (q2)
tp.cx(0, 1); tp.h(0)          # Alice's Bell measurement
tp.measure(0, 0); tp.measure(1, 1)
with tp.if_test((tp.clbits[1], 1)):
    tp.x(2)
with tp.if_test((tp.clbits[0], 1)):
    tp.z(2)
tp.ry(-1.2, 2)                # undo the preparation: Bob should now hold |0>
tp.measure(2, 2)
assert tp.count_ops().get("if_else", 0) == 2
if have_aer:
    counts = AerSimulator().run(transpile(tp, AerSimulator()), shots=2000, seed_simulator=7).result().get_counts()
    assert all(k[0] == "0" for k in counts), counts  # clbit 2 is leftmost
    print("8. teleportation with if_test OK (simulated, Bob always 0)")
else:
    print("8. teleportation with if_test builds OK (install qiskit-aer to also simulate it)")

# ---------- 9. measure, measure_all, barrier, reset ----------
m = QuantumCircuit(2); m.h(0); m.barrier(); m.measure_all()
assert m.num_clbits == 2 and m.count_ops()["measure"] == 2 and m.count_ops()["barrier"] == 2
r = QuantumCircuit(1, 1); r.x(0); r.reset(0)
assert r.count_ops()["reset"] == 1
print("9. measure, measure_all, barrier, reset OK")

# ---------- 10. QFT ----------
n = 3
N = 2 ** n
F = np.array([[np.exp(2j * np.pi * j * k / N) for k in range(N)] for j in range(N)]) / np.sqrt(N)
q = QuantumCircuit(n); q.append(QFTGate(n), range(n))
same(Operator(q).data, F, "QFTGate(3) = DFT matrix")
hand = QuantumCircuit(n)
for j in reversed(range(n)):
    hand.h(j)
    for k in reversed(range(j)):
        hand.cp(np.pi / 2 ** (j - k), k, j)
hand.swap(0, n - 1)
same(Operator(hand).data, F, "hand-built QFT (H, cp, final swap)")
qi = QuantumCircuit(n); qi.append(QFTGate(n).inverse(), range(n))
same(Operator(qi).data, np.conj(F).T, "inverse QFT")
print("10. QFT and inverse QFT OK")

# ---------- 11. Phase estimation skeleton: U = P(2 pi * 1/4), eigenvector |1> ----------
t = 3
pe = QuantumCircuit(t + 1)
pe.x(t)
pe.h(range(t))
phi = 1 / 4
for k in range(t):
    pe.cp(2 * np.pi * phi * 2 ** k, k, t)
pe.append(QFTGate(t).inverse(), range(t))
probs = Statevector.from_instruction(pe).probabilities_dict(qargs=list(range(t)))
best = max(probs, key=probs.get)
assert int(best, 2) / 2 ** t == phi and np.isclose(probs[best], 1), probs
print("11. phase estimation reads phi = 1/4 exactly OK")

# ---------- 12. Grover, 2 qubits, marked |11> ----------
gr = QuantumCircuit(2)
gr.h([0, 1])
gr.cz(0, 1)                    # oracle: flip the sign of |11>
gr.h([0, 1]); gr.x([0, 1]); gr.cz(0, 1); gr.x([0, 1]); gr.h([0, 1])  # diffuser
same(sv(gr), ket(2, {"11": 1}), "one Grover step finds |11>", up_to_phase=True)
print("12. Grover 2-qubit OK")

# ---------- 13. Compiling ----------
basis = ["rz", "sx", "x", "cx"]
line = [[0, 1], [1, 0], [1, 2], [2, 1]]
for lvl in range(4):
    out = transpile(fan, basis_gates=basis, coupling_map=line, optimization_level=lvl, seed_transpiler=1)
    assert set(out.count_ops()) <= set(basis), out.count_ops()
pm = generate_preset_pass_manager(optimization_level=2, basis_gates=basis, coupling_map=line, seed_transpiler=1)
out = pm.run(chain)
assert set(out.count_ops()) <= set(basis)
same(Statevector.from_instruction(out).probabilities(), Statevector.from_instruction(chain).probabilities(), "compiled GHZ keeps its probabilities")
hh = QuantumCircuit(1); hh.h(0)
hc = transpile(hh, basis_gates=basis, optimization_level=1)
same(Operator(hc).data, H, "H rebuilt from rz and sx", up_to_phase=True)
print("13. transpile and preset pass manager OK")

print("\nAll checks passed.")
