
Phase 2 Report Section: Genetic Algorithm

**Project:** Knight’s Tour Solver (Project 6)  
**Group:** 16  
**Contributor:** Kareem Shady Salah (250417)  
**Section status:** Insert-ready GA contribution; the full team report still needs the MA, GUI, unified comparison, meeting records, and official template check.

1. Phase 1 findings relevant to the implementation

Literature on Phase 1 focuses on Knight's Tour problem from the perspective of constructing a Hamiltonian path or cycle. There are no published results that are consistent with one another due to variations in the method for encoding the knight moves as well as stopping criteria and board dimensions and the square that starts the tour. Different publications may show inconsistent execution times due to differing conditions under which data was generated. Gordon and Slocum reported their results on a board size of 8x8 with 89 tours on average per 320 runs. Some of their results with backtracking also depended heavily on the board starting positions and move ordering [1]. Constructive algorithms yield more consistent results [2,3].

In this phase, I learned to report the algorithm success along with candidate quality. I should save all of the parameters and the random seed of each experiment to ensure that I can reconstruct the experiments. The validity of every Knight�s Tour will be checked independently. Finally, the algorithms will be evaluated against the same problem instance to make valid comparisons. The Genetic Algorithm will be evaluated using the open tours of 5x5, 6x6, and 8x8. The backtracking algorithms will use the same tours for evaluation. The stop criteria for the two algorithms are different and thus this comparison should be considered preliminary and the algorithms should be evaluated again.

2. Methodology
2.1 Candidate encoding

For a board of size `n×n`, each square is encoded as `row × n + column`, giving `n²` values. A chromosome is a permutation of all square identifiers, with the requested start fixed at position zero. This representation guarantees that every candidate contains each square once, but it does not guarantee that consecutive squares are connected by legal knight moves.

The implementation returns public candidates as tuples of `(row, column)` pairs. This allows the GUI, validator, and experiment runner to share a consistent representation without depending on the GA’s internal integer encoding.





2.2 Fitness and independent validation

For an open tour, fitness is the count of legal knight moves between consecutive chromosome positions; its maximum is `n²−1`. For a closed tour, the last-to-first move is also counted, so the maximum is `n²`. Fitness measures progress, not correctness: a near-perfect chromosome remains a failure unless all required moves are legal.

The solver marks a candidate successful only when it reaches maximum fitness and the independent validator confirms the board coverage, uniqueness, start square, move legality, and (when requested) closure. Closed square-board tours are impossible for odd board sizes and sizes below 6, so the solver now rejects those requests before search; the GUI should apply the same restriction. If the generation limit is reached first, the solver returns the best candidate and its score with `found=False`.

2.3 Genetic operators and stopping

Shuffled permutations make up the starting population. Parents are chosen by Tournament selection. With Edge Recombination Crossover (the default), adjacencies in the parent with the lower number of options are given more weight. Edge Recombination is the default because it usually results in better solutions than Order Crossover, which we include to show the results are consistent even with variations in the problem representation. Crossovers that we use are: Swap, Inversion and Segment Shuffles, which all preserve the start and permutations. The best candidates from the previous generation are retained, or in other words, Elitism is employed. For each generation that the best fitness does not improve, the best individual is retained, but the rest are replaced by random permutations.

When a validated tour is found, or when 400 generations are exceeded, the baseline stops. If successful runs stop before the 400 generations, early success runs are included in the overall run-time calculation. Runs that failed are also not labeled successful if the best individual in that run has high fitness.

2.4 Baseline parameters

| Parameter | Baseline value |
|---|---:|
| Population size | 500 |
| Maximum generations | 400 |
| Crossover probability | 0.85 |
| Mutation probability | 0.25 |
| Parent selection | Tournament, size 3 |
| Elitism | 2 candidates |
| Crossover | Edge recombination |
| Restart after stagnation | 100 generations |
| Tour type and start | Open; `(0, 0)` |

These settings define the measured baseline, not a proven optimum. The 6×6 parameter study below varies one setting at a time. Its separate seed sets support exploratory comparisons, not universal claims about the best parameter values.

2.5 Pseudocode

```text
GA_KNIGHTS_TOUR(n, start, P, G, seed):
    population ← seeded random permutations of all n² squares
    move start to position zero in each chromosome
    best ← highest-fitness candidate
    stagnation ← 0

    for generation = 1 ... G:
        evaluate every chromosome by counting legal consecutive moves
        validate any maximum-fitness candidate independently
        if a candidate passes validation:
            return validated tour and run metrics

        retain the best two candidates (elitism)
        while next population is not full:
            parent1, parent2 ← tournament selection
            child ← edge-recombination crossover(parent1, parent2)
            mutate child with the configured probability
            preserve the fixed start and permutation representation
            add child to next population

        if best fitness did not improve for 100 generations:
            keep best and refill other slots with random permutations
        population ← next population

    return best candidate, found=False, and run metrics
```

 2.6 Complexity and implementation interface

