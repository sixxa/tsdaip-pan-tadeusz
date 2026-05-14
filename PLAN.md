# Final Assignment — "Data in Python" (Spring 25/26)

## Context

This is the **canonical** version of the final assignment for the *Data in Python* course. The graded artifact is a pip-installable Python package that analyses the language of a *Master of Literature* (Adam Mickiewicz, *Pan Tadeusz*) by comparing his works against the full inflected-forms dictionary of Polish (`odm.txt` from sjp.pl).

The grade depends on:
1. Correctness vs. the spec bullet points (dictionary stats, works stats, no-words, frequencies, similarity criterion + plots).
2. Package quality (proper module split, PEP-8 names, short functions, `pip install <dir>` works).
3. Tests (unit-tested with good coverage, run via `pytest`).
4. Use of `numpy`/`pandas` for the analysis.
5. A Jupyter notebook summarising stats, charts, criterion + conclusions.
6. A profiler report (`cProfile`) committed with a short written explanation of bottlenecks.
7. Git repository with a Pull Request introducing the installable layout into `main`.
8. **No hardcoded data paths** anywhere in the library — all paths come from CLI args.
9. Survival of a live "minor amendment" during the exam — code must be readable and well-structured.

Input data already in `task/`:
- `odm.txt` — 71 MB, ~4–5 M dictionary entries, format `base, form1, form2, ...` (comma-space separated; some single-form lines).
- `Pan Tadeusz text.txt` — the work, original Polish typography (incl. `é`, `ó`, polish diacritics).
- `Pan Tadeusz Gutenberg.txt` — second edition of the same work via Project Gutenberg (different orthography → useful second "Master file" to compare).
- `Final Assignment Spring 25 26 README.txt` — licence note for the dictionary.

---

## Recommended package layout

```
tsdaip/                              # repo root (Tornike Sikharulidze - Data in Python)
├── pyproject.toml                   # setuptools, declares console_script `tsdaip`
├── README.md                        # usage, install, examples
├── LICENSE
├── .gitignore
├── src/
│   └── tsdaip/
│       ├── __init__.py              # re-exports public API
│       ├── language.py              # Language profile (Polish letters, allowed chars)
│       ├── dictionary.py            # load_dictionary, dictionary_stats
│       ├── works.py                 # load_works, tokenize, works_stats
│       ├── analysis.py              # no_words, frequencies, similarity_score
│       ├── plotting.py              # comparison bar/heatmap plots
│       ├── reporting.py             # format stats → text for --output file
│       └── cli.py                   # argparse entry-point: main()
├── scripts/
│   └── run_analysis.py              # tiny wrapper around tsdaip.cli.main
├── notebooks/
│   └── pan_tadeusz_analysis.ipynb   # narrative: stats, charts, criterion, conclusions
├── tests/
│   ├── data/                        # tiny fixtures (≤ a few KB each)
│   │   ├── mini_dict.txt
│   │   └── mini_work.txt
│   ├── test_dictionary.py
│   ├── test_works.py
│   ├── test_analysis.py
│   ├── test_cli.py
│   └── test_language.py
└── profiling/
    ├── profile_run.py               # cProfile driver that profiles full pipeline
    ├── pan_tadeusz.prof             # binary cProfile output
    ├── pan_tadeusz_top.txt          # `pstats` text dump (top 30 cumulative)
    └── BOTTLENECKS.md               # written explanation of hotspots
```

Why `src/` layout: forces tests to run against the installed package, catches missing `__init__.py` / packaging errors that flat layouts hide.

---

## CLI design (`tsdaip/cli.py`)

```
tsdaip \
    --dictionary PATH \
    --works file1.txt,file2.txt[,...] \
    --output PATH                       # required: results written here
    [--dictionary-stats]                # dictionary stats block
    [--works-stats]                     # works stats block
    [--no-words]                        # words in works missing from dict
    [--frequencies N]                   # top-N most frequent per file + similarity
    [--language pl]                     # default 'pl'; selects Language profile
```

