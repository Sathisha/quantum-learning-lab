"""Build quantum-foundations/practice/gates-and-algorithms.ipynb (python tools/build_practice_notebook.py).
Each exercise = (id, title, task markdown, stub code, solution code, check code).
Test that every worked solution passes: python tools/build_practice_notebook.py --solved --out /tmp/solved.ipynb, then run /tmp/solved.ipynb."""
import sys, nbformat as nbf
SOLVED = '--solved' in sys.argv
REPO = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else __import__('os').path.join(REPO, 'quantum-foundations', 'practice', 'gates-and-algorithms.ipynb')
SITE = 'https://sathisha.github.io/quantum-learning-lab/quantum-foundations/concepts/'
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md(f"""
# Practice: every gate and algorithm, in Python

**About 4–6 hours, in sittings of 30–45 minutes.** One notebook to practise everything on the site from gates to Grover by *building it yourself* in NumPy: write each gate as a matrix, wire gates into circuits, then code the protocols and algorithms and watch them work.

**How it works**
1. Run the **setup cell** first. It defines a tiny simulator toolkit (kets, `kron`, `on`, `controlled`, `probs`) and the checker.
2. Each exercise has a **task**, a **Your turn** cell with a function to fill in (it starts as `raise NotImplementedError`), and a **check** cell.
3. Run the check. ✅ means correct; ❌ shows what went wrong; ⏳ means not attempted yet. Nothing crashes, so you can skip around.
4. Stuck? Open the hidden **worked solution**, but only after trying. Then retype it rather than pasting.
5. The **scoreboard** at the end shows your progress. Re-run it any time.

**Conventions (the same as the site pages):** qubit 0 is the **leftmost** label and the **top** wire, so |q0 q1 q2⟩ and index = 4·q0 + 2·q1 + q2. Qiskit numbers the other way round, which Part 6 shows.

**Read alongside:** gates [12]({SITE}12-gates/), [18]({SITE}18-multi-qubit-gates/), [21]({SITE}21-universal-gates-and-costs/) · protocols [23]({SITE}23-teleportation-and-superdense-coding/) · algorithms [16]({SITE}16-deutsch-algorithm/), [19]({SITE}19-reversible-logic-and-oracles/), [20]({SITE}20-bernstein-vazirani-and-simon/), [22]({SITE}22-quantum-fourier-transform/), [24]({SITE}24-phase-estimation/), [25]({SITE}25-grover-search/).

| Part | What you build | Exercises |
|---|---|---|
| 1 | One-qubit gates: Paulis, H, S, T, SX, rotations, U(θ,φ,λ), Bloch vectors, ZYZ | 1.1–1.9 |
| 2 | Many qubits: `on`, `controlled`, CNOT/CZ/SWAP identities, Toffoli in Clifford+T, Rzz, iSWAP, Fredkin | 2.1–2.8 |
| 3 | Entanglement: Bell and GHZ states, the product test, measuring one qubit | 3.1–3.4 |
| 4 | Protocols: no-cloning, teleportation, superdense coding, CHSH | 4.1–4.4 |
| 5 | Algorithms: oracles, Deutsch–Jozsa, Bernstein–Vazirani, Simon, QFT, phase estimation, Grover | 5.1–5.9 |
| 6 | Optional: check your gates against Qiskit | 6.1 |
""")

code(r'''
# SETUP: run this first. Everything below uses these helpers.
import numpy as np, itertools as it
np.set_printoptions(precision=4, suppress=True)
rng = np.random.default_rng(2026)

# --- states -------------------------------------------------------------
def ket(bits):
    """ket('01') -> the basis vector |01> (qubit 0 is the LEFT character)."""
    v = np.zeros(2 ** len(bits), dtype=complex); v[int(bits, 2)] = 1; return v
ket0, ket1 = ket('0'), ket('1')
plus, minus = (ket0 + ket1) / np.sqrt(2), (ket0 - ket1) / np.sqrt(2)
plus_i, minus_i = (ket0 + 1j * ket1) / np.sqrt(2), (ket0 - 1j * ket1) / np.sqrt(2)
I2 = np.eye(2, dtype=complex)
P0, P1 = np.diag([1, 0]).astype(complex), np.diag([0, 1]).astype(complex)   # |0><0|, |1><1|

def kron(*ms):
    """kron(A, B, C) = A ⊗ B ⊗ C (works for vectors and matrices)."""
    out = np.array([[1]], dtype=complex) if np.ndim(ms[0]) == 2 else np.array([1], dtype=complex)
    for m in ms: out = np.kron(out, m)
    return out

def probs(state):
    """Measurement probabilities of every basis state, as a dict {'01': 0.5, ...} (zeros left out)."""
    n = int(np.log2(len(state)))
    return {format(i, f'0{n}b'): round(float(abs(a) ** 2), 6) for i, a in enumerate(state) if abs(a) ** 2 > 1e-9}

def same_up_to_phase(A, B, tol=1e-8):
    """True if A = e^(iα) B for some global phase α (works for states and matrices)."""
    A, B = np.asarray(A, complex), np.asarray(B, complex)
    i = np.unravel_index(np.argmax(abs(B)), B.shape)
    if abs(B[i]) < tol: return np.allclose(A, 0, atol=tol)
    ph = A[i] / B[i]
    return abs(abs(ph) - 1) < 1e-6 and np.allclose(A, ph * B, atol=tol)

def show(state, label='state'):
    """Pretty-print the non-zero amplitudes of a state."""
    n = int(np.log2(len(state)))
    terms = [f"{complex(np.round(a, 4))}|{format(i, f'0{n}b')}>" for i, a in enumerate(state) if abs(a) > 1e-9]
    print(f"{label} = " + "  +  ".join(terms))

# --- the checker ---------------------------------------------------------
RESULTS = {}
def check(name, test):
    """Run test(); it should return True or raise AssertionError with a message."""
    try:
        ok = test()
        if ok is False: raise AssertionError("returned False")
        RESULTS[name] = True;  print(f"✅ {name}: correct")
    except NotImplementedError:
        RESULTS[name] = None;  print(f"⏳ {name}: not attempted yet (fill in the Your turn cell, then run this again)")
    except NameError as e:
        RESULTS[name] = None;  print(f"⏳ {name}: needs an earlier exercise first ({e})")
    except AssertionError as e:
        RESULTS[name] = False; print(f"❌ {name}: {e}")
    except Exception as e:
        RESULTS[name] = False; print(f"❌ {name}: your code raised {type(e).__name__}: {e}")

def expect(cond, msg):
    if not cond: raise AssertionError(msg)
print("Setup done. Toolkit: ket, kron, probs, same_up_to_phase, show, check.")
''')

EX = []
def ex(eid, title, task, stub, sol, chk):
    EX.append(eid)
    md(f"### {eid} {title}\n\n{task.strip()}")
    code("# Your turn\n" + (sol.strip() if SOLVED else stub.strip()))
    md(f"<details>\n<summary><b>Show worked solution</b></summary>\n\n```python\n{sol.strip()}\n```\n\n</details>")
    code(chk.strip())

# =====================================================================
md(f"""
---
## Part 1 · One-qubit gates

A one-qubit gate is a 2×2 **unitary** matrix: U†U = I ("U dagger U is the identity"). Column j of the matrix is where the gate sends basis state |j⟩. Background: [page 12]({SITE}12-gates/) and [page 13]({SITE}13-one-qubit-big-picture/).

| Symbol | Say it | Means |
|---|---|---|
| U† | "U dagger" | conjugate transpose: `U.conj().T` |
| e^(iθ) | "e to the i theta" | `np.exp(1j*theta)`, the point at angle θ on the unit circle |
| Rx(θ) | "R x of theta" | turn the Bloch sphere by θ about the x axis |
| ≅ | "equal up to phase" | equal after multiplying by some e^(iα) |
""")

