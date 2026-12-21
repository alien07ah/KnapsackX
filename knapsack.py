"""KnapsackX: three ways to pack a backpack, compared honestly.

The problem: given items with a size (weight) and points (value), and a
backpack with a fixed capacity, pick the items that maximise total points
without exceeding the capacity.

Solvers provided:

* :func:`quick_guess` -- greedy by points-per-size. This is the
  **fractional** knapsack solver: when the next item does not fit whole, it
  takes a fraction of it. That is optimal for the fractional problem, but
  the result is *not* a feasible 0/1 packing and its value can exceed the
  0/1 optimum. Treat it as an upper bound, not a packing.
* :func:`greedy_01` -- the same greedy order, but items are taken whole or
  not at all (feasible 0/1 packing, not guaranteed optimal).
* :func:`smart_chart` -- dynamic programming. Always returns the exact 0/1
  optimum. Pseudo-polynomial: O(n * capacity) time and memory.
* :func:`clever_maze` -- best-first branch & bound using the fractional
  relaxation as its upper bound. Always returns the exact 0/1 optimum and
  reconstructs its own selection (it does not borrow the DP answer).

:func:`super_hero` dispatches between them based on problem size.

The original playful names are kept; descriptive aliases
(``fractional_knapsack``, ``knapsack_dp``, ``knapsack_branch_and_bound``,
``solve_knapsack``) point at the same functions.

Only the standard library is required. ``psutil`` is used for memory
reporting when installed, and silently skipped when it is not.
"""

from __future__ import annotations

import heapq
import os
import time
from typing import List, Sequence, Tuple

try:  # Optional: only used to report memory use in benchmarks.
    import psutil

    _PROCESS = psutil.Process(os.getpid())
except ImportError:  # pragma: no cover - depends on environment
    psutil = None
    _PROCESS = None


def memory_usage() -> float:
    """Current resident memory in MiB, or 0.0 if psutil is unavailable."""
    if _PROCESS is None:
        return 0.0
    return _PROCESS.memory_info().rss / 1024 / 1024


def _validate(sizes: Sequence[int], points: Sequence[int], max_size: int) -> None:
    """Reject inputs the solvers cannot handle, with a clear message."""
    if len(sizes) != len(points):
        raise ValueError(
            f"sizes and points must have the same length "
            f"(got {len(sizes)} and {len(points)})"
        )
    if isinstance(max_size, bool) or not isinstance(max_size, int):
        raise TypeError("max_size (capacity) must be an integer")
    if max_size < 0:
        raise ValueError("max_size (capacity) must be >= 0")
    for i, (size, value) in enumerate(zip(sizes, points)):
        if isinstance(size, bool) or not isinstance(size, int):
            raise TypeError(f"sizes[{i}] must be an integer, got {size!r}")
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"points[{i}] must be an integer, got {value!r}")
        if size <= 0:
            raise ValueError(f"sizes[{i}] must be > 0, got {size}")
        if value < 0:
            raise ValueError(f"points[{i}] must be >= 0, got {value}")


class Toy:
    """One item: a size, its points, and its index in the input lists."""

    __slots__ = ("size", "points", "number", "awesomeness")

    def __init__(self, size: int, points: int, number: int):
        self.size = size
        self.points = points
        self.number = number
        self.awesomeness = points / size  # points per unit size

    def __lt__(self, other: "Toy") -> bool:
        # Highest points-per-size first; index breaks ties deterministically.
        return (-self.awesomeness, self.number) < (-other.awesomeness, other.number)

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Toy(size={self.size}, points={self.points}, number={self.number})"


def _sorted_toys(sizes: Sequence[int], points: Sequence[int]) -> List[Toy]:
    return sorted(Toy(sizes[i], points[i], i) for i in range(len(sizes)))


def quick_guess(
    sizes: Sequence[int], points: Sequence[int], max_size: int
) -> Tuple[float, List[float]]:
    """Fractional greedy: best points-per-size first, last item may be split.

    Returns ``(total_points, picked)`` where ``picked[i]`` is the fraction
    taken of item ``i`` (0.0-1.0). The total is a float and may exceed the
    0/1 optimum, because a fraction of an item is not a real packing.
    Optimal for the fractional knapsack problem. O(n log n).
    """
    _validate(sizes, points, max_size)
    picked = [0.0] * len(sizes)
    total_points = 0.0
    space_left = max_size
    for toy in _sorted_toys(sizes, points):
        if space_left <= 0:
            break
        if toy.size <= space_left:
            picked[toy.number] = 1.0
            total_points += toy.points
            space_left -= toy.size
        else:
            piece = space_left / toy.size
            picked[toy.number] = piece
            total_points += piece * toy.points
            space_left = 0
    return total_points, picked


def greedy_01(
    sizes: Sequence[int], points: Sequence[int], max_size: int
) -> Tuple[int, List[int]]:
    """0/1 greedy: best points-per-size first, items taken whole or skipped.

    Returns a feasible packing ``(total_points, picked)`` with ``picked[i]``
    in {0, 1}. Fast (O(n log n)) but not guaranteed optimal.
    """
    _validate(sizes, points, max_size)
    picked = [0] * len(sizes)
    total_points = 0
    space_left = max_size
    for toy in _sorted_toys(sizes, points):
        if toy.size <= space_left:
            picked[toy.number] = 1
            total_points += toy.points
            space_left -= toy.size
    return total_points, picked


