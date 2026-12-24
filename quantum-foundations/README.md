# Quantum foundations

Thirty-one interactive pages on the maths and ideas of quantum computing, in learning order: from the unit circle to Shor's algorithm, noise and simulation.

**Read on a phone:** https://sathisha.github.io/quantum-learning-lab/ (GitHub shows HTML as source code).

## How a page works

Every page has two modes, switched at the top:

- **Learn**: a hook question with something to drag or play, numbered steps with interactive figures and animations, a worked example with fresh numbers, real-world uses, common traps, a six-question quiz and code to run.
- **Revise**: the same page folded down to key ideas, formulas, flashcards and the quiz.

The [revision hub](revise.html) schedules all flashcards with spaced repetition, builds mixed quizzes (including "only the ones I missed") and collects every formula on one sheet. The [question bank](exercises.html) lists every question; the [mind map](course-map.html) shows every page and idea as a tree you can unfold.

## Pages

| Part | # | Page | Tutorial notebook |
| --- | --- | --- | --- |
| A · Maths toolkit | 01 | [Trigonometry: angles, circles and waves](concepts/01-trigonometry/index.html) | – |
| A · Maths toolkit | 02 | [Complex numbers: arrows you can multiply](concepts/02-complex-numbers/index.html) | [tutorial](concepts/02-complex-numbers/notebook.html) · [.ipynb](concepts/02-complex-numbers/notebook.ipynb) |
| A · Maths toolkit | 03 | [eiθ and phase: a direction you can multiply](concepts/03-euler-and-phase/index.html) | – |
| A · Maths toolkit | 04 | [From real to complex: the habits that change](concepts/04-real-to-complex/index.html) | – |
| A · Maths toolkit | 05 | [Probability: what measurement gives you](concepts/05-probability/index.html) | [tutorial](concepts/05-probability/notebook.html) · [.ipynb](concepts/05-probability/notebook.ipynb) |
| B · Linear algebra | 06 | [Vector spaces: mixing ingredients](concepts/06-vector-spaces/index.html) | – |
| B · Linear algebra | 07 | [Inner products and orthonormal bases](concepts/07-inner-products-and-bases/index.html) | [tutorial](concepts/07-inner-products-and-bases/notebook.html) · [.ipynb](concepts/07-inner-products-and-bases/notebook.ipynb) |
| B · Linear algebra | 08 | [Matrices: machines that move vectors](concepts/08-matrices-and-linear-maps/index.html) | [tutorial](concepts/08-matrices-and-linear-maps/notebook.html) · [.ipynb](concepts/08-matrices-and-linear-maps/notebook.ipynb) |
| B · Linear algebra | 09 | [Eigenvalues: the directions a matrix leaves alone](concepts/09-eigenvalues/index.html) | [tutorial](concepts/09-eigenvalues/notebook.html) · [.ipynb](concepts/09-eigenvalues/notebook.ipynb) |
| C · One qubit | 10 | [Qubits and measurement](concepts/10-qubits-and-measurement/index.html) | [tutorial](concepts/10-qubits-and-measurement/notebook.html) · [.ipynb](concepts/10-qubits-and-measurement/notebook.ipynb) |
| C · One qubit | 11 | [The Bloch sphere: every qubit is a point on a ball](concepts/11-bloch-sphere/index.html) | [tutorial](concepts/11-bloch-sphere/notebook.html) · [.ipynb](concepts/11-bloch-sphere/notebook.ipynb) |
| C · One qubit | 12 | [Gates: turning the Bloch sphere](concepts/12-gates/index.html) | [tutorial](concepts/12-gates/notebook.html) · [.ipynb](concepts/12-gates/notebook.ipynb) |
| C · One qubit | 13 | [One qubit, the whole picture](concepts/13-one-qubit-big-picture/index.html) | – |
| D · Many qubits | 14 | [Tensor products: putting qubits together](concepts/14-tensor-products/index.html) | [tutorial](concepts/14-tensor-products/notebook.html) · [.ipynb](concepts/14-tensor-products/notebook.ipynb) |
| D · Many qubits | 15 | [Entanglement: correlations no story can explain](concepts/15-entanglement/index.html) | [tutorial](concepts/15-entanglement/notebook.html) · [.ipynb](concepts/15-entanglement/notebook.ipynb) |
| D · Many qubits | 16 | [Multi-qubit gates and circuit identities](concepts/16-multi-qubit-gates/index.html) | – |
| D · Many qubits | 17 | [Teleportation, superdense coding and no-cloning](concepts/17-teleportation-and-superdense-coding/index.html) | – |
| E · Building circuits | 18 | [Reversible logic and oracles](concepts/18-reversible-logic-and-oracles/index.html) | – |
| E · Building circuits | 19 | [Universal gate sets, and what gates cost](concepts/19-universal-gates-and-costs/index.html) | – |
| F · Algorithms | 20 | [Deutsch–Jozsa: one question instead of many](concepts/20-deutsch-jozsa/index.html) | – |
| F · Algorithms | 21 | [Bernstein–Vazirani and Simon: hidden strings](concepts/21-bernstein-vazirani-and-simon/index.html) | – |
| F · Algorithms | 22 | [The quantum Fourier transform](concepts/22-quantum-fourier-transform/index.html) | – |
| F · Algorithms | 23 | [Phase estimation: reading an eigenvalue](concepts/23-phase-estimation/index.html) | – |
| F · Algorithms | 24 | [Shor's algorithm: factoring by finding a rhythm](concepts/24-shors-algorithm/index.html) | – |
| F · Algorithms | 25 | [Grover's search: finding a needle with √N looks](concepts/25-grover-search/index.html) | – |
| F · Algorithms | 26 | [Amplitude amplification and estimation](concepts/26-amplitude-amplification/index.html) | – |
| F · Algorithms | 31 | [Amplitude estimation and quantum counting](concepts/31-amplitude-estimation-and-counting/index.html) | – |
| G · Real hardware and applications | 27 | [Compiling for real chips](concepts/27-compiling-for-real-chips/index.html) | – |
| G · Real hardware and applications | 28 | [Noise and errors on real machines](concepts/28-noise-and-errors/index.html) | – |
| G · Real hardware and applications | 29 | [Simulating a quantum magnet](concepts/29-simulating-a-quantum-magnet/index.html) | – |
| G · Real hardware and applications | 30 | [From quantum maths to machine learning](concepts/30-ml-maths-bridge/index.html) | [tutorial](concepts/30-ml-maths-bridge/notebook.html) · [.ipynb](concepts/30-ml-maths-bridge/notebook.ipynb) |

Pages moved in the December 2026 rebuild: the old folder names redirect to the new ones.

## How the site is built

| Path | What it is |
| --- | --- |
| `src/NN-slug.html` | Page source: a meta block (title, revise points, formulas, flashcards, links) and the page body with its widgets |
| `assets/ql.js`, `assets/ql.css` | Shared widget library (figures, scene player, state-vector simulator, circuits, Bloch sphere, quiz, flashcards) and design system |
| `concepts/NN-slug/index.html` | Built page (do not edit by hand) |
| `videos/` | Four short animations (bases, gates, measurement, entanglement), embedded on page 13 |
| `reference/` | Glossary, reading maths symbols, Qiskit gate reference |
| `practice/` | Python practice notebook |

Rebuild after editing a source:

```bash
python tools/build_pages.py          # all pages (or: python tools/build_pages.py 07 12)
python tools/build_hub.py            # home, revision hub, question bank, topic map
python tools/build_search_index.py   # search
```
