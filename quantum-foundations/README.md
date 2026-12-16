# Quantum foundations

My study notes for quantum computing: the maths it rests on (complex numbers, linear algebra, probability, the ML bridge) and the core quantum ideas, organised by concept.

**Read on a phone:** https://sathisha.github.io/quantum-learning-lab/ shows the pages rendered. GitHub and its app show HTML as source code.

## Learn by concept

Material is organised by concept, in learning order. Each concept folder holds:

| File | What it is |
| --- | --- |
| `index.html` | The illustrated page: symbols read aloud, back-to-basics, diagrams, a worked example, common mistakes, practice questions and six graded exercises with worked answers. Each page reads top to bottom in learning order, from basics to the deeper ideas. |
| `notebook.html` | The tutorial notebook as a web page, with all results and plots (built by `tools/build_tutorials.py`) |
| `notebook.ipynb` | The same tutorial to run yourself: explanations, plots, exercises, hidden solutions, automatic checks |

| Part | # | Concept | Studied | Page | Tutorial | Notebook |
| --- | --- | --- | --- | --- | --- | --- |
| A · Toolkit | 01 | Trigonometry refresher | new page (gap filler) | [page](concepts/01-trigonometry/index.html) | – | – |
| A · Toolkit | 02 | Complex numbers | Week 1 | [page](concepts/02-complex-numbers/index.html) | [tutorial](concepts/02-complex-numbers/notebook.html) | [notebook](concepts/02-complex-numbers/notebook.ipynb) |
| A · Toolkit | 03 | e^(iθ) and phase | new page (gap filler) | [page](concepts/03-euler-and-phase/index.html) | – | – |
| A · Toolkit | 04 | Real → complex: what changes | new page (gap filler) | [page](concepts/04-real-to-complex/index.html) | – | – |
| B · Linear algebra | 05 | Vector spaces | Week 1 | [page](concepts/05-vector-spaces/index.html) | – | – |
| B · Linear algebra | 06 | Inner products and orthonormal bases | Week 1 | [page](concepts/06-inner-products-and-bases/index.html) | [tutorial](concepts/06-inner-products-and-bases/notebook.html) | [notebook](concepts/06-inner-products-and-bases/notebook.ipynb) |
| B · Linear algebra | 07 | Matrices and linear maps | Week 2 | [page](concepts/07-matrices-and-linear-maps/index.html) | [tutorial](concepts/07-matrices-and-linear-maps/notebook.html) | [notebook](concepts/07-matrices-and-linear-maps/notebook.ipynb) |
| B · Linear algebra | 08 | Eigenvalues and eigenvectors | Weeks 2–3 | [page](concepts/08-eigenvalues/index.html) | [tutorial](concepts/08-eigenvalues/notebook.html) | [notebook](concepts/08-eigenvalues/notebook.ipynb) |
| B · Linear algebra | 09 | Probability and expectation |  | [page](concepts/09-probability/index.html) | [tutorial](concepts/09-probability/notebook.html) | [notebook](concepts/09-probability/notebook.ipynb) |
| C · One qubit | 10 | Qubits and Dirac notation | Weeks 2–3 | [page](concepts/10-qubits-and-dirac-notation/index.html) | [tutorial](concepts/10-qubits-and-dirac-notation/notebook.html) | [notebook](concepts/10-qubits-and-dirac-notation/notebook.ipynb) |
| C · One qubit | 11 | The Bloch sphere | Weeks 2–3 | [page](concepts/11-bloch-sphere/index.html) | [tutorial](concepts/11-bloch-sphere/notebook.html) | [notebook](concepts/11-bloch-sphere/notebook.ipynb) |
| C · One qubit | 12 | Gates as matrices | Weeks 2–3 | [page](concepts/12-gates/index.html) | [tutorial](concepts/12-gates/notebook.html) | [notebook](concepts/12-gates/notebook.ipynb) |
| C · One qubit | 13 | One qubit, the whole picture | Weeks 1–3 (synthesis, new) | [page](concepts/13-one-qubit-big-picture/index.html) | – | – |
| D · Many qubits | 14 | Two qubits and tensor products | Weeks 2–3 | [page](concepts/14-tensor-products/index.html) | [tutorial](concepts/14-tensor-products/notebook.html) | [notebook](concepts/14-tensor-products/notebook.ipynb) |
| D · Many qubits | 15 | Entanglement and your first Qiskit circuit | Weeks 2–3 | [page](concepts/15-entanglement-and-qiskit/index.html) | [tutorial](concepts/15-entanglement-and-qiskit/notebook.html) | [notebook](concepts/15-entanglement-and-qiskit/notebook.ipynb) |
| D · Many qubits | 18 | Multi-qubit gates and circuit identities | Week 3 | [page](concepts/18-multi-qubit-gates/index.html) | – | – |
| D · Many qubits | 23 | Teleportation, superdense coding and no-cloning | Week 4 | [page](concepts/23-teleportation-and-superdense-coding/index.html) | – | – |
| D · Many qubits | 21 | Universal gate sets and what circuits cost | Week 4 | [page](concepts/21-universal-gates-and-costs/index.html) | – | – |
| D · Many qubits | 26 | Compiling circuits for real chips | Week 5 | [page](concepts/26-compiling-for-real-chips/index.html) | – | – |
| D · Many qubits | 28 | Noise: errors, how they spread, and how to measure them | Week 6 | [page](concepts/28-noise-and-errors/index.html) | – | – |
| D · Many qubits | 29 | Simulating a quantum magnet | Week 6 | [page](concepts/29-simulating-a-quantum-magnet/index.html) | – | – |
| E · Algorithms | 16 | Deutsch's algorithm | Weeks 2–3 | [page](concepts/16-deutsch-algorithm/index.html) | – | – |
| E · Algorithms | 19 | Reversible logic and oracles | Week 3 | [page](concepts/19-reversible-logic-and-oracles/index.html) | – | – |
| E · Algorithms | 20 | Bernstein–Vazirani and Simon | Week 4 | [page](concepts/20-bernstein-vazirani-and-simon/index.html) | – | – |
| E · Algorithms | 22 | The quantum Fourier transform | Weeks 4–5 | [page](concepts/22-quantum-fourier-transform/index.html) | – | – |
| E · Algorithms | 24 | Phase estimation | Week 5 | [page](concepts/24-phase-estimation/index.html) | – | – |
| E · Algorithms | 27 | Shor's algorithm: factoring by finding a cycle | Week 6 | [page](concepts/27-shors-algorithm/index.html) | – | – |
| E · Algorithms | 25 | Grover's search | Week 7 | [page](concepts/25-grover-search/index.html) | – | – |
| E · Algorithms | 30 | Grover without knowing t, and amplitude amplification | Week 7 | [page](concepts/30-amplitude-amplification/index.html) | – | – |
| F · AI bridge | 17 | AI/ML maths bridge |  | [page](concepts/17-ml-maths-bridge/index.html) | [tutorial](concepts/17-ml-maths-bridge/notebook.html) | [notebook](concepts/17-ml-maths-bridge/notebook.ipynb) |

