# STATUS

## What was built

A local-first Python CLI for indie authors calculating Amazon KDP print and
ebook pricing, royalty tiers, and break-even points, with local JSON storage
of pricing scenarios.

Files:
- `kdp_cli.py` — executable CLI (ebook, print, break-even, scenario commands)
- `kdp_calc.py` — pricing/royalty/break-even math
- `kdp_storage.py` — local JSON scenario storage
- `tests/test_kdp.py` — 23 unit tests (royalty math, break-even, storage, CLI smoke tests)
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `README.md` — warm, step-by-step usage with copy-paste commands, credits Asdale Dynamics, LLC
- `.gitignore` — excludes __pycache__, *.pyc, .kdp-cli/
- `idea.md` — product idea record with VERDICT: BUILD
- `STATUS.md` — this file

## How to run it

Requirements: Python 3 (standard library only, no dependencies, no network).

```bash
python3 kdp_cli.py --help
python3 kdp_cli.py ebook 7.99 --size-mb 3 --option 70
python3 kdp_cli.py print 13.99 200 --ink bw
python3 kdp_cli.py break-even print 200 --ink bw
python3 kdp_cli.py break-even ebook --size-mb 3 --option 70
python3 kdp_cli.py scenario save my-book print 13.99 200 --ink bw
python3 kdp_cli.py scenario list
python3 kdp_cli.py scenario show my-book
```

Storage location: `~/.kdp-cli/scenarios.json` by default, or `$KDP_DATA_DIR/scenarios.json`.

## Verification results

- `python3 -m unittest discover -s tests`: **23 tests, OK** (print math, ebook math, storage, CLI smoke tests, royalty edge cases).
- CLI smoke paths (ebook, print, break-even print/ebook, scenario save/list/show): all run and produce JSON output.
- No TODOs, stubs, or placeholder content anywhere.
- No API keys, secrets, or personal data in any file.
- No `.github/workflows` directory.
- Git initialized at `/workspace/kilo-lab/kdp-price-calculator-cli`, commits on `main`, nothing pushed, no remote created.
- LICENSE copyright line is exactly: `Copyright (c) 2026 Asdale Dynamics, LLC`
- Asdale Dynamics, LLC credited in README.

```
main c3cea70 Add STATUS.md
main 7c2b9d1 Remove __pycache__ and add .gitignore
main d9bd7ef Initial release: KDP price calculator CLI
```

## Known gaps

- Printing costs are estimates ($2.15 base + $0.015/page black & white;
  $3.85 base + $0.07/page color). Confirm current KDP printing costs before
  publishing; they are not live KDP quotes.
- Currency is hard-coded to USD ($).
- Ebook delivery cost uses $0.15/MB with $0.01 minimum; KDP terms may change.
- No config file; storage path is set via the `KDP_DATA_DIR` environment variable.
- Scenario storage appends by name; saving the same name twice creates a duplicate entry.
- This tool is for pricing math only, not publishing or distribution advice.
