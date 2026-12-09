
Genetic algorithm implementation and experiments

Contribution and problem representation

This contribution implements the genetic algorithm (GA) assigned to Kareem for the Knight's Tour project. An `n x n` board is represented by the integers `0` through `n²-1`, with each integer identifying one square. A chromosome is a permutation of these squares, so each candidate visits every square exactly once. The requested starting square is fixed at chromosome position zero. The implementation searches for an open tour; closed tours can also be requested through the configuration.

Algorithm design

The first generation of the population consists of random permutations of the given input. To select parents for mating, Tournament selection is used. To create the next generation, children are generated using edge-recombination crossover. In edge-recombination, the algorithm prefers the child to have inherited adjacent square pairs from the parents, using the least-remaining-options tie-breaking rule. As an alternative to edge-recombination, order crossover is used for the sake of operator comparison. To further create children, one of the three mutations is applied: Swap, Inversion, and Segment-shuffle. Elitism copies the two best individuals to the next generation. The population is initialized with new permutations after 100 generations without any improvement, with the exception of keeping the best individual. In addition, the operators of permutation and fixed start remain, and diversity is restored with a restart.

A chromosome's fitness value is the count of knight moves between squares in a tour of the knight on the chessboard. For an open tour, the value is n2 - 1, and for a closed tour, the final-to-first move edge is counted towards the total, making it n2. Success is only counted if maximum fitness is reached, along with validator confirmation for complete board coverage, unique tours, fixed starting position, and every single move in the tour. If the maximum fitness isn't met, then the chromosome with the highest fitness is returned along with the generation number it occurred on, but without labeling it as a solution.

For a board with V squares where V = n^2, calculating the fitness of a chromosome is O(V). Sorting a population of size P requires O(P log P). Crossover and Mutation are also dependent on the length of a chromosome, so the maximum operations allowed are O(G(PV + P log P)). With V = n^2 and the maximum number of generations allowed as G, the population size and search space constraints result in a tour being unfindable for some chromosomes, though that does not prove that a valid tour does not exist.







Experimental method

The control experiments used a population of 500 with 400 generations, a crossover rate of 0.85, a mutation rate of 0.25, a tournament size of 3, and an elitism value of 2. For each generation, an edge-recombination crossover was used. After 100 generations without any improvement, all population members were restarted randomly. The objective used for all the runs was an open tour on a board starting from square (0,0). Each run had a set board size (5x5, 6x6, and 8x8) and ten runs were completed for each board size. Additional control experiments were performed using board size 6x6 with varied population sizes, mutation rates, and crossover strategies (5 variations each). All runs were repeated 10 times for each setting.

Random seeds, configuration settings and results for individual runs are given in `ga_raw_runs.csv`. All experiments were conducted using Python 3.9.6 on `macOS-15.6.1-arm64-arm-64bit`. Python�s `perf_counter` was used to record execution time and Python�s `tracemalloc` for peak memory. Peak memory does not capture native memory allocations that `tracemalloc` cannot see. Before any GA results can be compared with results of other algorithms (backtracking or memetic), experiments should be repeated on the same hardware and with the same stopping criteria.

Results

Table 1 summarizes the baseline runs. A success means the independent validator accepted a complete tour. Quality is the best legal-edge count divided by the maximum possible count, expressed as a percentage.

| Board | Successful runs | Success rate | Quality mean / median / SD / best / worst (%) | Time mean / median / SD / best / worst (s) | Traced memory mean / median / SD / best / worst (bytes) |
|---|---:|---:|---:|---:|---:|
| 5x5 | 10/10 | 100.0% | 100.0 / 100.0 / 0.0 / 100.0 / 100.0 | 1.208 / 1.213 / 0.092 / 1.061 / 1.345 | 262880 / 261372 / 5370 / 259784 / 277900 |
| 6x6 | 10/10 | 100.0% | 100.0 / 100.0 / 0.0 / 100.0 / 100.0 | 2.722 / 2.707 / 0.228 / 2.399 / 3.069 | 347801 / 348046 / 1465 / 344884 / 349492 |
| 8x8 | 8/10 | 80.0% | 99.7 / 100.0 / 0.7 / 100.0 / 98.4 | 25.814 / 11.011 / 24.585 / 9.400 / 63.818 | 576444 / 569074 / 12313 / 567288 / 594260 |

Table 2 reports the 6x6 parameter comparison. These are separate seed sets, so small differences should be interpreted as exploratory rather than as a statistical proof that one setting is always better.