**The learning path (since 31 Oct 2026).** Concepts are numbered in six parts, in the order the ideas build on each other: A, the toolkit (trigonometry, complex numbers, e^(iθ), and what changes from real to complex); B, linear algebra; C, one qubit, ending with page 13, which ties bases, the Bloch sphere, gates and eigenvalues together and recaps everything so far; D, many qubits; E, algorithms; F, the AI bridge. New concepts go into the part they belong to and take the next number at the end, so the numbers are not always in reading order (18, 23 and 21 sit in Part D; 16, 19, 20, 22, 24, 25 and 30 in Part E); the home page and the prev/next links follow the reading order. (The redirect pages for the pre-31 Oct folder names were removed on 28 Nov 2026.)

**Shaky on the basics?** Read 01 → 03 → 04 → 08 → 13 first.

## Reference

| File | What it is |
| --- | --- |
| [reading-maths-symbols.html](reference/reading-maths-symbols.html) / [.ipynb](reference/reading-maths-symbols.ipynb) | Symbol dictionary with how to say each one aloud, plus a refresher on powers, roots, fractions, angles, sin/cos, Σ and slopes. Keep it open while you work. |
| [glossary.html](reference/glossary.html) | 321 terms in reading order, each with a short definition, the key formula, a diagram where one helps, and links to the concept pages. Searchable. |
| [qiskit-gates.html](reference/qiskit-gates.html) | Every gate and circuit on the path with its matrix, its Qiskit 2.x call and a link to its concept page, plus checked recipes (Bell, GHZ chain vs fan-out, W, teleportation with `if_test`, QFT, phase estimation, Grover, compiling) and a table of old-to-new Qiskit names |
| [../search.html](../search.html) | Site-wide search over every page, section by section. Gate names match in any spelling (CNOT / CX / controlled-NOT, S† / sdg). Rebuild the index with `python tools/build_search_index.py` after editing any page (`build_tutorials.py` runs it for you) |
| [checks/](reference/checks/) | NumPy scripts that verify the worked examples: `shor-noise-magnet-check.py` (concepts 27, 28 and 29), `compiling-and-qpe-check.py` (concept 26, and the newer parts of 22 and 24), `foundations-check.py` (concepts 02, 05–07), `quantum-basics-check.py` (concepts 10–16), `toolkit-and-synthesis-check.py` (concepts 01, 03, 04, 13 and the 31 Oct additions), `gates-and-circuits-check.py` (12, 18, 19), `algorithms-check.py` (20), `universality-and-qft-check.py` (21, 22), `protocols-qpe-grover-check.py` (23, 24, 25 and the 28 Nov additions to 12, 15, 18, 20, 22), `amplitude-amplification-check.py` (concept 30 and the Week 7 additions to 25), `qiskit-gates-check.py` (every matrix and recipe on the Qiskit reference page, run with Qiskit itself), `exercises-check.py` (all Exercises sections) and `linear-maps-check.py` (linear maps, adjoints, eigenvalues and tensor products in 07, 08, 14) |
| [exercises.html](exercises.html) | All 178 exercises in learning order, with worked answers |
| [practice/gates-and-algorithms.ipynb](practice/gates-and-algorithms.ipynb) ([web page](practice/gates-and-algorithms.html)) | Python practice notebook: build every gate, protocol and algorithm in NumPy; 35 exercises with automatic checks, hidden solutions and a scoreboard |
| [course-map.html](course-map.html) | Interactive mind map of the whole road map, linking each idea to its page |
| [prep-plan.md](reference/prep-plan.md) | The original 11-day prep plan (historical) |

## Adding new material

1. Drop new recordings and slides into `class-material/` (git-ignored: never committed, the repo is public).
2. Double-click `transcribe-new-recordings.bat` in the repo root ([how it works](../tools/class-pipeline/)).
3. Ask Claude to fold the new material into the concept pages. New ideas go where they belong in learning order, new concept folders are added where needed, and every number is checked in `reference/checks/`. Graded problems and their worked solutions stay in the git-ignored `class-work/` folder; only the general knowledge they teach goes on the pages, with no reference to the questions. After any notebook change, `python tools/build_tutorials.py` rebuilds the tutorial pages; after editing any other page, `python tools/build_search_index.py` refreshes search.

## How to work through a notebook

1. Start with the "Symbols in this notebook" table and the "Back to basics" section at the top.
2. Read each explanation and run the cell under it. Change the numbers and run it again.
3. Follow the "Worked example, every step shown" sections with pen and paper.
4. Do the exercises by hand first, then use the "your turn" cell to check in code.
5. Open the hidden worked solution only after trying.
6. The last cell runs automatic checks. If it prints "All checks passed", you're done.

Concept 15 needs Qiskit: `pip install -r ../requirements.txt` from this folder.
