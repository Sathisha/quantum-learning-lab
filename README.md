# Quantum Learning Lab

My workspace for learning quantum computing: study notes, notebooks and experiments.

**Read on a phone:** https://sathisha.github.io/quantum-learning-lab/ (the HTML pages rendered, via GitHub Pages)

**Revision hub:** [flashcards with spaced repetition, mixed quizzes, formula sheet](https://sathisha.github.io/quantum-learning-lab/quantum-foundations/revise.html)  
**Question bank:** [all 186 questions, page by page](https://sathisha.github.io/quantum-learning-lab/quantum-foundations/exercises.html)  
**Mind map:** [every page and idea as an interactive tree](https://sathisha.github.io/quantum-learning-lab/quantum-foundations/course-map.html)  
**Python practice:** [every gate and algorithm, built in NumPy](https://sathisha.github.io/quantum-learning-lab/quantum-foundations/practice/gates-and-algorithms.html) ([.ipynb](quantum-foundations/practice/gates-and-algorithms.ipynb))

## Projects

| Folder | What it is | Status |
| --- | --- | --- |
| [quantum-foundations](quantum-foundations/) | Thirty-one interactive pages: maths foundations through quantum algorithms, hardware and applications | Rebuilt Dec 2026 |

New projects get their own top-level folder.

## Tools

| Folder | What it is |
| --- | --- |
| [tools/animations](tools/animations/) | Manim scenes for the four videos in `quantum-foundations/videos/` (bases, gates, measurement, entanglement). |
| [tools/class-pipeline](tools/class-pipeline/) | One-command Docker pipeline: recording → Whisper transcript, slide snapshots, optional LM Studio notes. Runs locally. |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab
```
