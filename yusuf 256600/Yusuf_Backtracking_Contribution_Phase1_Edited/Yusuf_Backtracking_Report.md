# Yusuf’s Contribution: Backtracking and Solution Validation

## 1. Purpose and scope

This contribution implements the Knight’s Tour backtracking solver, an independent solution validator, and a repeated-run experiment on 5×5, 6×6, and 8×8 boards. It solves an **open** tour: every square is visited once, but the final square is not required to move back to the starting square. All runs begin at row 0, column 0.

The Knight’s Tour is a Hamiltonian-path problem on a knight graph. Each board square is a vertex, and an edge joins two squares when a knight can move between them. A complete tour is a path that visits every vertex once.

### Phase 1 literature review and feedback applied

The Phase 1 feedback asked for a review of each approach using at least two papers and a comparison table that identifies the instance, result, and citation. For this contribution, the relevant approach is depth-first backtracking with Warnsdorff-style move ordering. Gordon and Slocum directly compared depth-first backtracking on the 8×8 board and found that results varied sharply with starting square and move order [1]. Fauzi et al. discuss BFS, DFS, and backtracking for the Knight’s Tour, but do not report enough reproducible instance and run details for a quantitative comparison [7]. Youngnoi’s study shows Warnsdorff-based board selection in a closed-tour text-encryption pipeline; its timing is not a standalone backtracking benchmark [8]. Lin and Wei provide a constructive-method comparison: their algorithm generates open or closed tours for tourable rectangular boards in linear time in board area [3].

| Study | Instance and conditions | Findings and relevance |
|---|---|---|
| Gordon and Slocum [1] | 8×8; 64 starts; two fixed move sequences; 50 seconds per run | Tours in 17% of runs for sequence A and 5% for B; means of 161 and 7 tours per run. This shows strong sensitivity to start and order; their fixed sequences differ from this solver’s dynamic Warnsdorff ordering. |
| Fauzi et al. [7] | Knight’s Tour search comparison; board size, run count, machine, and stopping conditions not reported clearly enough for replication | Qualitative BFS, DFS, and backtracking comparison, with no reliable numeric result for ranking. Useful as background, not as a controlled benchmark. |
| Youngnoi [8] | Closed-tour board selection in a text-encryption workflow; listed text lengths 100–5,000 characters | Board-search times of 0.091–0.129 ms in the reported cases. This is a Warnsdorff-style application, not a standalone backtracking timing series. |
| Lin and Wei [3] | Arbitrary rectangular n×m boards when a tour exists | Constructive open/closed tours in O(nm) time. This is a predictable alternative method, not a backtracking result. |

Together, these studies show why Phase 2 results must state the board, start square, move ordering, and stopping rule. The current implementation uses dynamic onward-degree ordering but still explores every eligible alternative, so Warnsdorff ordering changes the search order without removing backtracking or establishing a general runtime guarantee. The three current experiments all start at (0, 0), which is a narrow sample rather than a broad comparison.

## 2. State representation and algorithm

A search state consists of the current square, the ordered path so far, and a visited flag for each square. A square `(row, column)` is mapped to a row-major integer index, `row × board_size + column`. Legal knight neighbors are precomputed once at the start of a run.

The solver performs recursive depth-first search. At each state it gathers all adjacent unvisited squares and tries them in ascending order of their onward degree (the number of still-unvisited neighbors). Ties are broken by row-major index, making results repeatable. This is Warnsdorff-style move ordering. It is only an ordering heuristic: the solver still tries alternatives and backtracks, so it does not discard a legal candidate solely because of the heuristic.

The search succeeds when the path length equals the number of board squares. It returns a tour only after the separate validator accepts it. If a run is interrupted by a configured node or time limit, it must be reported as cut off, not as proof that no tour exists. Both limits are optional and were disabled for the reported experiments.

### Fitness and partial candidates

For reporting partial paths, fitness is the number of legal consecutive knight moves in the candidate path. The maximum open-tour fitness is `N − 1`, where `N = board_size²`. Quality is `100 × fitness / maximum_fitness`. For a complete valid tour, this score is 100%. The fitness score is a progress measure; it does not replace the full validity check.

## 3. Independent solution validation

`validate_tour` checks that a tour:

1. Has exactly `board_size²` squares and begins at the requested start square.
2. Contains only in-bounds coordinates.
3. Visits every square exactly once (no duplicates).
4. Uses a legal knight move between each consecutive pair.
5. For a requested closed tour, also has a legal move from its last square back to its first.

The validator is independent of the search’s visited flags and adjacency traversal. This separation reduces the risk that a search bookkeeping error is mistaken for a correct answer. The run script validates every returned tour again before counting it as a success.

## 4. Experimental setup

| Setting | Value |
|---|---|
| Board sizes | 5×5, 6×6, 8×8 |
| Repetitions | 10 per board size (30 total) |
| Start square | `(0, 0)` for all runs |
| Tour type | Open |
| Move ordering | Fewest onward unvisited moves first; row-major tie break |
| Randomness | None; solver is deterministic for fixed settings |
| Runtime environment | Python 3.9.6, macOS 15.6.1, arm64 |
| Time and memory | `perf_counter` and Python `tracemalloc`; adjacency construction and search are measured |

The 10 repetitions satisfy the repeated-run count used for the stochastic methods, but this solver is deterministic: repeated runs are not independent algorithmic trials. They are retained to show measurement variation and to keep the experiment table aligned with the other methods. Tour validation is performed outside the timed interval. The reported peak is traced Python allocation, not total process memory (RSS).

