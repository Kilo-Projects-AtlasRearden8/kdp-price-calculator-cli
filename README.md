# KDP Price Calculator CLI

A friendly, local-first Python command-line tool for indie authors and
self-publishers selling on Amazon KDP. It estimates print and ebook pricing,
royalty tiers, and break-even points, and remembers your pricing scenarios in
local JSON. No accounts, API keys, or internet connection required.

Built by **Asdale Dynamics, LLC** (Dylan Asdale, Indiana) for indie authors
who want plain, repeatable pricing math instead of guessing or hand-built
spreadsheets.

---

## Why this exists

Pricing a KDP book is harder than it looks. Print royalties depend on page
count and ink type. Ebook royalties jump between 35% and 70% depending on your
price, and the 70% option subtracts a delivery fee based on file size. Do the
math wrong and you price below break-even or leave money on the table.

Dylan Asdale — a registered nurse turned AI author and founder of Asdale
Dynamics, LLC — built this tool while pricing his own book, *The Massive AI
Manual*. He needed something plain, step by step, and local. This is it.

---

## What it does

| Task | Command |
|------|---------|
| Ebook royalty estimate | `python3 kdp_cli.py ebook 7.99 --size-mb 3 --option 70` |
| Paperback royalty estimate | `python3 kdp_cli.py print 13.99 200 --ink bw` |
| Print break-even price | `python3 kdp_cli.py break-even print 200 --ink bw` |
| Ebook break-even price | `python3 kdp_cli.py break-even ebook --size-mb 3 --option 70` |
| Save a pricing scenario | `python3 kdp_cli.py scenario save my-book ebook 7.99 --size-mb 3 --option 70` |
| List saved scenarios | `python3 kdp_cli.py scenario list` |
| Show a saved scenario | `python3 kdp_cli.py scenario show my-book` |

All commands print JSON, so they're easy to read and easy to script.

---

## Install

Nothing to install. Python 3 only, standard library, no dependencies:

```bash
python3 kdp_cli.py --help
```

Make it executable if you like:

```bash
chmod +x kdp_cli.py
./kdp_cli.py --help
```

---

## Usage — step by step

### Ebook royalty

Estimate what you earn on a $7.99 ebook that's 3 MB, using the 70% royalty
option:

```bash
python3 kdp_cli.py ebook 7.99 --size-mb 3 --option 70
```

Sample output:

```json
{
  "kind": "ebook",
  "price": 7.99,
  "royalty_option": 70,
  "eligible": true,
  "royalty": 5.28,
  "delivery_cost": 0.45,
  "net_after_delivery": 7.54
}
```

The 70% option only applies to prices from $2.99 to $9.99. Outside that range,
KDP pays 35% instead:

```bash
python3 kdp_cli.py ebook 4.99 --option 35
```

### Paperback royalty

Estimate royalties on a 200-page black-and-white paperback priced at $13.99:

```bash
python3 kdp_cli.py print 13.99 200 --ink bw
```

For a color interior:

```bash
python3 kdp_cli.py print 17.99 200 --ink color
```

### Break-even price

Find the lowest price at which you earn $0 or more:

```bash
python3 kdp_cli.py break-even print 200 --ink bw
python3 kdp_cli.py break-even ebook --size-mb 3 --option 70
```

### Save and revisit scenarios

Save a scenario so you can come back to it later:

```bash
python3 kdp_cli.py scenario save "massive-ai-manual" print 13.99 200 --ink bw
```

See everything you've saved:

```bash
python3 kdp_cli.py scenario list
```

Open one back up:

```bash
python3 kdp_cli.py scenario show "massive-ai-manual"
```

---

## Where your data lives

Scenarios are stored locally in JSON. By default they live at:

```
~/.kdp-cli/scenarios.json
```

Store them somewhere else with the `KDP_DATA_DIR` environment variable:

```bash
KDP_DATA_DIR=./kdp_data python3 kdp_cli.py scenario save my-book print 13.99 200 --ink bw
```

Nothing ever leaves your computer.

---

## Tests

Run the offline test suite:

```bash
python3 -m unittest discover -s tests
```

Tests cover print and ebook royalty math, break-even prices, delivery costs,
tier eligibility, and local JSON storage. No network required.

---

## Math notes

These are planning estimates, not KDP quotes. Confirm current KDP printing
costs and royalty terms before publishing.

- **Paperback:** 60% of list price minus printing cost. Estimated printing
  cost: $2.15 base + $0.015/page (black & white) or $3.85 base + $0.07/page
  (color). Earnings never go below $0.
- **Ebook 70% option:** Prices $2.99–$9.99. Pays 70% of (price − delivery).
  Delivery is $0.15 per MB, minimum $0.01.
- **Ebook 35% option:** Pays 35% of list price, no delivery deduction.

---

## Credits

Created by **Asdale Dynamics, LLC** — Dylan Asdale, registered nurse turned AI
author and founder of Asdale Dynamics, LLC (Indiana, formed October 2026).
Plain English, step by step, never condescending.

---

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See [LICENSE](LICENSE).