ex('1.1', 'Write the basic gates',
"""Fill in the matrices for **X, Y, Z, H, S, T** and **SX** (√X). Use `1j` for i. Reminders: S = diag(1, i), T = diag(1, e^(iπ/4)), SX = ½[[1+i, 1−i], [1−i, 1+i]].""",
'''
X = None   # [[0, 1], [1, 0]]
Y = None
Z = None
H = None
S = None
T = None
SX = None
''',
'''
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.array([[1, 0], [0, -1]], dtype=complex)
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
S = np.diag([1, 1j])
T = np.diag([1, np.exp(1j * np.pi / 4)])
SX = 0.5 * np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]])
''',
'''
def t11():
    for name in "X Y Z H S T SX".split():
        if globals().get(name) is None: raise NotImplementedError
    expect(np.allclose(X @ ket0, ket1), "X|0> should be |1>")
    expect(np.allclose(Y @ ket0, 1j * ket1), "Y|0> should be i|1>")
    expect(np.allclose(Z @ ket1, -ket1), "Z|1> should be -|1>")
    expect(np.allclose(H @ ket0, plus) and np.allclose(H @ ket1, minus), "H should send |0>,|1> to |+>,|->")
    expect(np.allclose(S @ S, Z), "S·S should be Z");  expect(np.allclose(T @ T, S), "T·T should be S")
    expect(np.allclose(SX @ SX, X), "SX·SX should be X")
    return True
check("1.1 basic gates", t11)
''')

ex('1.2', 'Test for unitarity',
"""Write `is_unitary(U)` that returns True when U†U = I (use `np.allclose`). Then predict: which of these are unitary? H, [[1, 1], [0, 1]] (a shear), (1/√2)[[1, i], [i, 1]], diag(1, 2).""",
'''
def is_unitary(U):
    raise NotImplementedError
''',
'''
def is_unitary(U):
    U = np.asarray(U, dtype=complex)
    return np.allclose(U.conj().T @ U, np.eye(len(U)))
''',
'''
def t12():
    expect(is_unitary(H) is True or is_unitary(H) == True, "H is unitary")
    expect(not is_unitary(np.array([[1, 1], [0, 1]])), "the shear [[1,1],[0,1]] is NOT unitary")
    expect(is_unitary(np.array([[1, 1j], [1j, 1]]) / np.sqrt(2)), "(1/√2)[[1,i],[i,1]] IS unitary")
    expect(not is_unitary(np.diag([1, 2])), "diag(1,2) stretches, so it is not unitary")
    expect(is_unitary(np.kron(H, S)), "should also work for 4×4 matrices")
    return True
check("1.2 is_unitary", t12)
''')

ex('1.3', 'Pauli algebra',
"""Fill in the dictionary with what each product equals, as a matrix expression using X, Y, Z, I2 and `1j`. For example `'XX': I2`. Work them out by hand first (XY = iZ is the pattern: cyclic order gives +i, reversed order gives −i).""",
'''
pauli_products = {
    'XX': None, 'XY': None, 'YX': None,
    'YZ': None, 'ZX': None, 'XZ': None,
    'HXH': None, 'HZH': None, 'HYH': None,
}
''',
'''
pauli_products = {
    'XX': I2, 'XY': 1j * Z, 'YX': -1j * Z,
    'YZ': 1j * X, 'ZX': 1j * Y, 'XZ': -1j * Y,
    'HXH': Z, 'HZH': X, 'HYH': -Y,
}
''',
'''
def t13():
    if any(v is None for v in pauli_products.values()): raise NotImplementedError
    G = {'X': X, 'Y': Y, 'Z': Z, 'H': H}
    for key, val in pauli_products.items():
        prod = np.eye(2)
        for ch in key: prod = prod @ G[ch]
        expect(np.allclose(prod, val), f"{key} is not what you wrote: it equals\\n{np.round(prod, 3)}")
    return True
check("1.3 Pauli algebra", t13)
''')

ex('1.4', 'Rotation gates',
"""Write `Rx(t)`, `Ry(t)`, `Rz(t)` using **R_σ(θ) = cos(θ/2)·I − i·sin(θ/2)·σ** for σ = X, Y, Z. Then answer in code: which rotation (up to phase) equals S? Store it in `S_as_rotation`.""",
'''
def Rx(t): raise NotImplementedError
def Ry(t): raise NotImplementedError
def Rz(t): raise NotImplementedError
S_as_rotation = None    # e.g. Rz(...)
''',
'''
def Rx(t): return np.cos(t / 2) * I2 - 1j * np.sin(t / 2) * X
def Ry(t): return np.cos(t / 2) * I2 - 1j * np.sin(t / 2) * Y
def Rz(t): return np.cos(t / 2) * I2 - 1j * np.sin(t / 2) * Z
S_as_rotation = Rz(np.pi / 2)      # S = e^(iπ/4) Rz(π/2)
''',
'''
def t14():
    expect(np.allclose(Rz(0.7), np.diag([np.exp(-0.35j), np.exp(0.35j)])), "Rz(θ) should be diag(e^(-iθ/2), e^(iθ/2))")
    expect(np.allclose(Rx(np.pi), -1j * X), "Rx(π) should be -iX")
    expect(np.allclose(Ry(np.pi / 2) @ ket0, plus), "Ry(π/2)|0> should be |+>")
    expect(np.allclose(Rx(2 * np.pi), -I2), "a full 2π turn gives -I (the famous minus sign)")
    if S_as_rotation is None: raise NotImplementedError
    expect(same_up_to_phase(S, S_as_rotation), "S_as_rotation is not S up to phase")
    return True
check("1.4 rotations", t14)
''')

ex('1.5', 'Every gate is a rotation: find the axis',
"""A unitary's eigenvectors sit at the two ends of its rotation axis on the Bloch sphere ([page 13]({SITE}13-one-qubit-big-picture/#eigen-axis)). Write `bloch_vector(psi)` returning (x, y, z) = (⟨ψ|X|ψ⟩, ⟨ψ|Y|ψ⟩, ⟨ψ|Z|ψ⟩) as real numbers. Then use `np.linalg.eig(H)` to find H's axis: store the Bloch vector of H's **+1** eigenvector in `H_axis`.""".replace('{SITE}', SITE),
'''
def bloch_vector(psi):
    raise NotImplementedError
H_axis = None
''',
'''
def bloch_vector(psi):
    psi = np.asarray(psi, complex) / np.linalg.norm(psi)
    return np.array([np.vdot(psi, P @ psi).real for P in (X, Y, Z)])
vals, vecs = np.linalg.eig(H)
H_axis = bloch_vector(vecs[:, np.argmin(abs(vals - 1))])    # ≈ (0.707, 0, 0.707)
''',
'''
def t15():
    expect(np.allclose(bloch_vector(ket0), [0, 0, 1]), "|0> is the north pole (0,0,1)")
    expect(np.allclose(bloch_vector(minus), [-1, 0, 0]), "|-> is (-1,0,0)")
    expect(np.allclose(bloch_vector(plus_i), [0, 1, 0]), "|+i> is (0,1,0)")
    if H_axis is None: raise NotImplementedError
    expect(np.allclose(H_axis, [1 / np.sqrt(2), 0, 1 / np.sqrt(2)]), "H's axis is halfway between x and z: (1/√2, 0, 1/√2)")
    return True
check("1.5 Bloch vectors and H's axis", t15)
''')

ex('1.6', 'The general gate U(θ, φ, λ)',
"""Write `U3(theta, phi, lam)` = [[cos(θ/2), −e^(iλ) sin(θ/2)], [e^(iφ) sin(θ/2), e^(i(φ+λ)) cos(θ/2)]] (Qiskit's `u` gate). Then find angles that make **H**, **X** and **S** exactly, and store them as tuples.""",
'''
def U3(theta, phi, lam):
    raise NotImplementedError
angles_H = None   # (theta, phi, lam)
angles_X = None
angles_S = None
''',
'''
def U3(theta, phi, lam):
    c, s = np.cos(theta / 2), np.sin(theta / 2)
    return np.array([[c, -np.exp(1j * lam) * s], [np.exp(1j * phi) * s, np.exp(1j * (phi + lam)) * c]])
angles_H = (np.pi / 2, 0, np.pi)
angles_X = (np.pi, 0, np.pi)
angles_S = (0, 0, np.pi / 2)
''',
'''
def t16():
    expect(np.allclose(U3(0.9, 0, 0), Ry(0.9)), "U3(θ,0,0) should be Ry(θ)")
    expect(is_unitary(U3(0.3, 1.1, -0.7)), "U3 should be unitary for any angles")
    if None in (angles_H, angles_X, angles_S): raise NotImplementedError
    expect(np.allclose(U3(*angles_H), H), f"U3{angles_H} is not H")
    expect(np.allclose(U3(*angles_X), X), f"U3{angles_X} is not X")
    expect(np.allclose(U3(*angles_S), S), f"U3{angles_S} is not S")
    return True
check("1.6 U(θ,φ,λ)", t16)
''')

