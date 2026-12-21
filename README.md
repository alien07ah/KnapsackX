# KnapsackX

[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-unittest-brightgreen.svg)](#running-the-tests)

Three classic algorithms for the **knapsack problem**, implemented in plain
Python and benchmarked against each other: given items with a size and a
value ("points"), pack a backpack of fixed capacity to maximise total points.

**Live demo:** https://dev-p-riya.github.io/knapsackx.html
(interactive companion demo: https://dev-p-riya.github.io/knapsackx-demo.html)

## The one subtlety that matters: fractional vs 0/1

There are two versions of this problem, and this repo contains solvers for
both — mixing them up makes the numbers look wrong:

- **0/1 knapsack** — each item is taken whole or not at all. This is the
  real packing problem. DP and branch & bound solve it exactly.
- **Fractional knapsack** — you may take a *fraction* of an item. Greedy by
  value-per-size is optimal here, but the answer is **not a real packing**
  and its value can be *higher* than the 0/1 optimum. It is best read as an
  upper bound.

So when the fractional greedy "beats" DP in the table below, that is
expected: it cheated by splitting an item. A whole-item (0/1) greedy column
is included for a fair comparison.

## Algorithms

| Function | Method | Exact? | Time | Extra memory |
|---|---|---|---|---|
| `quick_guess` (`fractional_knapsack`) | Greedy by points/size, last item may be split | Exact for the *fractional* problem; upper bound for 0/1 | O(n log n) | O(n) |
| `greedy_01` | Greedy by points/size, whole items only | No — feasible but can be suboptimal | O(n log n) | O(n) |
| `smart_chart` (`knapsack_dp`) | Dynamic programming table | Yes (0/1 optimum) | O(n · capacity) | O(n · capacity) |
| `clever_maze` (`knapsack_branch_and_bound`) | Best-first branch & bound, fractional-relaxation bound | Yes (0/1 optimum) | Exponential worst case, heavily pruned in practice | O(nodes queued) |
| `super_hero` (`solve_knapsack`) | Dispatcher: DP for small tables, B&B up to 30 items, fractional greedy beyond | Exact except in the large fractional case (documented in the docstring) | — | — |

The playful original names are kept, with descriptive aliases alongside.

## Setup

The core solver (`knapsack.py`) uses only the Python standard library
(Python 3.9+). The benchmark and plotting scripts need `pandas` and
`matplotlib`; `psutil` is optional and only used for memory reporting.

**Linux / macOS**

```bash
git clone https://github.com/dev-p-riya/KnapsackX.git
cd KnapsackX
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/dev-p-riya/KnapsackX.git
cd KnapsackX
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Usage

```python
from knapsack import smart_chart, clever_maze, greedy_01, quick_guess

sizes  = [10, 20, 30]    # item sizes
points = [60, 100, 120]  # item values
capacity = 50

best, picked, seconds, mem_mb = smart_chart(sizes, points, capacity)
print(best, picked)          # 220 [0, 1, 1]  <- exact 0/1 optimum

best, picked, seconds, mem_mb = clever_maze(sizes, points, capacity)
print(best, picked)          # 220 [0, 1, 1]  <- same optimum, found by search

print(greedy_01(sizes, points, capacity))    # (160, [1, 1, 0]) feasible, suboptimal
print(quick_guess(sizes, points, capacity))  # (240.0, [1.0, 1.0, 0.667]) fractional bound
```

Inputs are validated: mismatched list lengths, non-integer or negative
sizes/points, and negative capacity raise `TypeError`/`ValueError` with a
message naming the offending element.

Benchmark and plot:

```bash
python tester.py        # writes results/race_scores.csv
python visualizer.py    # writes results/fun_graphs.png (--show for a window)
```

(On Windows, use `py` instead of `python` if `python` is not on PATH.)

## Benchmark results

Seeded random instances (sizes 1–30, points 1–100, capacity 50, seed 42),
from [`results/race_scores.csv`](results/race_scores.csv). Points columns are
reproducible; timings vary by machine.

| Toys | Greedy 0/1 | Greedy fractional (bound) | DP (optimal) | B&B (optimal) |
|---:|---:|---:|---:|---:|
| 5  | 156 | 174.29 | 174 | 174 |
| 10 | 411 | 413.40 | 411 | 411 |
| 15 | 357 | 368.81 | 357 | 357 |
| 20 | 664 | 700.50 | 692 | 692 |

![Benchmark graphs](results/fun_graphs.png)

Reading the table: DP and branch & bound always agree (both exact). The
fractional greedy sits above them because it splits an item; the 0/1 greedy
sits at or below them because it commits early and can miss better
combinations.

## Running the tests

```bash
python -m unittest discover -s tests -v
```

The suite checks a known optimum (220 for the textbook instance above),
DP/branch-&-bound agreement and the greedy ≤ optimum ≤ fractional bound on
60 seeded random instances, edge cases (empty input, zero capacity,
oversized item, everything fits), and input validation.

## Project structure

```
knapsack.py      solvers (standard library only)
tester.py        seeded benchmark -> results/race_scores.csv
visualizer.py    plots -> results/fun_graphs.png
tests/           unittest suite
results/         benchmark CSV + graph
```

## Limitations

- Sizes, points and capacity must be integers (DP indexes its table by
  capacity); scale decimal inputs to integers first.
- DP memory grows with `n × capacity`, so very large capacities are better
  served by branch & bound (small n) or greedy (large n, approximate).
- Branch & bound is exponential in the worst case; adversarial instances
  with many near-equal value densities prune poorly.
- `super_hero` falls back to the *fractional* greedy for large inputs, so
  its result there is an upper bound that may split one item — use
  `greedy_01` when you need a feasible packing at that size.
- Memory deltas in the benchmark are coarse RSS readings (and 0.0 when
  `psutil` is not installed); treat them as indicative only.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE) © dev-p-riya
