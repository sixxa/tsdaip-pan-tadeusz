# tsdaip — Tornike Sikharulidze, Data in Python (Spring 25/26)

Final assignment: analyse the language of a Master of Literature against a
full language dictionary. The reference instance uses Adam Mickiewicz's
*Pan Tadeusz* (two editions) compared to the **sjp.pl** inflected-forms
dictionary of Polish.

The package is generic — any language with a similar dictionary format
(`base, form1, form2, ...`) is supported by adding a `Language` profile
in `tsdaip/language.py`.

## Install

```bash
pip install .
# or, for development:
pip install -e .[dev]
```

The console entry point is `tsdaip`.

## Usage

```bash
tsdaip \
  --dictionary task/odm.txt \
  --works "task/Pan Tadeusz text.txt,task/Pan Tadeusz Gutenberg.txt" \
  --output out/report.txt \
  --all-stats --no-words --frequencies 20
```

Arguments:

| Flag | Description |
|------|-------------|
| `--dictionary PATH` | Path to a language-dictionary text file (one entry per line, forms separated by `", "`). |
| `--works a.txt,b.txt` | Comma-separated list of one or more text files with the Master's works. |
| `--output PATH` | Output report file. Charts are saved alongside (`<output>.freq.png`, `<output>.similarity_matrix.png`, `<output>.vs_<i>_<name>.png`). |
| `--dictionary-stats` | Emit the dictionary-statistics block. |
| `--works-stats` | Emit the works-statistics block. |
| `--all-stats` | Equivalent to `--dictionary-stats --works-stats`. |
| `--no-words` | List words present in the works but absent from the dictionary. |
| `--frequencies N` | Compute and report the top-N frequencies per file and the pairwise similarity matrix. |
| `--language CODE` | Language profile (default `pl`). |

cli.py : main()
  │
  ├─ build_parser()              ← reads your command-line flags (argparse)
  ├─ get_language()              ← language.py   (pick PL/EN/ES)
  │
  ├─ dictionary_stats()          ← dictionary.py   (if --dictionary-stats / --all-stats)
  ├─ works_stats()               ← works.py        (if --works-stats / --all-stats)
  ├─ load_works()                ← works.py        (if --no-words or --frequencies)
  ├─ load_dictionary_set()       ← dictionary.py   (if --no-words)
  ├─ no_words()                  ← analysis.py     (if --no-words)
  ├─ frequencies()               ← analysis.py     (if --frequencies)
  ├─ pairwise_similarity()       ← analysis.py     (if --frequencies + 2+ files)
  │
  ├─ write_report()              ← reporting.py    (always — writes report.txt)
  │
  ├─ plot_frequencies()          ← plotting.py     (if --frequencies)
  ├─ plot_similarity_matrix()    ← plotting.py     (if --frequencies + 2+ files)
  └─ plot_one_vs_rest()          ← plotting.py     (loop, one per file)

### Flag-naming note

The course PDF reuses `--dictionary-stats` for *both* the dictionary block
and the works block. This implementation exposes both names explicitly (`--dictionary-stats`, `--works-stats`) and
a convenience flag (`--all-stats`) that toggles both. This is documented
intentionally.

## Layout

```
src/tsdaip/         library: language, dictionary, works, analysis, plotting, reporting, cli
tests/              pytest unit tests + tiny fixtures
notebooks/          Jupyter analysis notebook
profiling/          cProfile driver and BOTTLENECKS.md
scripts/            small wrappers around the library
```

## Tests

```bash
pytest --cov=tsdaip --cov-report=term-missing
```

## Profiling

```bash
python profiling/profile_run.py \
  --dictionary task/odm.txt \
  --works "task/Pan Tadeusz text.txt,task/Pan Tadeusz Gutenberg.txt" \
  --output out/report.txt --all-stats --no-words --frequencies 20
```

Outputs `profiling/pan_tadeusz.prof` (binary) and `profiling/pan_tadeusz_top.txt`
(text dump of the top 30 cumulative-time functions). See `profiling/BOTTLENECKS.md`
for analysis.

## License

MIT. The bundled Polish dictionary (`task/odm.txt`) is from sjp.pl under
its own combined GPL 2 / LGPL 2.1 / Apache 2.0 / CC-BY 4.0 license — see
`task/Final Assignment Spring 25 26 README.txt`.