**Flag-naming note (spec ambiguity).** The PDF reuses `--dictionary-stats`
to gate *both* the dictionary-stats block *and* the works-stats block. That
is almost certainly a typo. Resolution: introduce `--works-stats` as the
intended flag for the second block, and keep `--dictionary-stats` for the
first block. Add `--all-stats` as a convenience alias that enables both.
This is documented in the README and in `cli.py`'s help text so the grader
sees the deliberate decision rather than guessing.

Notes:
- `--works` is parsed with `type=lambda s: [p for p in s.split(",") if p]` and validated for non-empty.
- All file I/O uses paths supplied by the user — **no defaults pointing at `task/`**.
- The script writes a plain-text report to `--output`; charts are saved next to it (`<output>.freq.png`, `<output>.similarity_matrix.png`, plus one `<output>.vs_<i>.png` per file) when `--frequencies` is on.

---

## Module responsibilities

### `language.py`
- `class Language` with `code`, `letters` (proper alphabet incl. ą ć ę ł ń ó ś ź ż), and `is_letter(ch)`.
- `PL = Language("pl", "aąbcćdeęfghijklłmnńoóprsśtuwyzźż")` (lowercase set; uppercase folded).
- Single point to add new languages → satisfies "easy to adapt".

### `dictionary.py`
- `load_dictionary_set(path) -> frozenset[str]` — *only* the set of known forms (case-folded), used by `--no-words`. Built by streaming the file line by line and `update`-ing a `set`; never materialises a pandas Series of every token.
- `dictionary_stats(path, lang) -> DictStats` — streams the file **once** and accumulates:
  - `lines` (int counter), `total_words` (int counter)
  - `word_counts: collections.Counter` (incremented per token; final ranking via `Counter.most_common` + tie extension)
  - `letter_counts`, `other_char_counts`: two `Counter`s updated character-by-character, split by `lang.is_letter`
  - Final `top_words` is built from `word_counts` and converted to `pandas.DataFrame` *only at the end* for sorting/reporting.
- **Memory rule (explicit):** never load the whole 71 MB `odm.txt` into a Series or DataFrame. Streaming + Counter is the canonical path. Pandas is used for the final small (≤ few-thousand-row) tables and for the works-side numerics where `numpy` vector ops are useful.

### `works.py`
- **One canonical tokenizer**: `tokenize(text: str, lang: Language) -> list[str]`. The hyphen rule is the conflict point in the spec — it asks us to strip punctuation (including `-`) *and* keep dictionary-style hyphenated tokens like `AA-owiec`. Resolution, implemented in *one place* and unit-tested:
  1. Casefold the text.
  2. Split on whitespace.
  3. For each raw token, strip a leading/trailing punctuation set: `.,;:!?"'„”«»()[]{}—–…*_/\\` and the apostrophes `’‘`.
  4. **Keep an internal `-`** only if every hyphen-separated segment is non-empty and contains *only* `lang.letters`. Otherwise replace internal `-` with a split → emit multiple tokens.
  5. Drop tokens that become empty or are purely non-letter (e.g. pure digits, roman numerals optional).
  This is one function — `tsdaip.works.tokenize` — and `test_works.py::test_tokenize_hyphen_rule` exercises: `"AA-owiec,"` → `["aa-owiec"]`, `"czarno-biały"` → `["czarno-biały"]`, `"--"` → `[]`, `"end-"` → `["end"]`, `"1939-ty"` → `["ty"]`.
- `load_works(paths, lang) -> dict[path -> list[str]]` (tokens per file).
- `works_stats(paths, lang) -> WorksStats` mirroring dict stats: files, lines, total_words, unique, top_words (with tie extension), letter_counts, other_char_counts. If `len(paths) == 1`, do **not** print the per-file block twice.

