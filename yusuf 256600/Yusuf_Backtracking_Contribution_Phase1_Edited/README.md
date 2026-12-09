# Yusuf’s Backtracking Contribution

This folder contains the assigned Knight’s Tour backtracking work:

- `src/backtracking.py`: depth-first backtracking solver with optional Warnsdorff move ordering, optional limits, and structured result metrics.
- `src/solution_validation.py`: independent validation for open and closed tours.
- `run_experiments.py`: 10 repeated runs on 5×5, 6×6, and 8×8 boards, starting at `(0, 0)`.
- `results/backtracking_raw_runs.csv`: one row for each of the 30 runs, including the full tour when found.
- `results/backtracking_summary.json`: environment metadata and per-size mean, median, standard deviation, best, and worst metrics.
- `Yusuf_Backtracking_Report.md`: methodology, measured results, discussion, complexity, references, integration interface, and AI-use disclosure.

## Run

From the contribution folder:

```bash
python3 run_experiments.py
```

## Call the solver

From the contribution folder, import `solve_backtracking`, `BacktrackingConfig`, and `validate_tour` from `src`. The result includes `found`, `termination_reason`, a validated `tour` when successful, a `best_candidate`, fitness, node/backtrack counts, elapsed time, and traced peak memory.

This folder is Yusuf’s contribution and can be merged into the shared project. Other members may use the validator and compare the result fields, but the solver does not depend on the GA or MA modules.


The Phase 1 feedback has been carried into the report through a focused review of backtracking and Warnsdorff-related studies, a comparison table with instances and reported outcomes, and a unified Phase 2 plan with its main risk. The backtracking solver leaves an already-active `tracemalloc` session running so a shared team benchmark harness can measure all algorithms consistently.
