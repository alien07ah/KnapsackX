"""Benchmark the KnapsackX solvers on seeded random instances.

Writes ``results/race_scores.csv`` next to this file (regardless of the
working directory) and prints the table. Instances are generated with a
fixed seed, so the *points* columns are reproducible; times and memory
deltas vary by machine and are only indicative.

Note the two greedy columns: "Greedy 0/1" is a real packing, while
"Greedy fractional" may split one item, so it is an upper bound that can
exceed the DP / branch-&-bound optimum. That is expected, not a bug.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from knapsack import clever_maze, greedy_01, quick_guess, smart_chart

RESULTS_DIR = Path(__file__).resolve().parent / "results"


def make_toys(num_toys: int, max_size: int, seed: int = 42):
    """Deterministic random instance: sizes 1-30, points 1-100."""
    import random

    rng = random.Random(seed)
    sizes = [rng.randint(1, 30) for _ in range(num_toys)]
    points = [rng.randint(1, 100) for _ in range(num_toys)]
    return sizes, points, max_size


def race_them(toy_counts=(5, 10, 15, 20), backpack_size: int = 50) -> pd.DataFrame:
    scores = []
    for num in toy_counts:
        sizes, points, max_size = make_toys(num, backpack_size)
        greedy_points, _ = greedy_01(sizes, points, max_size)
        fractional_points, _ = quick_guess(sizes, points, max_size)
        dp_points, _, dp_time, dp_mem = smart_chart(sizes, points, max_size)
        bb_points, _, bb_time, bb_mem = clever_maze(sizes, points, max_size)
        assert dp_points == bb_points, "DP and branch & bound must agree"
        scores.append(
            {
                "Toys": num,
                "Greedy 0/1 Points": greedy_points,
                "Greedy Fractional Points": round(fractional_points, 2),
                "DP Points": dp_points,
                "B&B Points": bb_points,
                "DP Time": round(dp_time, 6),
                "B&B Time": round(bb_time, 6),
                "DP Memory": round(dp_mem, 2),
                "B&B Memory": round(bb_mem, 2),
            }
        )
    return pd.DataFrame(scores)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=RESULTS_DIR / "race_scores.csv",
        help="where to write the CSV (default: results/race_scores.csv)",
    )
    args = parser.parse_args()
    table = race_them()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output, index=False)
    print(table.to_string(index=False))
    print(f"\nWrote {args.output}")


if __name__ == "__main__":
    main()