### `analysis.py`
- `no_words(works_tokens, dict_set) -> pandas.DataFrame[word, occurrences]` sorted by occurrences desc then word asc.
- `frequencies(works_tokens, n) -> dict[file -> DataFrame[word,count]]` — top *n* per file.
- `similarity_score(file_a_tokens, file_b_tokens, *, top_n=200) -> float` in `[0, 100]`.
  Criterion (documented in notebook):
  - Build top-N relative-frequency vectors per file over the **union** of their top-N words.
  - Combine three components, each normalised to 0..1, then average and × 100:
    1. **Cosine similarity** of the top-N relative-frequency vectors (lexical overlap).
    2. **1 − Jensen–Shannon divergence** over the same vocabulary (distribution shape).
    3. **Type-token ratio similarity**: `1 − |TTR_a − TTR_b|` (stylistic richness).
  - Returns weighted mean (e.g. 0.5·cos + 0.3·(1−JSD) + 0.2·TTR_sim) × 100.
- All vector math via `numpy`; tabular outputs via `pandas`.

### `plotting.py` (matplotlib only, no seaborn dependency)
- `plot_frequencies(freq_dfs, out_path)` — grouped bar chart of each file's top-N.
- `plot_similarity_matrix(score_matrix, labels, out_path)` — heatmap of pairwise scores (auxiliary view).
- `plot_one_vs_rest(scores_row, ref_label, others, out_path)` — **one bar chart per reference file** showing its similarity score against every other file. The spec explicitly asks for "comparing files no. 1 to other files, then comparing file no. 2 to the rest, etc.", so the CLI emits one `<output>.vs_<i>_<basename>.png` per input file in addition to (not instead of) the heatmap. The notebook does the same explicitly.

### `reporting.py`
- `write_report(out_path, dict_stats=None, works_stats=None, missing=None, freqs=None, similarity=None)` — composes a single text file in the order requested by the spec, all lists pre-sorted by (count desc, word asc).

---

## Sorting rule (applies everywhere)
"by number of occurrences, then alphabetically" → `df.sort_values(["count","word"], ascending=[False, True])`. Encode once as `tsdaip.reporting.sort_counts(df)` and reuse — avoids drift between modules.

---

## Testing strategy (`tests/`)
Use `pytest` + `pytest-cov`. Target ≥ 85 % line coverage on `src/tsdaip`.

- `test_language.py` — `is_letter` for Polish diacritics, digits, punctuation.
- `test_dictionary.py` — parses a 10-line fixture; checks line/word/unique counts, tie-extended top-N, letter vs. other-char split.
- `test_works.py` — tokenizer strips the chosen punctuation; per-file vs. total stats; single-file case doesn't duplicate output.
- `test_analysis.py` — `no_words` returns words missing from a tiny dict; `similarity_score` returns 100 on identical input and < 100 on a deliberately different fixture; cosine/JSD/TTR components covered separately.
- `test_cli.py` — invoke `cli.main([...])` with `tmp_path` for output; assert the file contains expected sections; assert `--dictionary-stats`, `--works-stats`, `--no-words`, `--frequencies 5` each toggle their block independently. **Also explicitly cover the flag-resolution behaviour** so the grader sees the decision is intentional:
  - `--dictionary-stats` alone → dictionary block present, works-stats block absent.
  - `--works-stats` alone → works-stats block present, dictionary block absent.
  - `--all-stats` → both blocks present, each appearing exactly once.
  - `--dictionary-stats --works-stats` → equivalent to `--all-stats`.
  - No stats flags → neither stats block appears, but `--no-words` / `--frequencies` still work independently.
- Fixture files live in `tests/data/` and are tiny — no dependence on `odm.txt` / `Pan Tadeusz*.txt`.

---