Let `V=n²` be the number of board squares, `P` the population size, and `G` the generation limit. Fitness evaluation is `O(V)` per chromosome. With tournament selection, chromosome operators, and sorting for elitism, the implementation’s approximate worst-case work is `O(G(PV + P log P))`; storing the population requires `O(PV)` space. Restart work is also bounded by the population size and chromosome length. These are implementation-level bounds and do not imply that the stochastic search will find a tour.

The main public entry point is `solve_genetic(size, start=(0, 0), config=None, seed=None)`. Supporting functions include `create_initial_population`, `fitness`, `tournament_select`, `crossover_candidates`, `generate_neighbor`, `replace_population`, and `validate_tour`. The `generate_neighbor` function is the handoff point for the memetic algorithm: it produces one swap, inversion, or segment-shuffle neighbor and leaves the acceptance decision to the caller.

3. Experimental setup

The baseline used open tours starting at `(0, 0)` on 5×5, 6×6, and 8×8 boards, with ten seeded runs per board. A further 6×6 sensitivity study used ten runs for each of five settings: population 100, population 300, mutation 0.05, mutation 0.40, and order crossover. The baseline population 500 / mutation 0.25 / edge crossover supplies the reference setting for those comparisons.

| Item | Recorded environment |
|---|---|
| Python | 3.9.6 |
| Platform | macOS 15.6.1, arm64 |
| Timing | `perf_counter` while `tracemalloc` was active |
| Memory | Python-traced peak allocation; not total process RSS |
| Work metric | Number of candidate fitness evaluations |
| Seeds | Recorded for each GA run in the raw CSV |
| Instances | 5×5, 6×6, 8×8; open tour; start `(0, 0)` |

The CPU model and physical RAM were not recorded in the experiment metadata and should be added to the team’s final setup section. All returned tours are independently validated. The full per-run measurements and seeds are in `results/ga_raw_runs.csv`; grouped statistics are in `results/ga_summary.json`.

4. GA results

4.1 Baseline by board size

| Board | Success | Mean quality (%) | Mean time (s) | Mean memory (KiB) | Mean evaluations |
|---|---:|---:|---:|---:|---:|
| 5×5 | 10/10 (100%) | 100.00 | 1.208 | 256.7 | 8,500 |
| 6×6 | 10/10 (100%) | 100.00 | 2.722 | 339.7 | 13,600 |
| 8×8 | 8/10 (80%) | 99.68 | 25.814 | 562.9 | 78,950 |

The median runtimes were 1.213 s, 2.707 s, and 11.011 s; the corresponding standard deviations were 0.092 s, 0.228 s, and 24.585 s. The 8×8 range was 9.400–63.818 s, reflecting a long upper tail in this ten-run sample. Its two unsuccessful runs stopped at 98.4% quality, which shows why success must be reported separately from fitness. Fitness evaluations are a hardware-independent search-work measure and rise from 8,500 on 5×5 to 78,950 on 8×8.

![Mean GA and backtracking runtime by board size on a logarithmic scale. The comparison is preliminary because stopping rules differ.](charts/ga_vs_backtracking_runtime.svg)

4.2 Parameter sensitivity on 6×6

| Setting | Success rate | Mean quality (%) | Mean time (s) | Mean traced memory (KiB) |
|---|---:|---:|---:|---:|
| Population 100 | 10% | 96.6 | 6.627 | 77.7 |
| Population 300 | 100% | 100.0 | 1.816 | 206.1 |
| Mutation 0.05 | 100% | 100.0 | 1.344 | 202.4 |
| Mutation 0.40 | 100% | 100.0 | 2.040 | 208.4 |
| Order crossover | 10% | 95.4 | 6.615 | 211.5 |

Mean fitness evaluations were 36,410 for population 100, 8,730 for population 300, 6,840 for mutation 0.05, 10,020 for mutation 0.40, and 115,650 for order crossover. The population-size and crossover comparisons are the clearest differences in this sample: population 300 and edge recombination found tours in all ten runs, while population 100 and order crossover found one each. Mutation probabilities 0.05, 0.25, and 0.40 all reached 10/10 success under the population-300 configuration; these data do not establish a success-rate advantage for one of the three mutation rates.

5. Preliminary comparison with backtracking

Backtracking results below come from the separate Yusuf contribution in this workspace. Both available experiment sets used Python 3.9.6 on macOS 15.6.1 arm64, the same board sizes, open tours, and start `(0, 0)`. Backtracking uses deterministic Warnsdorff-ordered DFS and was measured ten times per size; GA uses ten seeded randomized runs. Timing rules differ: GA stops at a validated tour or its generation cap, while backtracking stops at a solution or exhaustive search. Therefore, this table is useful as a preliminary observed comparison, not the final matched-stopping-rules result.

