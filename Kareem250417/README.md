# Kareem's Knight's Tour GA contribution

This folder contains a standalone genetic algorithm for the assigned Knight's Tour project, a repeatable experiment runner, and the generated run data.

## Contents

- `src/genetic_algorithm.py`: GA, configuration/result objects, and independent tour validator.
- `run_experiments.py`: ten seeded runs for each of three board sizes, plus a small one-factor parameter comparison on 6x6.
- `results/ga_raw_runs.csv`: one row per run, including seed, best fitness, success, runtime, and traced peak memory.
- `results/ga_summary.json`: grouped mean, median, standard deviation, best, worst, and success rate.
- `results/experiment_metadata.json`: Python/platform details and exact settings for each group.
- `Kareem_GA_Raw_Experiments.xlsx`: formatted workbook with summary formulas, charts, all 80 raw runs, and the MA integration API sheet.
- `Kareem_GA_Contribution_Report.md`: report text for the GA section.
- `GA_MA_Integration.md`: public function signatures and Hill Climbing neighbor-generation usage.

## Running one solve

```python
from src.genetic_algorithm import GAConfig, solve_genetic

result = solve_genetic(
    size=8,
    start=(0, 0),
    config=GAConfig(),
    seed=1234,
)
print(result.found, result.tour, result.quality_percent)
```

Coordinates are zero-based `(row, column)`. A valid tour is returned only if all `n*n` squares occur once, the first square is the requested start, and each consecutive pair is a legal knight move. A non-solution still returns the best candidate and its fitness for analysis.

## Reproducing the experiments

Run from this folder with Python 3.9 or newer:

```sh
python3 run_experiments.py
```

The reusable MA helpers are documented in `GA_MA_Integration.md`: `create_initial_population`, `fitness`, `tournament_select`, `crossover_candidates`, `generate_neighbor`, and `replace_population`. The latest 80-run set found tours in all ten 5x5 and 6x6 baseline runs and eight of ten 8x8 runs. On the 6x6 parameter sweep, 300 chromosomes with edge-recombination crossover outperformed a population of 100 and order crossover. The baseline uses 500 chromosomes, 400 generations, edge-recombination crossover, mutation probability 0.25, and a population restart after 100 generations without improvement. The seeds are fixed in the runner, so the stochastic runs can be reproduced. Runtime depends on the computer and Python version. Peak memory is Python-traced allocation, not total process memory. The saved timing and memory data were collected with `tracemalloc` instrumentation and were not rerun after the shared benchmark helper was added. Use `src/benchmarking.py` to measure complete GA, MA, and backtracking calls consistently; its harness owns the timing and memory trace. The solver leaves a trace active when it did not start that trace. Summary files also report fitness evaluation counts, including restart evaluations.

Closed-tour requests are rejected for odd square boards and square sizes below 6. The GUI should apply the same restriction.
