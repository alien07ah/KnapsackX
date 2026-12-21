# Contributing to KnapsackX

Thanks for your interest! This is a small educational project comparing
knapsack algorithms; contributions that keep it clear and correct are welcome.

## Getting set up

```bash
git clone https://github.com/dev-p-riya/KnapsackX.git
cd KnapsackX
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## Guidelines

- **Keep the core dependency-free.** `knapsack.py` should stay standard
  library only; new dependencies belong in the benchmark/plot scripts.
- **Be honest about fractional vs 0/1.** Any greedy result that can split an
  item must be labelled as a fractional upper bound, never as a packing or
  as "beating" the optimum.
- **Exact solvers must agree.** If you change DP or branch & bound, the
  random-instance agreement test must still pass, and new behaviour needs a
  test with a known optimum.
- **Validate inputs.** Solvers should raise `TypeError`/`ValueError` with a
  clear message rather than crash or silently return nonsense.
- Run the full test suite before opening a pull request, and describe what
  you changed and why in the PR description.

## Reporting bugs

Open an issue with the smallest input that reproduces the problem
(sizes, points, capacity), what you expected, and what you got.
