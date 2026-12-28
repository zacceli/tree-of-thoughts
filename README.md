# Tree of Thoughts in the Game of 24

[Report](https://zacceli.github.io/tree-of-thoughts/) · [Experiment archive](experiment.zip)

Use Python 3.12 on macOS or Linux. Run these commands from the repository root or the extracted archive. No API key is required for offline verification.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt -r requirements-report.txt
python3 -m unittest
python3 replay_luna.py
python3 summarize_luna.py
python3 audit_fixed.py
python3 make_figures.py
python3 build.py
```

The saved experiment covers 94 puzzles, 6 methods and 3 repetitions. The replay checks 1,692 trials. The summary computes pass rates, spread, completion, matched answers and costs. The audit checks the failure table in report.md. The last two commands regenerate the figures and index.html. Section 7 explains how to run a fresh paid experiment in a separate copy.