## Profiling deliverable
`profiling/profile_run.py`:
```python
import cProfile, pstats, pathlib, sys
from tsdaip.cli import main
prof = cProfile.Profile()
prof.enable()
main(sys.argv[1:])              # invoke with the real dictionary + works
prof.disable()
prof.dump_stats("profiling/pan_tadeusz.prof")
pstats.Stats("profiling/pan_tadeusz.prof").sort_stats("cumulative").print_stats(30)
```
`BOTTLENECKS.md` discusses the likely hotspots (dictionary line-parse loop dominates; tokenization regex on works; `Counter.update` on letter histograms) and *suggests* — but does not implement — optimisations (compile regex once, build dict set as `frozenset`, parallelise per-file).

---

## Jupyter notebook (`notebooks/pan_tadeusz_analysis.ipynb`)

**Reproducibility rule:** the notebook imports everything via the installed
package (`from tsdaip.dictionary import dictionary_stats`, etc.) — never
`sys.path.append`, never relative `../src` hacks. Data paths come from a
single top cell with `pathlib.Path` variables that point at the user's
local copy of the data files; running it on a fresh machine only requires
editing that one cell. The notebook is committed in *executed* form so the
grader sees the outputs without needing the 71 MB dictionary, but is also
runnable end-to-end during the exam.

Sections:
1. Load dictionary + works via the library.
2. Dictionary stats — tables + letter-frequency bar chart.
3. Works stats — totals vs. per-file.
4. Words in *Pan Tadeusz* missing from modern Polish dict — top 30 with counts (archaic spelling like *piérwsza*, *grzéch*).
5. Top-N word frequencies per file.
6. Similarity criterion — formula, table of pairwise scores, heatmap, one-vs-rest bar charts.
7. Conclusions: what the missing words reveal about 19th-century vs. modern Polish; whether the two editions score as "same author"; limits of the criterion.

---

## Packaging (`pyproject.toml` essentials)
- `[build-system]` setuptools.
- `[project]` name `tsdaip`, version `0.1.0`, deps `numpy`, `pandas`, `matplotlib`.
- `[project.optional-dependencies]` `dev = ["pytest", "pytest-cov", "pylint"]`, `notebook = ["jupyter"]`.
- `[project.scripts] tsdaip = "tsdaip.cli:main"`.
- Verify: `pip install ./tsdaip-repo` then `tsdaip --help` works from any cwd.

---

## Git workflow
1. `git init`, first commit = scaffold + tests + docs on `main`.
2. Develop on a feature branch (`feat/canonical-assignment`).
3. Open a **Pull Request** into `main` that introduces the installable package — this PR is what's graded ("possibility to install should be introduced as a PR").
4. Avoid committing the 71 MB `odm.txt` to the repo — reference it via README and a `.gitignore` rule; keep only tiny fixtures in `tests/data/`.

---

## End-to-end verification
After implementation, run from repo root:

The repo root is the existing `Tornike_Sikharulidze_TSDAIP/` directory,
which already contains the `task/` data folder, so paths are relative to
that root (no `../task/...`).

```bash
pip install -e .[dev]
pytest --cov=tsdaip --cov-report=term-missing
pylint src/tsdaip                # aim ≥ 8.0
tsdaip \
  --dictionary task/odm.txt \
  --works "task/Pan Tadeusz text.txt,task/Pan Tadeusz Gutenberg.txt" \
  --output out/report.txt \
  --all-stats --no-words --frequencies 20
python profiling/profile_run.py [same args]
jupyter nbconvert --to notebook --execute notebooks/pan_tadeusz_analysis.ipynb
```

All four must succeed. The report file, two PNG charts, the `.prof` dump + `BOTTLENECKS.md`, the executed notebook, and the pylint/coverage outputs are the artefacts to show during the exam.

---

## Critical files to be created
- `pyproject.toml`
- `src/tsdaip/{__init__,language,dictionary,works,analysis,plotting,reporting,cli}.py`
- `tests/test_*.py` + `tests/data/*`
- `notebooks/pan_tadeusz_analysis.ipynb`
- `profiling/profile_run.py` + `BOTTLENECKS.md`
- `README.md`, `.gitignore`, `LICENSE`