def smart_chart(
    sizes: Sequence[int], points: Sequence[int], max_size: int
) -> Tuple[int, List[int], float, float]:
    """Dynamic programming: exact 0/1 optimum.

    Returns ``(best_points, picked, seconds, memory_delta_mb)``.
    O(n * capacity) time and memory, so it suits small/medium capacities.
    """
    _validate(sizes, points, max_size)
    start_time = time.perf_counter()
    start_mem = memory_usage()

    num_toys = len(sizes)
    chart = [[0] * (max_size + 1) for _ in range(num_toys + 1)]
    for i in range(1, num_toys + 1):
        size, value = sizes[i - 1], points[i - 1]
        row, prev = chart[i], chart[i - 1]
        for s in range(max_size + 1):
            if size <= s:
                take = prev[s - size] + value
                row[s] = take if take > prev[s] else prev[s]
            else:
                row[s] = prev[s]

    picked = [0] * num_toys
    s = max_size
    for i in range(num_toys, 0, -1):
        if chart[i][s] != chart[i - 1][s]:
            picked[i - 1] = 1
            s -= sizes[i - 1]

    return (
        chart[num_toys][max_size],
        picked,
        time.perf_counter() - start_time,
        memory_usage() - start_mem,
    )


class Path:
    """A branch-&-bound node: decisions made for the first ``step + 1`` toys."""

    __slots__ = ("step", "points", "size", "guess_max", "picked")

    def __init__(self, step, points, size, guess_max, picked=()):
        self.step = step
        self.points = points
        self.size = size
        self.guess_max = guess_max
        self.picked = picked  # original indices taken so far

    def __lt__(self, other: "Path") -> bool:
        return self.guess_max > other.guess_max  # best upper bound first


def guess_future(path: Path, toys: List[Toy], max_size: int, num_toys: int) -> float:
    """Fractional-relaxation upper bound for completing ``path``."""
    if path.size >= max_size:
        return float(path.points)
    total = float(path.points)
    current_size = path.size
    j = path.step + 1
    while j < num_toys and current_size + toys[j].size <= max_size:
        current_size += toys[j].size
        total += toys[j].points
        j += 1
    if j < num_toys:
        total += (max_size - current_size) * toys[j].awesomeness
    return total


def clever_maze(
    sizes: Sequence[int], points: Sequence[int], max_size: int
) -> Tuple[int, List[int], float, float]:
    """Branch & bound: exact 0/1 optimum, best-first search.

    Nodes are pruned when their fractional-relaxation upper bound cannot
    beat the best packing found so far. The winning selection is tracked
    during the search itself. Worst case is exponential, but pruning makes
    it fast on typical small/medium instances, including ones whose
    capacity is too large for the DP table.

    Returns ``(best_points, picked, seconds, memory_delta_mb)``.
    """
    _validate(sizes, points, max_size)
    start_time = time.perf_counter()
    start_mem = memory_usage()

    toys = _sorted_toys(sizes, points)
    num_toys = len(toys)

    # Seed the incumbent with the 0/1 greedy packing so pruning starts early.
    best_points, greedy_picked = greedy_01(sizes, points, max_size)
    best_picked = tuple(i for i, taken in enumerate(greedy_picked) if taken)

    start_path = Path(-1, 0, 0, 0.0)
    start_path.guess_max = guess_future(start_path, toys, max_size, num_toys)
    line = [start_path]
    heapq.heapify(line)

    while line:
        path = heapq.heappop(line)
        if path.guess_max <= best_points:
            continue  # cannot beat the incumbent
        next_step = path.step + 1
        if next_step >= num_toys:
            continue
        toy = toys[next_step]

        # Branch 1: take the toy (if it fits).
        if path.size + toy.size <= max_size:
            new_points = path.points + toy.points
            new_picked = path.picked + (toy.number,)
            if new_points > best_points:
                best_points = new_points
                best_picked = new_picked
            take_path = Path(next_step, new_points, path.size + toy.size, 0.0, new_picked)
            take_path.guess_max = guess_future(take_path, toys, max_size, num_toys)
            if take_path.guess_max > best_points:
                heapq.heappush(line, take_path)

        # Branch 2: skip the toy.
        skip_path = Path(next_step, path.points, path.size, 0.0, path.picked)
        skip_path.guess_max = guess_future(skip_path, toys, max_size, num_toys)
        if skip_path.guess_max > best_points:
            heapq.heappush(line, skip_path)

    picked = [0] * num_toys
    for i in best_picked:
        picked[i] = 1
    return (
        best_points,
        picked,
        time.perf_counter() - start_time,
        memory_usage() - start_mem,
    )


def super_hero(sizes, points, max_size):
    """Pick a solver by problem size and return ``(total_points, picked)``.

    * Small DP table (n * capacity <= 5000): exact DP.
    * Up to 30 items: exact branch & bound.
    * Larger: fractional greedy -- fast, but the result may include a
      fraction of one item and is an upper bound, not a 0/1 packing.
      Use :func:`greedy_01` if you need a feasible packing at that size.
    """
    _validate(sizes, points, max_size)
    num_toys = len(sizes)
    if num_toys * max_size <= 5000:
        return smart_chart(sizes, points, max_size)[:2]
    if num_toys <= 30:
        return clever_maze(sizes, points, max_size)[:2]
    return quick_guess(sizes, points, max_size)


# Descriptive aliases for readers who prefer standard algorithm names.
fractional_knapsack = quick_guess
knapsack_dp = smart_chart
knapsack_branch_and_bound = clever_maze
solve_knapsack = super_hero

__all__ = [
    "Toy",
    "Path",
    "memory_usage",
    "quick_guess",
    "greedy_01",
    "smart_chart",
    "clever_maze",
    "guess_future",
    "super_hero",
    "fractional_knapsack",
    "knapsack_dp",
    "knapsack_branch_and_bound",
    "solve_knapsack",
]