ex('1.7', 'Hardware gates: H from Rz and SX',
"""IBM chips only have Rz, SX and X. Check by computing that **H ≅ Rz(π/2) · SX · Rz(π/2)** (equal up to phase), and find the global phase α with H = e^(iα)·Rz(π/2)·SX·Rz(π/2). Store α in `alpha` (in radians, between −π and π).""",
'''
alpha = None
''',
'''
M = Rz(np.pi / 2) @ SX @ Rz(np.pi / 2)
print("equal up to phase?", same_up_to_phase(H, M))
alpha = np.angle(H[0, 0] / M[0, 0])        # π/4
''',
'''
def t17():
    if alpha is None: raise NotImplementedError
    expect(np.allclose(H, np.exp(1j * alpha) * Rz(np.pi / 2) @ SX @ Rz(np.pi / 2)), f"e^(i·{alpha:.4f}) · Rz SX Rz is not H")
    return True
check("1.7 H on IBM hardware", t17)
''')

ex('1.8', 'Measuring in another basis',
"""Hardware only measures Z. To measure in a basis {|b0⟩, |b1⟩}, apply the gate that sends |b0⟩ → |0⟩ and |b1⟩ → |1⟩, then measure. Write `prob_in_basis(psi, basis)` for basis `'Z'`, `'X'` or `'Y'`, returning [P(first), P(second)]. (Rotation before measuring: X basis → H; Y basis → S† then H.)""",
'''
def prob_in_basis(psi, basis):
    raise NotImplementedError
''',
'''
def prob_in_basis(psi, basis):
    U = {'Z': I2, 'X': H, 'Y': H @ S.conj().T}[basis]    # S† first, then H
    out = U @ psi
    return [abs(out[0]) ** 2, abs(out[1]) ** 2]
''',
'''
def t18():
    expect(np.allclose(prob_in_basis(plus, 'X'), [1, 0]), "|+> in the X basis is certainly +")
    expect(np.allclose(prob_in_basis(plus, 'Z'), [.5, .5]), "|+> in the Z basis is 50/50")
    expect(np.allclose(prob_in_basis(minus_i, 'Y'), [0, 1]), "|-i> in the Y basis is certainly -i")
    psi = np.array([np.sqrt(3) / 2, 0.5])
    expect(np.isclose(prob_in_basis(psi, 'X')[0], (2 + np.sqrt(3)) / 4), "√3/2|0>+½|1> gives P(+) ≈ 0.933")
    return True
check("1.8 measuring in X, Y, Z", t18)
''')

ex('1.9', 'Stretch: ZYZ decomposition',
"""Every one-qubit unitary is U = e^(iα) Rz(β) Ry(γ) Rz(δ) ([page 21]({SITE}21-universal-gates-and-costs/#zyz)). Write `zyz(U)` returning (alpha, beta, gamma, delta). Hint: divide out the phase so det = 1; then |U₀₀| = cos(γ/2), and the angles of U₁₁ and U₁₀ give (β+δ)/2 and (β−δ)/2.""".replace('{SITE}', SITE),
'''
def zyz(U):
    raise NotImplementedError
''',
'''
def zyz(U):
    U = np.asarray(U, complex)
    alpha = np.angle(np.linalg.det(U)) / 2
    V = U * np.exp(-1j * alpha)                      # now det V = 1
    gamma = 2 * np.arctan2(abs(V[1, 0]), abs(V[0, 0]))
    s = np.angle(V[1, 1]) if abs(V[1, 1]) > 1e-12 else 0.0   # (β+δ)/2
    d = np.angle(V[1, 0]) if abs(V[1, 0]) > 1e-12 else 0.0   # (β−δ)/2
    return alpha, s + d, gamma, s - d
''',
'''
def t19():
    for U in [H, T, SX, U3(1.0, 2.0, -0.5), Rx(0.3) @ Ry(1.2)]:
        a, b, g, d = zyz(U)
        expect(np.allclose(np.exp(1j * a) * Rz(b) @ Ry(g) @ Rz(d), U), f"zyz failed to rebuild\\n{np.round(U, 3)}")
    return True
check("1.9 ZYZ decomposition", t19)
''')

# =====================================================================
md(f"""
---
## Part 2 · Gates on many qubits

With n qubits the state has 2ⁿ amplitudes, and a gate on one qubit k is I ⊗ … ⊗ U ⊗ … ⊗ I with U in slot k. Controlled gates: **CU = P₀ ⊗ I + P₁ ⊗ U** ("if the control is 0 do nothing, if 1 apply U"). Background: [page 14]({SITE}14-tensor-products/), [page 18]({SITE}18-multi-qubit-gates/), [page 19]({SITE}19-reversible-logic-and-oracles/).

| Symbol | Say it | Means |
|---|---|---|
| A ⊗ B | "A tensor B" | `np.kron(A, B)`: A on the top qubit, B on the next |
| P₀, P₁ | "P nought, P one" | the projectors \\|0⟩⟨0\\| and \\|1⟩⟨1\\| |
| CNOT(c→t) | "CNOT from c to t" | flip qubit t when qubit c is 1 |
""")

ex('2.1', 'Put a gate on one wire: `on(U, k, n)`',
"""Write `on(U, k, n)`: the 2ⁿ×2ⁿ matrix that applies the one-qubit gate U to qubit k of n (qubit 0 = leftmost). Use `kron` with a list of I2's where slot k is U.""",
'''
def on(U, k, n):
    raise NotImplementedError
''',
'''
def on(U, k, n):
    mats = [I2] * n
    mats[k] = U
    return kron(*mats)
''',
'''
def t21():
    expect(on(X, 0, 3).shape == (8, 8), "on(X,0,3) should be 8×8")
    expect(np.allclose(on(X, 0, 3) @ ket('000'), ket('100')), "X on qubit 0 of |000> gives |100>")
    expect(np.allclose(on(X, 2, 3) @ ket('000'), ket('001')), "X on qubit 2 of |000> gives |001>")
    expect(np.allclose(on(H, 1, 2) @ ket('00'), kron(ket0, plus)), "H on qubit 1 gives |0>|+>")
    return True
check("2.1 on(U, k, n)", t21)
''')

ex('2.2', 'Controlled gates: `controlled(U, c, t, n)`',
"""Write `controlled(U, c, t, n)` = (P₀ on wire c) + (P₁ on wire c and U on wire t). Then build `CNOT = controlled(X, 0, 1, 2)` and `CZ = controlled(Z, 0, 1, 2)`.""",
'''
def controlled(U, c, t, n):
    raise NotImplementedError
CNOT = None
CZ = None
''',
'''
def controlled(U, c, t, n):
    a = [I2] * n; b = [I2] * n
    a[c] = P0
    b[c] = P1; b[t] = U
    return kron(*a) + kron(*b)
CNOT = controlled(X, 0, 1, 2)
CZ = controlled(Z, 0, 1, 2)
''',
'''
def t22():
    if CNOT is None or CZ is None: raise NotImplementedError
    expect(np.allclose(CNOT @ ket('10'), ket('11')), "CNOT|10> should be |11>")
    expect(np.allclose(CNOT @ ket('01'), ket('01')), "CNOT|01> should stay |01>")
    expect(np.allclose(CZ, np.diag([1, 1, 1, -1])), "CZ should be diag(1,1,1,-1)")
    expect(np.allclose(controlled(X, 2, 0, 3) @ ket('001'), ket('101')), "control on qubit 2, target qubit 0")
    return True
check("2.2 controlled", t22)
''')

