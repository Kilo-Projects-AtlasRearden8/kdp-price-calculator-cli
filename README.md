# KDP Price Calculator CLI

A local-first Python command-line tool for indie authors and self-publishers
who sell on Amazon KDP. It estimates print and ebook pricing, royalty tiers,
and break-even points, and saves pricing scenarios to local JSON. No accounts,
API keys, or network access required.

Built by **Asdale Dynamics, LLC** (Dylan Asdale, Indiana) for indie authors
who want plain, repeatable pricing math instead of guessing or hand-built
spreadsheets.

## What it does

- Ebook royalty estimates for the 35% and 70% KDP royalty options, including
  delivery cost under the 70% option.
- Paperback royalty estimates (60% of list price less printing cost) with
  configurable page count and ink type (black & white or color).
- Break-even prices for print books and ebooks.
- Save, list, and show pricing scenarios in local JSON storage.

## Install

No installation required. Python 3 only, standard library, no dependencies:

```bash
python3 kdp_cli.py --help
```

Make it executable if you like:

```bash
chmod +x kdp_cli.py
./kdp_cli.py --help
```

## Usage

Estimate ebook royalty at $7.99, 3 MB file, 70% option:

```bash
python3 kdp_cli.py ebook 7.99 --size-mb 3 --option 70
```

Estimate ebook royalty at $4.99 under the 35% option:

```bash
python3 kdp_cli.py ebook 4.99 --option 35
```

Estimate paperback royalty for a 200-page black-and-white book at $13.99:

```bash
python3 kdp_cli.py print 13.99 200 --ink bw
```

Estimate paperback royalty for a 200-page color book at $17.99:

```bash
python3 kdp_cli.py print 17.99 200 --ink color
```

Find the break-even price for a 200-page black-and-white paperback:

```bash
python3 kdp_cli.py break-even print 200 --ink bw
```

Find the break-even price for a 3 MB ebook under the 70% option:

```bash
python3 kdp_cli.py break-even ebook --size-mb 3 --option 70
```

Save a pricing scenario:

```bash
python3 kdp_cli.py scenario save my-book ebook 7.99 --size-mb 3 --option 70
```

List saved scenarios:

```bash
python3 kdp_cli.py scenario list
```

Show a saved scenario:

```bash
python3 kdp_cli.py scenario show my-book
```

## Storage

Scenarios are stored locally in JSON. By default they live at
`~/.kdp-cli/scenarios.json`. Set the `KDP_DATA_DIR` environment variable to
store them somewhere else:

```bash
KDP_DATA_DIR=./kdp_data python3 kdp_cli.py scenario save my-book print 13.99 200 --ink bw
```

## Tests

Run the offline test suite:

```bash
python3 -m unittest discover -s tests
```

## Math notes

- Paperback royalty: 60% of list price minus printing cost. Printing cost is
  an estimate ($2.15 base + $0.015/page black & white; $3.85 base +
  $0.07/page color). Confirm current KDP printing costs before publishing.
- Ebook 70% option applies to prices from $2.99 to $9.99; delivery is
  $0.15 per MB (minimum $0.01). Ebook 35% option pays 35% of list price.
- These are planning estimates, not KDP quotes.

## Credits

Created by **Asdale Dynamics, LLC** — Dylan Asdale, registered nurse turned AI
author and founder of Asdale Dynamics, LLC (Indiana, formed October 2026).
Plain English, step by step, never condescending.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See [LICENSE](LICENSE).