| N | Algorithm | Success | Mean time | Mem. | Quality | Search effort |
|---:|---|---:|---:|---:|---:|---:|
| 5×5 | Backtracking | 10/10 (100%) | 0.211 ms | 8.14 KiB | 100% | 25 nodes; 0 backtracks |
| 5×5 | GA baseline | 10/10 (100%) | 1.208 s | 256.7 KiB | 100% | 500 population; up to 400 generations |
| 5×5 | Memetic | Not available | Not available | Not available | Not available | MA implementation/results not present in this folder |
| 6×6 | Backtracking | 10/10 (100%) | 0.322 ms | 9.08 KiB | 100% | 36 nodes; 0 backtracks |
| 6×6 | GA baseline | 10/10 (100%) | 2.722 s | 339.7 KiB | 100% | 500 population; up to 400 generations |
| 6×6 | Memetic | Not available | Not available | Not available | Not available | MA implementation/results not present in this folder |
| 8×8 | Backtracking | 10/10 (100%) | 0.762 ms | 14.75 KiB | 100% | 64 nodes; 0 backtracks |
| 8×8 | GA baseline | 8/10 (80%) | 25.814 s | 562.9 KiB | 99.68% | 500 population; up to 400 generations |
| 8×8 | Memetic | Not available | Not available | Not available | Not available | MA implementation/results not present in this folder |

The backtracking samples all followed a direct heuristic path, so the observed node counts and near-zero times should not be generalized to other starts or harder boards. The GA’s higher time and memory use reflect its population-based search. Its 8×8 runs also show the trade-off between broader exploration and reliability: two runs reached high fitness but failed independent validation. Once MA results are available, rerun or reanalyze all methods on the same stopping policy and include the MA rows rather than treating missing values as zero.

6. Phase 1 interpretation and limitations

The literature for the first phase does support some of these conclusions, though there is a lot more variability. Gordon and Slocum (1990) utilized bit-string encoding and repair in their work with Genetic Algorithms (GA) while the methodology presented here employs permutation encoding with edge-recombination. A result of 94% in their work is likely a point of comparison on how well an implementation captures repeated stochastic results as opposed to something to aim for in an implementation of this nature. The results in the Strong Backtracking example provided in the literature also strongly suggest a lot of variability in different search methodologies, however, our results strongly align with those results in showing some sensitivity to different orderings of square starting positions.

There were many factors which had to be taken into account when running this experiment. Among them are one start square and the varying board sizes. As a result, the parameter study was designed to change a setting at a time as well as explore various other parameter configurations. The execution of the Python traced memory is not complete and therefore native allocations are missing as well as instrumentation which means there will be an inaccuracy in the results. Data for previous experiments is older than the currently existing benchmarking wrapper. The design and implementation of future backtracking and Genetic Algorithms should be done such that they make use of a unified benchmarking wrapper in order to be comparable. They should also record the number of fitness evaluations for the solver. Since the Genetic Algorithms and other comparative algorithms are missing from this section, along with screenshots, it is impossible for the results provided in this section to stand alone.

7. Integration notes for the memetic algorithm

The GA module exposes the candidate representation, fitness function, and neighbor generator needed by Jana’s MA. The intended local-search step is:

```python
neighbor = generate_neighbor(current, size, start=(0, 0), seed=step_seed)
if fitness(neighbor, size) > fitness(current, size):
    current = neighbor
```

This example describes an interface, not proof that the final MA accepts only strict improvements. The final report must state the actual MA acceptance rule, number of local-search attempts per child, parameter values, and measured results from Jana’s implementation. Count every full fitness calculation in MA population evaluation and local search; use `src/benchmarking.py` around complete GA, MA, and backtracking calls for comparable timing and memory. `GA_MA_Integration.md` documents the callable API in more detail.


8. Recommendations for the full Phase 2 report

1. Include this GA method and result section alongside the backtracking and memetic sections.
2. Add the MA implementation, at least ten seeded runs per common board size, and its summary statistics.
3. Align the per-run stopping rule across methods; record any unavoidable differences explicitly.
4. Add the shared comparison charts, GUI screenshots, correctness-check evidence, CPU model, RAM, and software versions.
5. Include the brief Phase 1 summary in the introduction and cite the Phase 1 papers in the discussion.
6. Add actual meeting minutes and Git contribution evidence. Do not infer authorship from role assignments.

References

[1] V. S. Gordon and T. J. Slocum, “The Knight’s Tour—Evolutionary vs. Depth-First Search,” *Proceedings of the IEEE Congress on Evolutionary Computation*, 2004, pp. 1435–1440.

[2] I. Parberry, “An Efficient Algorithm for the Knight’s Tour Problem,” *Discrete Applied Mathematics*, vol. 73, no. 3, pp. 251–260, 1997, doi: 10.1016/S0166-218X(96)00010-8.

[3] S.-S. Lin and C.-L. Wei, “Optimal Algorithms for Constructing Knight’s Tours on Arbitrary n × m Chessboards,” *Discrete Applied Mathematics*, vol. 146, no. 2, pp. 219–232, 2005, doi: 10.1016/j.dam.2004.11.002.