ex('2.3', 'Circuit identities',
"""Prove each identity by building both sides as matrices. Store True/False results in the dictionary (each should come out True). Build `SWAP` yourself as a permutation matrix first.
- `cnot_from_cz`: CNOT = (I⊗H) · CZ · (I⊗H)
- `cz_symmetric`: CZ with control 0 equals CZ with control 1
- `swap_3cnots`: SWAP = CNOT(0→1) · CNOT(1→0) · CNOT(0→1)
- `turn_round`: (H⊗H) · CNOT(0→1) · (H⊗H) = CNOT(1→0)
- `kickback`: CNOT on |−⟩|−⟩ gives |+⟩|−⟩ (the control changes!)""",
'''
SWAP = None
identities = {'cnot_from_cz': None, 'cz_symmetric': None, 'swap_3cnots': None,
              'turn_round': None, 'kickback': None}
''',
'''
SWAP = np.eye(4)[[0, 2, 1, 3]]
C01, C10 = controlled(X, 0, 1, 2), controlled(X, 1, 0, 2)
HH = kron(H, H)
identities = {
    'cnot_from_cz': np.allclose(CNOT, kron(I2, H) @ CZ @ kron(I2, H)),
    'cz_symmetric': np.allclose(controlled(Z, 0, 1, 2), controlled(Z, 1, 0, 2)),
    'swap_3cnots': np.allclose(SWAP, C01 @ C10 @ C01),
    'turn_round': np.allclose(HH @ C01 @ HH, C10),
    'kickback': np.allclose(CNOT @ kron(minus, minus), kron(plus, minus)),
}
print(identities)
''',
'''
def t23():
    if SWAP is None or None in identities.values(): raise NotImplementedError
    expect(np.allclose(SWAP @ ket('01'), ket('10')), "SWAP|01> should be |10>")
    for k, v in identities.items(): expect(v == True, f"identity '{k}' came out False: check both sides")
    return True
check("2.3 circuit identities", t23)
''')

ex('2.4', 'Toffoli, and Toffoli in Clifford + T',
"""(a) Build `TOFFOLI` (CCX on 3 qubits, controls 0 and 1, target 2) as an 8×8 permutation. (b) The standard Clifford+T circuit below is a Toffoli. Build it with `on` and `controlled` and check it matches (exactly, not just up to phase). Count its T and T† gates in `t_count`.

`H(2) · CX(1→2) · T†(2) · CX(0→2) · T(2) · CX(1→2) · T†(2) · CX(0→2) · T(1) · T(2) · H(2) · CX(0→1) · T(0) · T†(1) · CX(0→1)` (read left to right = time order).""",
'''
TOFFOLI = None
toffoli_circuit = None   # the 8×8 product of the gates above
t_count = None
''',
'''
TOFFOLI = np.eye(8)[[0, 1, 2, 3, 4, 5, 7, 6]]
Td = T.conj().T
seq = [on(H, 2, 3), controlled(X, 1, 2, 3), on(Td, 2, 3), controlled(X, 0, 2, 3), on(T, 2, 3),
       controlled(X, 1, 2, 3), on(Td, 2, 3), controlled(X, 0, 2, 3), on(T, 1, 3), on(T, 2, 3),
       on(H, 2, 3), controlled(X, 0, 1, 3), on(T, 0, 3), on(Td, 1, 3), controlled(X, 0, 1, 3)]
toffoli_circuit = np.eye(8)
for g in seq: toffoli_circuit = g @ toffoli_circuit      # later gates multiply on the LEFT
t_count = 7
''',
'''
def t24():
    if TOFFOLI is None or toffoli_circuit is None or t_count is None: raise NotImplementedError
    expect(np.allclose(TOFFOLI @ ket('110'), ket('111')), "Toffoli|110> should be |111>")
    expect(np.allclose(TOFFOLI @ ket('100'), ket('100')), "Toffoli|100> should stay |100>")
    expect(np.allclose(toffoli_circuit, TOFFOLI), "your Clifford+T product is not the Toffoli: is the multiplication order right?")
    expect(t_count == 7, "count T and T† again: there are 7")
    return True
check("2.4 Toffoli", t24)
''')

ex('2.5', 'Two-qubit rotations: Rzz',
"""Rzz(θ) = e^(−iθ Z⊗Z/2) is diagonal: e^(−iθ/2) where the bits agree and e^(+iθ/2) where they differ. Write `Rzz(t)` as a diagonal matrix, then check that it equals CNOT · (I⊗Rz(θ)) · CNOT. Store the check in `rzz_ok`.""",
'''
def Rzz(t):
    raise NotImplementedError
rzz_ok = None
''',
'''
def Rzz(t):
    return np.diag(np.exp(-1j * t / 2 * np.array([1, -1, -1, 1])))
rzz_ok = all(np.allclose(Rzz(t), CNOT @ kron(I2, Rz(t)) @ CNOT) for t in (0.3, 1.0, np.pi))
''',
'''
def t25():
    expect(np.allclose(Rzz(np.pi), -1j * kron(Z, Z)), "Rzz(π) should be -i Z⊗Z")
    if rzz_ok is None: raise NotImplementedError
    expect(rzz_ok == True, "Rzz(θ) should equal CNOT (I⊗Rz(θ)) CNOT")
    return True
check("2.5 Rzz", t25)
''')

ex('2.6', 'iSWAP',
"""iSWAP sends |01⟩ → i|10⟩ and |10⟩ → i|01⟩ and leaves |00⟩, |11⟩ alone. Build `ISWAP`, check that ISWAP² = Z⊗Z, and compute `ISWAP @ kron(plus, ket0)`: where did the |+⟩ go? Store the output in `iswap_out`.""",
'''
ISWAP = None
iswap_out = None
''',
'''
ISWAP = np.array([[1, 0, 0, 0], [0, 0, 1j, 0], [0, 1j, 0, 0], [0, 0, 0, 1]])
print("ISWAP² = Z⊗Z ?", np.allclose(ISWAP @ ISWAP, kron(Z, Z)))
iswap_out = ISWAP @ kron(plus, ket0)
show(iswap_out, "iSWAP |+>|0>")        # = |0> ⊗ |+i>: moved to qubit 1, with a phase
''',
'''
def t26():
    if ISWAP is None or iswap_out is None: raise NotImplementedError
    expect(is_unitary(ISWAP), "ISWAP must be unitary")
    expect(np.allclose(ISWAP @ ISWAP, kron(Z, Z)), "ISWAP² should be Z⊗Z")
    expect(np.allclose(iswap_out, kron(ket0, plus_i)), "iSWAP|+>|0> should be |0>|+i>")
    return True
check("2.6 iSWAP", t26)
''')

ex('2.7', 'Fredkin and the swap test',
"""(a) Build `FREDKIN` (controlled SWAP: control 0, swaps qubits 1 and 2) and check it equals CX(2→1) · Toffoli · CX(2→1). (b) The **swap test**: start |0⟩|a⟩|b⟩, H on qubit 0, Fredkin, H on qubit 0, measure qubit 0. Write `swap_test(a, b)` returning P(qubit 0 = 0). It should equal (1 + |⟨a|b⟩|²)/2.""",
'''
FREDKIN = None
def swap_test(a, b):
    raise NotImplementedError
''',
'''
FREDKIN = np.eye(8)[[0, 1, 2, 3, 4, 6, 5, 7]]
C21 = controlled(X, 2, 1, 3)
print("Fredkin = CX(2→1) Toffoli CX(2→1)?", np.allclose(FREDKIN, C21 @ TOFFOLI @ C21))
def swap_test(a, b):
    state = kron(ket0, a, b)
    state = on(H, 0, 3) @ FREDKIN @ on(H, 0, 3) @ state
    return float(np.sum(abs(state[:4]) ** 2))       # first half of the amplitudes = qubit 0 is 0
''',
'''
def t27():
    if FREDKIN is None: raise NotImplementedError
    expect(np.allclose(FREDKIN @ ket('101'), ket('110')), "Fredkin|101> should be |110>")
    expect(np.allclose(FREDKIN, controlled(X, 2, 1, 3) @ TOFFOLI @ controlled(X, 2, 1, 3)), "Fredkin should be CX(2→1) Toffoli CX(2→1)")
    for a, b in [(ket0, ket0), (ket0, ket1), (plus, ket0), (plus_i, minus)]:
        expect(np.isclose(swap_test(a, b), (1 + abs(np.vdot(a, b)) ** 2) / 2), "swap_test should give (1+|<a|b>|²)/2")
    return True
check("2.7 Fredkin and swap test", t27)
''')

