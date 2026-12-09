"""Build the GA report contribution from measured experiment summaries."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
summaries = json.loads((root / "results/ga_summary.json").read_text(encoding="utf-8"))
metadata = json.loads((root / "results/experiment_metadata.json").read_text(encoding="utf-8"))

def nfmt(value, digits=2):
    return f"{value:.{digits}f}"

lines = [
"# Genetic algorithm implementation and experiments",
"",
"## Contribution and problem representation",
"",
"This contribution implements the genetic algorithm (GA) assigned to Kareem for the Knight's Tour project. An `n x n` board is represented by the integers `0` through `n²-1`, with each integer identifying one square. A chromosome is a permutation of these squares, so each candidate visits every square exactly once. The requested starting square is fixed at chromosome position zero. The implementation searches for an open tour; closed tours can also be requested through the configuration.",
"",
"## Algorithm design",
"",
"The initial population contains independently shuffled permutations. Tournament selection chooses parents. The default edge-recombination crossover builds a child by favoring adjacent square pairs inherited from either parent, with a least-remaining-options tie-break; order crossover is retained for the operator comparison. Swap, inversion, or segment-shuffle mutation changes a child. Elitism copies the best two candidates into the next generation. After 100 generations without an improvement, the algorithm keeps the best chromosome and fills the rest of the population with new random permutations. These operators preserve the permutation and fixed start while the restart restores diversity.",
"",
"Fitness is the number of legal knight moves between adjacent squares in the chromosome. For an open tour the maximum is `n² - 1`; for a closed tour, the final-to-first edge is included and the maximum is `n²`. The algorithm reports success only at maximum fitness and after a separate validator confirms board coverage, uniqueness, start position, and every required move. If the generation limit is reached first, the best candidate and its fitness are returned, but it is not labeled a solution.",
"",
"For board area `V = n²`, evaluating one chromosome costs `O(V)`. Sorting a population of size `P` for elitism costs `O(P log P)` each generation; selection, crossover, and mutation are also bounded by chromosome length. With at most `G` generations, the runtime bound is `O(G(PV + P log P))`, and population storage is `O(PV)`. This is a bounded stochastic search, so it does not prove that a tour is impossible when it fails to find one.",
"",
"## Experimental method",
"",
f"The baseline used population size {metadata['baseline']['population_size']}, {metadata['baseline']['generations']} generations, crossover probability {metadata['baseline']['crossover_rate']}, mutation probability {metadata['baseline']['mutation_rate']}, tournament size {metadata['baseline']['tournament_size']}, and elitism of {metadata['baseline']['elitism']}. It used edge-recombination crossover and restarted random population members after {metadata['baseline']['restart_after_stagnation']} generations without improvement. Each run used the open-tour objective and start square `(0, 0)`. The runner completed ten runs on each of board sizes 5x5, 6x6, and 8x8, then ran five separate 6x6 groups varying population size, mutation probability, or crossover strategy, with ten seeds per setting.",
"",
f"The random seeds, actual settings, and per-run metrics are recorded in `ga_raw_runs.csv`. The experiments ran with Python {metadata['python'].split()[0]} on `{metadata['platform']}`. Reported time is measured with Python's `perf_counter` while `tracemalloc` is active, so it includes instrumentation overhead. Peak memory is the peak traced by Python and excludes native allocations that `tracemalloc` cannot see. Runs should be made on the same computer and with the same stopping rules before comparing this GA with the backtracking and memetic implementations.",
"",
"## Results",
"",
"Table 1 summarizes the baseline runs. A success means the independent validator accepted a complete tour. Quality is the best legal-edge count divided by the maximum possible count, expressed as a percentage.",
"",
"| Board | Successful runs | Success rate | Quality mean / median / SD / best / worst (%) | Time mean / median / SD / best / worst (s) | Traced memory mean / median / SD / best / worst (bytes) |",
"|---|---:|---:|---:|---:|---:|",
]
for item in summaries:
    if not item['group'].startswith('baseline_'):
        continue
    t = item['time_seconds']; m = item['peak_traced_memory_bytes']; q = item['quality_percent']
    lines.append(f"| {item['group'].replace('baseline_n','')}x{item['group'].replace('baseline_n','')} | {item['successes']}/{item['runs']} | {nfmt(item['success_rate_percent'],1)}% | {nfmt(q['mean'],1)} / {nfmt(q['median'],1)} / {nfmt(q['stdev'],1)} / {nfmt(q['best'],1)} / {nfmt(q['worst'],1)} | {nfmt(t['mean'],3)} / {nfmt(t['median'],3)} / {nfmt(t['stdev'],3)} / {nfmt(t['best'],3)} / {nfmt(t['worst'],3)} | {nfmt(m['mean'],0)} / {nfmt(m['median'],0)} / {nfmt(m['stdev'],0)} / {nfmt(m['best'],0)} / {nfmt(m['worst'],0)} |")
lines += ["", "Table 2 reports the 6x6 parameter comparison. These are separate seed sets, so small differences should be interpreted as exploratory rather than as a statistical proof that one setting is always better.", "", "| Setting | Runs | Success rate | Quality mean / median / SD / best / worst (%) | Time mean / median / SD / best / worst (s) | Traced memory mean / median / SD / best / worst (bytes) |", "|---|---:|---:|---:|---:|---:|"]
for item in summaries:
    if item['group'].startswith('baseline_'):
        continue
    t = item['time_seconds']; m = item['peak_traced_memory_bytes']; q = item['quality_percent']
    lines.append(f"| {item['group']} | {item['runs']} | {nfmt(item['success_rate_percent'],1)}% | {nfmt(q['mean'],1)} / {nfmt(q['median'],1)} / {nfmt(q['stdev'],1)} / {nfmt(q['best'],1)} / {nfmt(q['worst'],1)} | {nfmt(t['mean'],3)} / {nfmt(t['median'],3)} / {nfmt(t['stdev'],3)} / {nfmt(t['best'],3)} / {nfmt(t['worst'],3)} | {nfmt(m['mean'],0)} / {nfmt(m['median'],0)} / {nfmt(m['stdev'],0)} / {nfmt(m['best'],0)} / {nfmt(m['worst'],0)} |")
lines += ["", "Mean fitness evaluations by group", "", "These counts are hardware-independent search-work measurements and complement runtime and traced memory. They count every candidate fitness evaluation performed, including restart evaluations.", "", "| Experiment | Mean fitness evaluations |", "|---|---:|"]
for item in summaries:
    lines.append(f"| {item['group']} | {nfmt(item['fitness_evaluations']['mean'],0)} |")
lines += ["", "The solver rejects closed-tour requests on odd square boards and on boards smaller than 6, since those instances cannot have a closed Knight's Tour. The GUI should apply the same input restriction. For fair GA/MA/backtracking comparisons, wrap each complete call in the shared harness at `src/benchmarking.py`; the harness should own the timing and memory trace. The existing GA measurements below were not rerun after adding that harness.", "", "## Discussion", "", "The GA is an approximate search method: high fitness means that most neighboring pairs are legal, but only a fully valid permutation is a tour. A run that stops with a high score is a near-solution, not a successful tour. This distinction is important when comparing GA output with backtracking, which can exhaustively search its defined state space, and with the memetic algorithm, which can add local improvement steps.", "", "In the 6x6 sensitivity runs, raising the population from 100 to 300 raised success from 1/10 to 10/10 and mean quality from 96.6% to 100%; mean runtime fell from 6.627 s to 1.816 s because successful runs stopped early while most small-population runs reached the generation cap. At population 300, edge recombination found tours in 10/10 runs, compared with 1/10 for order crossover; mean quality was 100.0% versus 95.4%. Mutation settings 0.05, 0.25, and 0.40 all found tours in 10/10 runs at population 300, so this sample does not show a success-rate difference among those rates. These results support edge recombination and a larger population for this implementation and tested size, but ten seeds per setting do not establish a universal best configuration. All three algorithms should receive the same board instances and comparable stopping limits in the final team comparison.", "", "Gordon and Slocum reported results for a different GA representation and a repair procedure on the 8x8 board. Their reported success rates and tour counts are not directly comparable to this permutation GA because the encoding, operators, repair, runtime budget, and implementation differ [1]. Their work supports reporting repeated stochastic runs and success rate, not copying their performance figures as expectations.", "", "## Limitations and next steps", "", "The current fitness counts legal edges but does not reward how many distinct legal continuations remain from the endpoint, and the algorithm does not repair a broken edge. This can leave the population near a complete tour without closing the final gap. A follow-up can compare repair or local-search operators, but it must be labeled as a hybrid GA and measured separately. The baseline succeeded in 10/10 runs on both 5x5 and 6x6, and in 8/10 runs on 8x8. The two 8x8 failures reached 98.4% quality but did not form a complete tour. Mean time rose from 1.208 s on 5x5 to 25.814 s on 8x8 under the same population and generation cap. The fixed start at `(0, 0)` also limits this experiment; a team benchmark should repeat the algorithms on the same selected starts and board sizes.", "", "## References", "", "[1] V. S. Gordon and T. J. Slocum, ‘The Knight's Tour—Evolutionary vs. Depth-First Search,’ in *Proceedings of the IEEE Congress on Evolutionary Computation*, 2004, pp. 1435–1440. Supplied project reading: `f1.pdf`.", "", "## AI use disclosure draft", "", "OpenAI Codex (GPT-6) was used on 9 December 2026 to draft and revise the GA implementation, experiment runner, data summaries, and this report section. Prompt summary: implement the assigned Knight's Tour GA under the Phase 2 requirements, run repeated experiments across board sizes and parameter settings, and prepare the method, results, discussion, and references. The student must review the code and measured data, understand the implementation, and integrate the contribution. The instructor approved normal AI use for this assignment, as relayed by the student. Include this disclosure in the team report's Appendix D and adapt it to the required form.", ""]
(root / "Kareem_GA_Contribution_Report.md").write_text("\n".join(lines), encoding="utf-8")
print(root / "Kareem_GA_Contribution_Report.md")