| Setting | Runs | Success rate | Quality mean / median / SD / best / worst (%) | Time mean / median / SD / best / worst (s) | Traced memory mean / median / SD / best / worst (bytes) |
|---|---:|---:|---:|---:|---:|
| population_100_n6 | 10 | 10.0% | 96.6 / 97.1 / 1.8 / 100.0 / 94.3 | 6.627 / 7.103 / 2.155 / 0.603 / 8.358 | 79553 / 79588 / 208 / 79260 / 80000 |
| population_300_n6 | 10 | 100.0% | 100.0 / 100.0 / 0.0 / 100.0 / 100.0 | 1.816 / 1.786 / 0.245 / 1.503 / 2.412 | 211083 / 210700 / 1046 / 209336 / 212876 |
| mutation_005_n6 | 10 | 100.0% | 100.0 / 100.0 / 0.0 / 100.0 / 100.0 | 1.344 / 1.385 / 0.099 / 1.182 / 1.457 | 207218 / 206944 / 814 / 206320 / 208496 |
| mutation_040_n6 | 10 | 100.0% | 100.0 / 100.0 / 0.0 / 100.0 / 100.0 | 2.040 / 1.974 / 0.215 / 1.847 / 2.539 | 213393 / 213222 / 831 / 212104 / 214592 |
| order_crossover_n6 | 10 | 10.0% | 95.4 / 95.7 / 3.1 / 100.0 / 88.6 | 6.615 / 6.876 / 0.860 / 4.169 / 6.945 | 216536 / 216400 / 348 / 216140 / 217233 |

Mean fitness evaluations by group

These counts are hardware-independent search-work measurements and complement runtime and traced memory. They count every candidate fitness evaluation performed, including restart evaluations.

| Experiment | Mean fitness evaluations |
|---|---:|
| baseline_n5 | 8500 |
| baseline_n6 | 13600 |
| baseline_n8 | 78950 |
| population_100_n6 | 36410 |
| population_300_n6 | 8730 |
| mutation_005_n6 | 6840 |
| mutation_040_n6 | 10020 |
| order_crossover_n6 | 115650 |

The solver rejects closed-tour requests on odd square boards and on boards smaller than 6, since those instances cannot have a closed Knight's Tour. The GUI should apply the same input restriction. For fair GA/MA/backtracking comparisons, wrap each complete call in the shared harness at `src/benchmarking.py`; the harness should own the timing and memory trace. The existing GA measurements below were not rerun after adding that harness.

















Discussion

With the GA, you'll see some neighboring pairs with high fitness, but only complete, perfect permutations can qualify as a full valid tour. A lot of near-solutions will stop close to an optimal solution but not at a tour. This needs to be considered when evaluating GA in comparison to backtracking, which can examine all possible states in the state space and the memetic algorithm, which can be extended with an additional improvement stage. 

The success rate of the GA on the 6x6 sensitivity problems improved as the population increased. With a population size of 100, the success rate and the average solution quality were 10% and 96.6% respectively. Increasing the population size to 300 boosted these values to 100% each, with a faster runtime. Edge recombination found the best solution for each of the 10 trials when used on a population size of 300, and achieved 100% of the target solution quality. Conversely, order crossover achieved the target solution quality only 1 trial out of 10. Mutation probabilities of 0.05, 0.25, and 0.40 were tested, and each probability found the target solution in 100% of trials at population size 300. Thus, this data did not indicate that mutation probability impacts success rates at these sizes and configurations. Edge recombination with larger population sizes may be the preferred algorithm for these sized problems; however, further investigation is required as the data used in this study may not be statistically significant enough to conclude a universal configuration. The Algorithms need to be tested on the same board and stopping configurations in a final team comparison.

The results that were reported by Gordon and Slocum for an 8x8 board on a GA representation other than the one described in this section are not easily reproducible by the work that is being reported in this section due to the differences in encoding, operators, repair, time budget, and implementation[1]. They reported results for their GA and included success rates and tour counts; however, rather than simply including their values, they suggested the reported values be interpreted as recommendations and that stochastic runs and success rate results be used instead.


Limitations and next steps

The current fitness counts legal edges but does not reward how many distinct legal continuations remain from the endpoint, and the algorithm does not repair a broken edge. This can leave the population near a complete tour without closing the final gap. A follow-up can compare repair or local-search operators, but it must be labeled as a hybrid GA and measured separately. The baseline succeeded in 10/10 runs on both 5x5 and 6x6, and in 8/10 runs on 8x8. The two 8x8 failures reached 98.4% quality but did not form a complete tour. Mean time rose from 1.208 s on 5x5 to 25.814 s on 8x8 under the same population and generation cap. The fixed start at `(0, 0)` also limits this experiment; a team benchmark should repeat the algorithms on the same selected starts and board sizes.

References

[1] V. S. Gordon and T. J. Slocum, ‘The Knight's Tour—Evolutionary vs. Depth-First Search,’ in *Proceedings of the IEEE Congress on Evolutionary Computation*, 2004, pp. 1435–1440. Supplied project reading: `f1.pdf`.