ex('2.8', 'Stretch: count gates in a reversible adder',
"""A **half adder** computes sum = a ⊕ b and carry = a·b, reversibly: start |a⟩|b⟩|0⟩, apply Toffoli(0,1→2) then CNOT(0→1). Then qubit 1 holds the sum and qubit 2 the carry. Write `half_adder()` returning the 8×8 matrix, and fill `table` with (sum, carry) for each of the four inputs ab = 00, 01, 10, 11, read off by simulation.""",
'''
def half_adder():
    raise NotImplementedError
table = None    # {'00': (sum, carry), '01': ..., '10': ..., '11': ...}
''',
'''
def half_adder():
    return controlled(X, 0, 1, 3) @ TOFFOLI
table = {}
for ab in ['00', '01', '10', '11']:
    out = list(probs(half_adder() @ ket(ab + '0')))[0]      # a single basis state comes out
    table[ab] = (int(out[1]), int(out[2]))
print(table)
''',
'''
def t28():
    if table is None: raise NotImplementedError
    expect(is_unitary(half_adder()), "the adder must be reversible (unitary)")
    expect(table == {'00': (0, 0), '01': (1, 0), '10': (1, 0), '11': (0, 1)}, f"table {table} is wrong: 1+1 = 10 in binary")
    return True
check("2.8 half adder", t28)
''')

# =====================================================================
md(f"""
---
## Part 3 · Entanglement

A two-qubit state a|00⟩ + b|01⟩ + c|10⟩ + d|11⟩ is a **product** (unentangled) exactly when ad − bc = 0. For more qubits, reshape and look at the rank. Background: [page 14]({SITE}14-tensor-products/#product-vs-entangled), [page 15]({SITE}15-entanglement-and-qiskit/).
""")

ex('3.1', 'Make all four Bell states',
"""Write `bell(name)` for name in 'Phi+', 'Phi-', 'Psi+', 'Psi-' by running a circuit: start from the right basis state, H on qubit 0, then CNOT(0→1). Which input gives which Bell state? (Φ± = (|00⟩ ± |11⟩)/√2, Ψ± = (|01⟩ ± |10⟩)/√2.)""",
'''
def bell(name):
    raise NotImplementedError
''',
'''
def bell(name):
    start = {'Phi+': '00', 'Psi+': '01', 'Phi-': '10', 'Psi-': '11'}[name]
    return CNOT @ on(H, 0, 2) @ ket(start)
''',
'''
def t31():
    r = 1 / np.sqrt(2)
    want = {'Phi+': r * (ket('00') + ket('11')), 'Phi-': r * (ket('00') - ket('11')),
            'Psi+': r * (ket('01') + ket('10')), 'Psi-': r * (ket('01') - ket('10'))}
    for k, v in want.items():
        expect(same_up_to_phase(bell(k), v), f"bell('{k}') is wrong: got {probs(bell(k))}")
    return True
check("3.1 Bell states", t31)
''')

ex('3.2', 'GHZ and W',
"""(a) Write `ghz(n)`: H on qubit 0, then a chain of CNOTs (0→1, 1→2, …). (b) Build the W state (|001⟩ + |010⟩ + |100⟩)/√3 directly as a vector in `W`.""",
'''
def ghz(n):
    raise NotImplementedError
W = None
''',
'''
def ghz(n):
    state = on(H, 0, n) @ ket('0' * n)
    for q in range(n - 1):
        state = controlled(X, q, q + 1, n) @ state
    return state
W = (ket('001') + ket('010') + ket('100')) / np.sqrt(3)
''',
'''
def t32():
    expect(np.allclose(ghz(3), (ket('000') + ket('111')) / np.sqrt(2)), "ghz(3) should be (|000>+|111>)/√2")
    expect(probs(ghz(5)) == {'00000': 0.5, '11111': 0.5}, "ghz(5) should only give 00000 or 11111")
    if W is None: raise NotImplementedError
    expect(np.isclose(np.linalg.norm(W), 1) and len(probs(W)) == 3, "W should have three equal terms")
    return True
check("3.2 GHZ and W", t32)
''')

ex('3.3', 'Is it entangled?',
"""Write `is_product(state)` for two-qubit states, using the test ad − bc = 0. Then the general version `schmidt_rank(state, k)`: reshape the 2ⁿ vector to a (2ᵏ × 2ⁿ⁻ᵏ) matrix and count its non-zero singular values (`np.linalg.svd`). Rank 1 = no entanglement between the first k qubits and the rest.""",
'''
def is_product(state):
    raise NotImplementedError
def schmidt_rank(state, k):
    raise NotImplementedError
''',
'''
def is_product(state):
    a, b, c, d = state
    return bool(abs(a * d - b * c) < 1e-9)
def schmidt_rank(state, k):
    n = int(np.log2(len(state)))
    sv = np.linalg.svd(np.asarray(state).reshape(2 ** k, 2 ** (n - k)), compute_uv=False)
    return int(np.sum(sv > 1e-9))
''',
'''
def t33():
    expect(is_product(kron(plus, minus)) == True, "|+>|-> is a product")
    expect(is_product(bell('Phi+')) == False, "a Bell state is entangled")
    expect(is_product(np.array([1, 1, -1, -1]) / 2) == True, "½(|00>+|01>-|10>-|11>) = |->|+> is a product")
    expect(schmidt_rank(ghz(3), 1) == 2, "GHZ: qubit 0 is entangled with the rest (rank 2)")
    expect(schmidt_rank(kron(plus, ghz(2)), 1) == 1, "|+>⊗Bell: qubit 0 is NOT entangled with the rest")
    return True
check("3.3 entanglement tests", t33)
''')

ex('3.4', 'Measure one qubit, keep the rest',
"""Write `measure_first(state)` returning a dict {outcome: (probability, leftover state)} for measuring qubit 0 only. (Split the vector into its first and second halves; each half, normalised, is the leftover.) Compare GHZ with W: which one stays entangled after measuring qubit 0 = 0?""",
'''
def measure_first(state):
    raise NotImplementedError
''',
'''
def measure_first(state):
    half = len(state) // 2
    out = {}
    for bit, part in (('0', state[:half]), ('1', state[half:])):
        p = float(np.sum(abs(part) ** 2))
        if p > 1e-12: out[bit] = (p, part / np.sqrt(p))
    return out
for name, st in (('GHZ', ghz(3)), ('W', W)):
    p, rest = measure_first(st)['0']
    print(f"{name}: P(0) = {p:.3f}, leftover entangled? {not is_product(rest)}")
''',
'''
def t34():
    m = measure_first(ghz(3))
    expect(np.isclose(m['0'][0], .5) and np.allclose(m['0'][1], ket('00')), "GHZ, outcome 0: P = ½, leftover |00>")
    w0 = measure_first(W)['0']
    expect(np.isclose(w0[0], 2 / 3), "W, outcome 0: P = 2/3")
    expect(np.allclose(w0[1], (ket('01') + ket('10')) / np.sqrt(2)), "W leftover should be (|01>+|10>)/√2: still entangled")
    return True
check("3.4 measuring one qubit", t34)
''')

# =====================================================================
md(f"""
---
## Part 4 · Protocols

A shared Bell pair is a resource. Background: [page 23]({SITE}23-teleportation-and-superdense-coding/).
""")

ex('4.1', 'No-cloning: try to copy with a CNOT',
"""CNOT copies basis states: |x⟩|0⟩ → |x⟩|x⟩. Write `cnot_copy(psi)` = CNOT · (|ψ⟩⊗|0⟩) and compare it with the real copy |ψ⟩⊗|ψ⟩ for |0⟩, |1⟩, |+⟩. Store in `copies_ok` a dict {'0': bool, '1': bool, '+': bool} saying whether the copy worked.""",
'''
def cnot_copy(psi):
    raise NotImplementedError
copies_ok = None
''',
'''
def cnot_copy(psi):
    return CNOT @ kron(psi, ket0)
copies_ok = {k: bool(np.allclose(cnot_copy(v), kron(v, v))) for k, v in (('0', ket0), ('1', ket1), ('+', plus))}
print(copies_ok)                        # |+> becomes a Bell pair, not |+>|+>
''',
'''
def t41():
    if copies_ok is None: raise NotImplementedError
    expect(copies_ok == {'0': True, '1': True, '+': False}, f"got {copies_ok}: CNOT copies 0 and 1 only")
    expect(np.allclose(cnot_copy(plus), bell('Phi+')), "CNOT(|+>|0>) is the Bell state Φ+")
    return True
check("4.1 no-cloning", t41)
''')

