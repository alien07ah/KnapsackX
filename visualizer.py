"""Plot benchmark results from ``results/race_scores.csv``.

Saves ``results/fun_graphs.png`` next to this file. Pass ``--show`` to also
open an interactive window (not done by default, so the script is safe to
run headless / in CI).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless-safe; --show still works via plt.show below
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent


def plot(table: pd.DataFrame, output: Path, show: bool = False) -> None:
    fig, (ax_time, ax_points) = plt.subplots(2, 1, figsize=(10, 6))

    ax_time.plot(table["Toys"], table["DP Time"], "o-", label="Smart Chart (DP)")
    ax_time.plot(table["Toys"], table["B&B Time"], "s-", label="Clever Maze (B&B)")
    ax_time.set_xlabel("Number of Toys")
    ax_time.set_ylabel("Time (seconds)")
    ax_time.set_title("Who is Faster?")
    ax_time.legend()

    ax_points.plot(table["Toys"], table["DP Points"], "o-", label="DP Points (optimal)")
    ax_points.plot(table["Toys"], table["B&B Points"], "s-", label="B&B Points (optimal)")
    ax_points.plot(
        table["Toys"], table["Greedy 0/1 Points"], "d--", label="Greedy 0/1 Points"
    )
    ax_points.plot(
        table["Toys"],
        table["Greedy Fractional Points"],
        "^:",
        label="Greedy Fractional (upper bound, may split an item)",
    )
    ax_points.set_xlabel("Number of Toys")
    ax_points.set_ylabel("Points")
    ax_points.set_title("Who Gets More Points?")
    ax_points.legend()

    fig.tight_layout()
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output)
    print(f"Wrote {output}")
    if show:
        plt.show()
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path, default=BASE_DIR / "results" / "race_scores.csv"
    )
    parser.add_argument(
        "--output", type=Path, default=BASE_DIR / "results" / "fun_graphs.png"
    )
    parser.add_argument("--show", action="store_true", help="also open a window")
    args = parser.parse_args()
    if not args.input.exists():
        raise SystemExit(
            f"{args.input} not found - run tester.py first to generate it."
        )
    plot(pd.read_csv(args.input), args.output, show=args.show)


if __name__ == "__main__":
    main()
