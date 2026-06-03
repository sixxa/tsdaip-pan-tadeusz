# Profiling — bottleneck analysis

Run command:

```bash
python profiling/profile_run.py \
  --dictionary task/odm.txt \
  --works "task/Pan Tadeusz text.txt,task/Pan Tadeusz Gutenberg.txt" \
  --output out/report.txt \
  --all-stats --no-words --frequencies 20
```

Total wall time: **~47.5 s** for the full pipeline on a 71 MB dictionary
(~4.8 M unique forms) and ~250 k tokens across the two works. Top-30
cumulative-time entries are dumped to `pan_tadeusz_top.txt`; the binary
profile is `pan_tadeusz.prof`

## Where the time goes

| Rank | Symbol | Cum. time | Share | Notes |
|------|--------|-----------|-------|-------|
| 1 | `dictionary.dictionary_stats` | **40.3 s** | 85 % | Streams all 4.8 M dictionary entries and walks each character to update `letter_counts` / `other_char_counts`. |
| 2 | `language.Language.is_letter` | 13.8 s | 29 % | Called once per character — ~59 M calls. Most of its own time (~9.3 s) is `str.casefold()`. |
| 3 | `str.casefold` | 9.3 s | 20 % | Called from `is_letter`. We casefold the same character ~60 M times. |
| 4 | `dictionary.load_dictionary_set` | 3.7 s | 8 % | Second pass over the dictionary (needed only when `--no-words` is set). |
| 5 | `reporting.write_report` + helpers | 2.3 s | 5 % | `top_with_ties` + `sorted` on the 4.8 M-entry Counter dominates this. |
| 6 | `works.tokenize` + `_scan_file` | 0.6 s | 1 % | Works analysis is negligible — the works are 1000× smaller than the dict. |

## Identified bottlenecks

1. **Per-character `is_letter` calls dominate.** ~59 M Python-level method
   calls, each performing a `casefold()` and a set membership test. This
   is the single largest opportunity.
2. **Two passes over the dictionary** when both `--dictionary-stats` and
   `--no-words` are set. `dictionary_stats` already builds a Counter of
   every form; we discard it and re-stream the file to build the set.
3. **`top_with_ties` on a 4.8 M-row Counter** calls `sorted` on the
   whole sequence even though only the top 10 (+ ties) are needed.
4. **Per-token character loop inside `_scan_file`** does the same
   `is_letter`/`casefold` work for the works files — negligible at this
   scale but symmetric to the dictionary cost.