ex('4.2', 'Teleportation, all four branches',
"""Write `teleport(psi)` that runs the protocol on |ψ⟩|0⟩|0⟩: make a Bell pair on qubits 1, 2; Alice does CNOT(0→1) then H(0). Then, **for each outcome m₀m₁**, take Bob's qubit (the amplitudes with q0 = m₀, q1 = m₁, times 2), apply X if m₁ = 1 then Z if m₀ = 1. Return a dict {'00': (probability, Bob's fixed state), ...}.""",
'''
def teleport(psi):
    raise NotImplementedError
''',
'''
def teleport(psi):
    state = kron(psi, ket0, ket0)
    state = controlled(X, 1, 2, 3) @ on(H, 1, 3) @ state          # Bell pair on 1, 2
    state = on(H, 0, 3) @ controlled(X, 0, 1, 3) @ state          # Alice
    out = {}
    for m0, m1 in it.product((0, 1), repeat=2):
        bob = state.reshape(2, 2, 2)[m0, m1]                      # amplitudes with q0=m0, q1=m1
        p = float(np.sum(abs(bob) ** 2))
        bob = bob / np.sqrt(p)
        if m1: bob = X @ bob
        if m0: bob = Z @ bob
        out[f"{m0}{m1}"] = (p, bob)
    return out
''',
'''
def t42():
    for trial in range(4):
        v = rng.normal(size=2) + 1j * rng.normal(size=2); v /= np.linalg.norm(v)
        res = teleport(v)
        expect(set(res) == {'00', '01', '10', '11'}, "return all four outcomes")
        for m, (p, bob) in res.items():
            expect(np.isclose(p, .25), f"outcome {m} should have probability 1/4, got {p:.3f}")
            expect(np.allclose(bob, v), f"after the fix, Bob's qubit should equal ψ (outcome {m})")
    return True
check("4.2 teleportation", t42)
''')

ex('4.3', 'Superdense coding',
"""Write `superdense(m1, m0)`: start from Φ⁺, Alice applies X to qubit 0 if m₁ = 1, then Z if m₀ = 1. Bob applies CNOT(0→1) then H(0) and measures. Return the bit string Bob reads (as 'q0q1'). Which qubit carries which bit?""",
'''
def superdense(m1, m0):
    raise NotImplementedError
''',
'''
def superdense(m1, m0):
    state = bell('Phi+')
    if m1: state = on(X, 0, 2) @ state
    if m0: state = on(Z, 0, 2) @ state
    state = on(H, 0, 2) @ CNOT @ state
    (bits, p), = probs(state).items()          # exactly one outcome, with probability 1
    return bits                                # q0 = m0, q1 = m1
''',
'''
def t43():
    for m1, m0 in it.product((0, 1), repeat=2):
        expect(superdense(m1, m0) == f"{m0}{m1}", f"message m1m0={m1}{m0} should read q0q1 = {m0}{m1}")
    return True
check("4.3 superdense coding", t43)
''')

ex('4.4', 'The CHSH game: classical vs quantum',
"""(a) Brute force all 16 deterministic classical strategies (a₀, a₁, b₀, b₁) and find the best win rate, `best_classical`. They win when a ⊕ b = x AND y. (b) Write `chsh_quantum(alice, bob)`: share Φ⁺, each player measures along an angle in the x–z plane (apply Ry(−2·angle) to their qubit, then measure); return the average win rate over the four (x, y). With alice = (0, π/4), bob = (π/8, −π/8) you should get cos²(π/8) ≈ 0.854.""",
'''
best_classical = None
def chsh_quantum(alice, bob):
    raise NotImplementedError
''',
'''
best_classical = max(
    sum(((a0, a1)[x] ^ (b0, b1)[y]) == (x & y) for x in (0, 1) for y in (0, 1)) / 4
    for a0, a1, b0, b1 in it.product((0, 1), repeat=4))
def chsh_quantum(alice, bob):
    total = 0
    for x, y in it.product((0, 1), repeat=2):
        state = kron(Ry(-2 * alice[x]), Ry(-2 * bob[y])) @ bell('Phi+')
        for bits, p in probs(state).items():
            a, b = int(bits[0]), int(bits[1])
            total += p * ((a ^ b) == (x & y))
    return total / 4
print(best_classical, chsh_quantum((0, np.pi / 4), (np.pi / 8, -np.pi / 8)))
''',
'''
def t44():
    if best_classical is None: raise NotImplementedError
    expect(np.isclose(best_classical, .75), f"best classical should be 0.75, got {best_classical}")
    q = chsh_quantum((0, np.pi / 4), (np.pi / 8, -np.pi / 8))
    expect(np.isclose(q, np.cos(np.pi / 8) ** 2), f"quantum should be cos²(π/8) ≈ 0.854, got {q:.4f}")
    expect(chsh_quantum((0, 0), (0, 0)) <= .75 + 1e-9, "all angles 0 is just a classical strategy: ≤ 0.75")
    return True
check("4.4 CHSH", t44)
''')

# =====================================================================
md(f"""
---
## Part 5 · Algorithms

The pattern, every time: **spread** (Hadamards), **mark** (an oracle writes f into phases), **interfere** (Hadamards or a QFT), **measure**. Background: [16]({SITE}16-deutsch-algorithm/), [19]({SITE}19-reversible-logic-and-oracles/), [20]({SITE}20-bernstein-vazirani-and-simon/), [22]({SITE}22-quantum-fourier-transform/), [24]({SITE}24-phase-estimation/), [25]({SITE}25-grover-search/).

| Symbol | Say it | Means |
|---|---|---|
| U_f | "U f" | the oracle \\|x⟩\\|y⟩ → \\|x⟩\\|y ⊕ f(x)⟩ |
| s·x | "s dot x" | Σ sᵢxᵢ mod 2: count matching 1s, keep the parity |
| ω | "omega" | e^(2πi/N), the N-th root of unity |
| F_N | "F N" | the QFT matrix, entries ω^(jk)/√N |
""")

ex('5.1', 'Build any oracle from a function',
"""Write `oracle(f, n, m=1)`: the permutation matrix of U_f|x⟩|y⟩ = |x⟩|y ⊕ f(x)⟩, where x has n bits, y has m bits, and f takes an integer 0…2ⁿ−1 and returns an integer 0…2ᵐ−1. Index of |x⟩|y⟩ is x·2ᵐ + y. Also write `phase_oracle(f, n)`, the diagonal matrix with (−1)^f(x).""",
'''
def oracle(f, n, m=1):
    raise NotImplementedError
def phase_oracle(f, n):
    raise NotImplementedError
''',
'''
def oracle(f, n, m=1):
    N, M = 2 ** n, 2 ** m
    U = np.zeros((N * M, N * M))
    for x in range(N):
        for y in range(M):
            U[x * M + (y ^ f(x)), x * M + y] = 1
    return U
def phase_oracle(f, n):
    return np.diag([(-1) ** f(x) for x in range(2 ** n)]).astype(complex)
''',
'''
def t51():
    expect(np.allclose(oracle(lambda x: x, 1), CNOT), "f(x) = x gives the CNOT")
    U = oracle(lambda x: x & 1, 2)
    expect(is_unitary(U) and np.allclose(U @ U, np.eye(8)), "an oracle is unitary and its own inverse")
    # kickback: bit oracle with |-> helper equals phase oracle ⊗ I
    f = lambda x: int(x == 2)
    v = np.ones(4) / 2
    expect(np.allclose(oracle(f, 2) @ kron(v, minus), kron(phase_oracle(f, 2) @ v, minus)), "kickback: U_f(|x>|->) = (-1)^f(x)|x>|->")
    return True
check("5.1 oracles", t51)
''')

ex('5.2', 'Deutsch–Jozsa',
"""Write `deutsch_jozsa(f, n)` returning 'constant' or 'balanced' after ONE oracle call: start |0…0⟩|1⟩, H on every qubit, U_f, H on the first n qubits, then check whether the first n qubits are all 0 (constant) or not (balanced).""",
'''
def deutsch_jozsa(f, n):
    raise NotImplementedError
''',
'''
def deutsch_jozsa(f, n):
    total = n + 1
    Hall = kron(*[H] * total)
    Hn = kron(*([H] * n + [I2]))
    state = Hn @ oracle(f, n) @ Hall @ ket('0' * n + '1')
    p_all_zero = sum(p for bits, p in probs(state).items() if bits[:n] == '0' * n)
    return 'constant' if np.isclose(p_all_zero, 1) else 'balanced'
''',
'''
def t52():
    expect(deutsch_jozsa(lambda x: 0, 3) == 'constant', "f = 0 is constant")
    expect(deutsch_jozsa(lambda x: 1, 3) == 'constant', "f = 1 is constant")
    expect(deutsch_jozsa(lambda x: x & 1, 3) == 'balanced', "f = last bit is balanced")
    expect(deutsch_jozsa(lambda x: bin(x).count('1') % 2, 3) == 'balanced', "parity is balanced")
    expect(deutsch_jozsa(lambda x: 1 - (x >> 1 & 1), 2) == 'balanced', "NOT(first bit) is balanced")
    return True
check("5.2 Deutsch–Jozsa", t52)
''')

