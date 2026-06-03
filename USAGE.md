
## 0. One-time setup (install the package)

The project uses a `src/` layout, so you **must install it** before the
`tsdaip` command (or `import tsdaip`, or the tests) will work.

```bash
# create & activate a virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate          # macOS/Linux  (Windows: .venv\Scripts\activate)

# install the package + dev tools (pytest, pylint, etc.)
pip install -e ".[dev]"
```

- `pip install .` → plain install (what the grader runs).
- `pip install -e ".[dev]"` → **editable** install (code changes take effect
  without reinstalling) plus the `dev` extras.
- `pip install ".[notebook]"` → also pulls in Jupyter.

Verify it worked:
```bash
tsdaip --help
```

> If you skip the venv and run bare `python3 -m pytest`, you'll get
> `No module named 'tsdaip'`. That's expected — install the package first (or
> use `./.venv/bin/python -m pytest`).

---

## 1. Run the analysis (the main program)

### Full run (everything turned on)

Single line (copy-paste straight into the terminal):
```bash
tsdaip --dictionary task/odm.txt --works "task/Pan Tadeusz text.txt,task/Pan Tadeusz Gutenberg.txt" --output out/report.txt --all-stats --no-words --frequencies 20
```

This writes:
- `out/report.txt` — the text report
- `out/report.txt.freq.png` — top-N word bars per file
- `out/report.txt.similarity_matrix.png` — similarity heatmap
- `out/report.vs_0_*.png`, `out/report.vs_1_*.png` — one "this file vs the rest"
  chart per file

### Minimal run (just the similarity comparison + charts)
```bash
tsdaip --dictionary task/odm.txt \
  --works "task/Pan Tadeusz text.txt,task/Pan Tadeusz Gutenberg.txt" \
  --output out/report.txt --frequencies 20
```

### Single statistic at a time
```bash
# dictionary statistics only
tsdaip --dictionary task/odm.txt --works "task/Pan Tadeusz text.txt" \
  --output out/dict.txt --dictionary-stats

# works statistics only
tsdaip --dictionary task/odm.txt --works "task/Pan Tadeusz text.txt" \
  --output out/works.txt --works-stats

# words used by the Master that are NOT in the dictionary
tsdaip --dictionary task/odm.txt --works "task/Pan Tadeusz text.txt" \
  --output out/missing.txt --no-words
```

### Every flag

| Flag | Required? | What it does |
|------|-----------|--------------|
| `--dictionary PATH` | yes | dictionary file (`base, form1, form2, ...` per line) |
| `--works a.txt,b.txt` | yes | comma-separated work files (one or more) |
| `--output PATH` | yes | report file; charts are saved next to it |
| `--language CODE` | no (default `pl`) | language profile: `pl`, `en`, `es` |
| `--dictionary-stats` | no | emit the dictionary statistics block |
| `--works-stats` | no | emit the works statistics block |
| `--all-stats` | no | both stats blocks (= `--dictionary-stats --works-stats`) |
| `--no-words` | no | list work words missing from the dictionary |
| `--frequencies N` | no | top-N words per file **+** the pairwise similarity matrix/charts |

Notes:
- Quote `--works` if any path has spaces (the *Pan Tadeusz* files do).
- The similarity matrix/charts only appear when `--frequencies` is given **and**
  there are at least 2 work files.

### Run via the script wrapper (instead of the installed command)
```bash
python scripts/run_analysis.py --dictionary task/odm.txt \
  --works "task/Pan Tadeusz text.txt" --output out/report.txt --all-stats
```

---

## 2. Run the tests

```bash
pytest                                  # run all tests
pytest -v                               # verbose (one line per test)
pytest --cov=tsdaip                     # with coverage summary
pytest --cov=tsdaip --cov-report=term-missing   # coverage + untested lines
pytest tests/test_analysis.py           # a single test file
pytest -k similarity                    # only tests matching "similarity"
```

(If not in the activated venv: `./.venv/bin/python -m pytest`.)

---

## 3. Run the profiler

```bash
python profiling/profile_run.py \
  --dictionary task/odm.txt \
  --works "task/Pan Tadeusz text.txt,task/Pan Tadeusz Gutenberg.txt" \
  --output out/report.txt \
  --all-stats --no-words --frequencies 20
```

Produces:
- `profiling/pan_tadeusz.prof` — binary profile (open with `snakeviz` or `pstats`)
- `profiling/pan_tadeusz_top.txt` — the top-30 slowest functions
okay 
See `profiling/BOTTLENECKS.md` for the written analysis (≈85 % of time is the
dictionary character histogram).

---

## 4. Open the Jupyter notebook

```bash
pip install ".[notebook]"               # if Jupyter isn't installed yet
jupyter notebook notebooks/pan_tadeusz_analysis.ipynb
```
Run the cells top to bottom (Kernel → Restart & Run All for a clean pass). The
data paths are in the first cell — edit them there if your data is elsewhere.