## 5. Results

Each board size succeeded in all 10 runs, and all returned tours passed the independent validator. Every run had 100% tour quality. Because ordering and starting conditions were fixed, node counts and backtracks were identical within each board size.

| Board | Success | Mean time (ms) | Median time (ms) | SD time (ms) | Best–worst time (ms) | Mean traced peak memory (KiB) | Best–worst memory (KiB) | Nodes expanded (all runs) | Backtracks (all runs) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5×5 | 10/10 (100%) | 0.211 | 0.209 | 0.012 | 0.199–0.230 | 8.14 | 5.94–19.55 | 25 | 0 |
| 6×6 | 10/10 (100%) | 0.322 | 0.312 | 0.020 | 0.307–0.371 | 9.08 | 6.45–26.91 | 36 | 0 |
| 8×8 | 10/10 (100%) | 0.762 | 0.708 | 0.109 | 0.663–0.936 | 14.75 | 11.27–30.49 | 64 | 0 |

The unexpectedly low node count and zero backtracks show that the selected move ordering found a direct tour for these three fixed start conditions. They do not show that backtracking never needs to retreat. Other starts, board shapes, tie-breaking rules, or a closed-tour requirement can lead to a much larger search. Sub-millisecond measurements are sensitive to interpreter and system noise, so the table should be read as measurements of this implementation and setup, not as a general runtime guarantee.

## 6. Complexity and limitations

Let `N` be the number of board squares. The search tree has depth at most `N`; each square has at most eight legal knight neighbors. A loose worst-case time bound is `O(8^N)` (also exponential when expressed in board area). The visited array, path, recursion stack, and precomputed adjacency list use `O(N)` space because the graph degree is bounded by eight. Warnsdorff ordering adds candidate sorting at each expanded state but does not improve the worst-case bound or remove the need for backtracking.

The experiments cover only three square boards, one starting square, and open tours. The observed lack of backtracking is a limitation of the sample, not an evaluation of difficult or unsatisfiable instances. A broader comparison should use the same board instances, start squares, machine, instrumentation, and stopping rules for backtracking, GA, and MA. The GA and MA are stochastic, while these backtracking runs are deterministic, so success rates should be interpreted accordingly.


### Phase 1 decision carried into Phase 2

The selected team plan is to compare backtracking, the genetic algorithm, and the memetic algorithm on the same 5×5, 6×6, and 8×8 open-tour instances, using start square (0, 0), the same independent validator, and a shared timing/memory harness and stopping budget. Report success, runtime, traced memory, and search effort; for this solver, node expansions are its search-effort measure. The main risk is exponential search growth for backtracking and failure of GA/MA to find a complete tour within their budget. A cutoff must be reported as unresolved, not as proof that no tour exists. The existing runs were measured separately, so cross-algorithm comparisons remain preliminary until the team applies that shared protocol.

## 7. Integration interface

```python
from src import BacktrackingConfig, solve_backtracking, validate_tour

result = solve_backtracking(
    size=8,
    start=(0, 0),
    config=BacktrackingConfig(closed_tour=False),
)
if result.found and validate_tour(result.tour, 8, (0, 0), closed=False):
    print(result.tour)
```

`BacktrackingResult` includes `found`, `tour` (only for a validated solution), `best_candidate` (possibly partial), `fitness`, `maximum_fitness`, `quality_percent`, `nodes_expanded`, `fitness_evaluations`, `backtracks`, `elapsed_seconds`, and `peak_traced_memory_bytes`. In this DFS implementation, `fitness_evaluations` equals `nodes_expanded`; that counts expanded search states and is not the same unit as a full chromosome fitness evaluation in GA. The group should report the two measures distinctly or define a common effort-counting rule. The GUI and comparison system can call the solver independently of GA/MA implementation details and use the validator on any method’s returned candidate. When a shared benchmark harness already owns `tracemalloc`, this solver now leaves that trace active; the harness’s measurement is the comparable per-call peak.

## 8. References

[1] V. S. Gordon and T. J. Slocum, “The Knight’s Tour—Evolutionary vs. Depth-First Search,” *Proceedings of the IEEE Congress on Evolutionary Computation*, 2004, pp. 1435–1440, doi: 10.1109/CEC.2004.1331065.

[3] S.-S. Lin and C.-L. Wei, “Optimal Algorithms for Constructing Knight’s Tours on Arbitrary n × m Chessboards,” *Discrete Applied Mathematics*, vol. 146, no. 3, pp. 219–232, 2005, doi: 10.1016/j.dam.2004.11.002.

[7] R. R. Fauzi, M. T. Faturrohman, and R. Samhari, “Penggunaan Algoritma Backtracking Pada Permainan Knight’s Tour Dengan Membandingkan Algoritma BFS Dan DFS,” *Jurnal Ilmiah Teknik Informatika dan Komunikasi*, vol. 3, no. 2, pp. 168–173, July 2023, doi: 10.55606/juitik.v3i2.512.

[8] R. Youngnoi, “An Algorithmic Framework for Text Encryption Based on a Closed Knight’s Tour on Optimal-Sized Boards,” *Suranaree Journal of Science and Technology*, vol. 33, no. 4, Art. 030401, pp. 1–12, 2026, doi: 10.55766/sujst10739.