ex('5.3', 'Bernstein–Vazirani',
"""f(x) = s·x mod 2 for a hidden string s. Write `bernstein_vazirani(f, n)` returning s as a bit string, using the same circuit as Deutsch–Jozsa: the first n qubits come out exactly |s⟩.""",
'''
def bernstein_vazirani(f, n):
    raise NotImplementedError
''',
'''
def bernstein_vazirani(f, n):
    Hall = kron(*[H] * (n + 1)); Hn = kron(*([H] * n + [I2]))
    state = Hn @ oracle(f, n) @ Hall @ ket('0' * n + '1')
    best = max(probs(state).items(), key=lambda kv: kv[1])[0]
    return best[:n]
''',
'''
def t53():
    dot = lambda a, b: bin(a & b).count('1') % 2
    for s in ['1011', '0001', '1111', '0110']:
        n = len(s)
        got = bernstein_vazirani(lambda x: dot(int(s, 2), x), n)
        expect(got == s, f"hidden s = {s}, you returned {got}")
    return True
check("5.3 Bernstein–Vazirani", t53)
''')

ex('5.4', "Simon's algorithm",
"""f is two-to-one with f(x) = f(x ⊕ s). (a) Write `simon_sample(f, n)`: start |0ⁿ⟩|0ⁿ⟩, H on the first n, U_f (an n-bit output, so `oracle(f, n, n)`), H on the first n; return the probabilities of the first n bits (summing over the last n). Every outcome z should have z·s = 0. (b) Write `solve_s(zs, n)`: the nonzero s with z·s = 0 for every z (brute force over all s is fine).""",
'''
def simon_sample(f, n):
    raise NotImplementedError
def solve_s(zs, n):
    raise NotImplementedError
''',
'''
def simon_sample(f, n):
    Hn = kron(*([H] * n + [I2] * n))
    state = Hn @ oracle(f, n, n) @ Hn @ ket('0' * (2 * n))
    out = {}
    for bits, p in probs(state).items():
        out[bits[:n]] = out.get(bits[:n], 0) + p
    return out
def solve_s(zs, n):
    dot = lambda a, b: bin(a & b).count('1') % 2
    cands = [s for s in range(1, 2 ** n) if all(dot(s, int(z, 2)) == 0 for z in zs)]
    return format(cands[0], f'0{n}b') if len(cands) == 1 else None    # None = need more samples
''',
'''
def t54():
    n, s = 3, 0b110
    table = {}
    f = lambda x: table.setdefault(min(x, x ^ s), len(table))     # a two-to-one f with period s
    dist = simon_sample(f, n)
    dot = lambda a, b: bin(a & b).count('1') % 2
    expect(all(dot(int(z, 2), s) == 0 for z in dist), f"every outcome should have z·s = 0, got {dist}")
    expect(len(dist) == 4 and all(np.isclose(p, .25) for p in dist.values()), "four outcomes, each 1/4")
    expect(solve_s(['110', '011'], 3) == '111', "z = 110, 011 → s = 111")
    expect(solve_s(['1010', '0110', '1111'], 4) == '1111', "z = 1010, 0110, 1111 → s = 1111")
    return True
check("5.4 Simon", t54)
''')

ex('5.5', 'The QFT matrix and its four facts',
"""Write `qft(N)` with entries ω^(jk)/√N, ω = e^(2πi/N). Then check: it is unitary, F₂ = H, F⁴ = I, F² sends |x⟩ to |−x mod N⟩, and F·x equals `np.fft.ifft(x)·√N`. Store all checks in `qft_facts` (all should be True).""",
'''
def qft(N):
    raise NotImplementedError
qft_facts = None
''',
'''
def qft(N):
    j = np.arange(N)
    return np.exp(2j * np.pi * np.outer(j, j) / N) / np.sqrt(N)
F8 = qft(8); v = rng.normal(size=8)
qft_facts = {
    'unitary': is_unitary(F8),
    'F2 = H': np.allclose(qft(2), H),
    'F^4 = I': np.allclose(np.linalg.matrix_power(F8, 4), np.eye(8)),
    'F^2 negates': all(np.allclose(F8 @ F8 @ np.eye(8)[x], np.eye(8)[-x % 8]) for x in range(8)),
    'numpy ifft': np.allclose(F8 @ v, np.fft.ifft(v) * np.sqrt(8)),
}
print(qft_facts)
''',
'''
def t55():
    if qft_facts is None: raise NotImplementedError
    for k, val in qft_facts.items(): expect(val == True, f"'{k}' came out False")
    e = np.eye(8)
    expect(np.allclose(qft(8) @ (e[0] + e[2] + e[4] + e[6]) / 2, (e[0] + e[4]) / np.sqrt(2)), "period 2 in N = 8 → spikes at 0 and 4")
    return True
check("5.5 QFT facts", t55)
''')

ex('5.6', 'The QFT as a circuit',
"""Build the n-qubit QFT from gates: for each qubit j (top to bottom): H on j, then for each lower qubit q = j+1, …, a controlled-R_k with k = q − j + 1 (control q, target j), where R_k = diag(1, e^(2πi/2ᵏ)). Finish by reversing the qubit order (swaps). Write `qft_circuit(n)` and check it equals `qft(2**n)` for n = 1…4. Also return its gate count in `qft_gates(n)` = (H's, controlled phases, swaps).""",
'''
def qft_circuit(n):
    raise NotImplementedError
def qft_gates(n):
    raise NotImplementedError
''',
'''
def qft_circuit(n):
    U = np.eye(2 ** n, dtype=complex)
    for j in range(n):
        U = on(H, j, n) @ U
        for q in range(j + 1, n):
            k = q - j + 1
            Rk = np.diag([1, np.exp(2j * np.pi / 2 ** k)])
            U = controlled(Rk, q, j, n) @ U
    rev = np.zeros((2 ** n, 2 ** n))                     # reverse the bit order
    for x in range(2 ** n):
        rev[int(format(x, f'0{n}b')[::-1], 2), x] = 1
    return rev @ U
def qft_gates(n):
    return (n, n * (n - 1) // 2, n // 2)
''',
'''
def t56():
    for n in range(1, 5):
        expect(np.allclose(qft_circuit(n), qft(2 ** n)), f"qft_circuit({n}) is not the QFT matrix")
    expect(qft_gates(8) == (8, 28, 4), "n = 8: 8 H, 28 controlled phases, 4 swaps")
    return True
check("5.6 QFT circuit", t56)
''')

ex('5.7', 'Phase estimation',
"""Write `phase_estimation(U, u, t)` returning the outcome probabilities {y: P} of the t counting qubits, for a one-qubit unitary U with eigenvector u. Build it by its formula: after the controlled powers, the counting register is (1/√N) Σ_y e^(2πiφy)|y⟩ where e^(2πiφ) is U's eigenvalue on u; then apply the inverse QFT (`qft(N).conj().T`). Test: T on |1⟩ with t = 3 gives y = 1 (φ = 1/8) with certainty.""",
'''
def phase_estimation(U, u, t):
    raise NotImplementedError
''',
'''
def phase_estimation(U, u, t):
    lam = np.vdot(u, U @ u) / np.vdot(u, u)          # eigenvalue e^(2πiφ)
    phi = (np.angle(lam) / (2 * np.pi)) % 1
    N = 2 ** t; y = np.arange(N)
    register = np.exp(2j * np.pi * phi * y) / np.sqrt(N)
    out = qft(N).conj().T @ register
    return {k: float(abs(a) ** 2) for k, a in enumerate(out) if abs(a) ** 2 > 1e-9}
''',
'''
def t57():
    r = phase_estimation(T, ket1, 3)
    expect(np.isclose(r.get(1, 0), 1), f"T on |1>, t=3 should give y = 1 with certainty, got {r}")
    r = phase_estimation(np.conj(T).T, ket1, 3)
    expect(np.isclose(r.get(7, 0), 1), "T† on |1>: φ = 7/8 → y = 7")
    r = phase_estimation(Rz(2 * np.pi * 2 / 3), ket1, 3)      # eigenvalue e^(2πi/3): φ = 1/3, not a 3-bit fraction
    best = max(r, key=r.get)
    expect(r[best] >= 4 / np.pi ** 2 - 1e-9, "the most likely outcome always has P ≥ 4/π² ≈ 0.405")
    return True
check("5.7 phase estimation", t57)
''')

ex('5.8', "Grover's search",
"""Write `grover(n, marked, k)` returning the final state after k iterations on n qubits: start H⊗ⁿ|0…0⟩ = |s⟩; each iteration applies the phase oracle (−1 on marked items) then the diffusion D = 2|s⟩⟨s| − I. Then write `best_k(N, M)` = round(π/(4θ) − ½) with sin θ = √(M/N).""",
'''
def grover(n, marked, k):
    raise NotImplementedError
def best_k(N, M):
    raise NotImplementedError
''',
'''
def grover(n, marked, k):
    N = 2 ** n
    s = np.ones(N) / np.sqrt(N)
    O = np.diag([-1 if x in marked else 1 for x in range(N)])
    D = 2 * np.outer(s, s) - np.eye(N)
    state = s.copy()
    for _ in range(k): state = D @ O @ state
    return state
def best_k(N, M):
    theta = np.arcsin(np.sqrt(M / N))
    return int(round(np.pi / (4 * theta) - 0.5))
''',
'''
def t58():
    expect(np.isclose(abs(grover(2, {2}, 1)[2]) ** 2, 1), "N = 4: one iteration finds it with certainty")
    p = [abs(grover(4, {5}, k)[5]) ** 2 for k in range(1, 6)]
    expect(np.allclose(np.round(p, 3), [0.473, 0.908, 0.961, 0.582, 0.125]), f"N = 16 should give 0.473 0.908 0.961 0.582 0.125, got {np.round(p, 3)}")
    expect(best_k(16, 1) == 3 and best_k(16, 4) == 1 and best_k(2 ** 20, 1) == 804, "best_k(16,1)=3, best_k(16,4)=1, best_k(2^20,1)=804")
    return True
check("5.8 Grover", t58)
''')

ex('5.9', 'Stretch: Grover from gates only',
"""Build the two-qubit Grover circuit that finds |11⟩ from gates only: H⊗H; oracle = CZ; diffusion = H⊗H, X⊗X, CZ, X⊗X, H⊗H. Store the final state in `g2`. Then build a 3-qubit version that finds |101⟩: the oracle is X on qubit 1, a CCZ (controlled-controlled-Z, = (I⊗I⊗H) Toffoli (I⊗I⊗H)), X on qubit 1; the diffusion uses CCZ the same way. Run 2 iterations and store P(101) in `p101` (≈ 0.945).""",
'''
g2 = None
p101 = None
''',
'''
HH, XX = kron(H, H), kron(X, X)
g2 = HH @ XX @ CZ @ XX @ HH @ CZ @ HH @ ket('00')
CCZ = on(H, 2, 3) @ TOFFOLI @ on(H, 2, 3)
H3, X3 = kron(H, H, H), kron(X, X, X)
oracle101 = on(X, 1, 3) @ CCZ @ on(X, 1, 3)
diffusion = H3 @ X3 @ CCZ @ X3 @ H3
state = H3 @ ket('000')
for _ in range(2): state = diffusion @ oracle101 @ state
p101 = probs(state)['101']
print(probs(g2), p101)
''',
'''
def t59():
    if g2 is None or p101 is None: raise NotImplementedError
    expect(np.isclose(abs(g2[3]) ** 2, 1), "the 2-qubit circuit should output 11 with certainty")
    expect(np.isclose(p101, np.sin(5 * np.arcsin(1 / np.sqrt(8))) ** 2, atol=1e-4), f"P(101) after 2 iterations should be ≈ 0.945, got {p101}")
    return True
check("5.9 Grover from gates", t59)
''')

# =====================================================================
md("""
---
## Part 6 · Optional: check against Qiskit

Needs `pip install qiskit` (it's in the repo's `requirements.txt`). Qiskit numbers qubits the other way round: its qubit 0 is the **rightmost** label. So a circuit with `qc.cx(0, 1)` has matrix CNOT(control = right, target = left) in our left-to-right convention. `Operator(qc).equiv(M)` compares up to global phase.
""")

ex('6.1', 'Your gates vs Qiskit',
"""Make Qiskit circuits for H, SX, U(0.4, 1.1, −0.3), CZ, Toffoli and the 3-qubit QFT, and compare each with yours. Store the comparisons in `qiskit_ok` (a dict of booleans). Remember to reverse the qubit order: `Operator(qc).reverse_qargs().data` gives the matrix in our convention.""",
'''
qiskit_ok = None
''',
'''
try:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Operator
    from qiskit.circuit.library import QFTGate
    def mat(qc): return Operator(qc).reverse_qargs().data      # into our left-to-right order
    qc = QuantumCircuit(1); qc.h(0); a = mat(qc)
    qc = QuantumCircuit(1); qc.sx(0); b = mat(qc)
    qc = QuantumCircuit(1); qc.u(0.4, 1.1, -0.3, 0); c = mat(qc)
    qc = QuantumCircuit(2); qc.cz(0, 1); d = mat(qc)
    qc = QuantumCircuit(3); qc.ccx(0, 1, 2); e = mat(qc)            # controls 0,1 target 2 in OUR order too
    qc = QuantumCircuit(3); qc.append(QFTGate(3), [0, 1, 2]); f = Operator(qc).data   # Qiskit's own bit order
    qiskit_ok = {'H': np.allclose(a, H), 'SX': np.allclose(b, SX), 'U': np.allclose(c, U3(0.4, 1.1, -0.3)),
                 'CZ': np.allclose(d, CZ), 'Toffoli': np.allclose(e, TOFFOLI), 'QFT': np.allclose(f, qft(8))}
except ImportError:
    qiskit_ok = 'no qiskit'
print(qiskit_ok)
''',
'''
def t61():
    if qiskit_ok is None: raise NotImplementedError
    if qiskit_ok == 'no qiskit': print("   (Qiskit not installed: pip install qiskit, then re-run)"); return True
    for k, v in qiskit_ok.items(): expect(v == True, f"{k} doesn't match Qiskit: check the qubit order")
    return True
check("6.1 Qiskit cross-check", t61)
''')

md("""
---
## Scoreboard

Re-run this cell any time to see where you are.
""")
code(r'''
done = [k for k, v in RESULTS.items() if v is True]
wrong = [k for k, v in RESULTS.items() if v is False]
todo = [k for k, v in RESULTS.items() if v is None]
print(f"✅ {len(done)} correct   ❌ {len(wrong)} need another look   ⏳ {len(todo)} not attempted   (of %d)" % ''' + str(len(EX)) + r''')
for k in wrong: print("   ❌", k)
if len(done) == ''' + str(len(EX)) + r''': print("\nAll exercises correct. You've built every gate and algorithm on the site from scratch.")
''')

md(f"""
---
### Recap checklist
- I can write any one-qubit gate as a matrix, and test unitarity and equality up to phase.
- I can put a gate on any wire (`on`) and build any controlled gate (`controlled`).
- I can prove circuit identities by multiplying matrices in the right order (later gates on the left).
- I can tell product states from entangled ones, and measure one qubit of many.
- I can simulate teleportation, superdense coding and the CHSH game.
- I can build an oracle from a function and run Deutsch–Jozsa, Bernstein–Vazirani, Simon, the QFT, phase estimation and Grover.

**Back to:** [all concepts](https://sathisha.github.io/quantum-learning-lab/) · [exercises](https://sathisha.github.io/quantum-learning-lab/quantum-foundations/exercises.html) · [mind map](https://sathisha.github.io/quantum-learning-lab/quantum-foundations/course-map.html)
""")

nb = nbf.v4.new_notebook(cells=cells)
nb.metadata = {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
               'language_info': {'name': 'python', 'pygments_lexer': 'ipython3'}}
import os; os.makedirs(os.path.dirname(OUT), exist_ok=True)
nbf.write(nb, OUT)
print('wrote', OUT, len(cells), 'cells,', len(EX), 'exercises')
