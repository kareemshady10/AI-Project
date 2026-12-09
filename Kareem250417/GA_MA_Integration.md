# GA interface for the memetic algorithm

This file documents the reusable functions in `src/genetic_algorithm.py`. The interface uses zero-based board coordinates.

## Candidate representation

The public candidate representation is `tuple[Cell, ...]`, where `Cell` is `(row, column)` and can be imported from `src`. A candidate contains each of the `size * size` squares once, and its first cell is the selected start. Internally, the GA flattens each square to `row * size + column`; the public helpers convert between these forms.

A candidate is a permutation, but it may contain illegal consecutive knight moves. Use `fitness` to score those moves and `validate_tour` to check a complete solution.

## Public functions

| Function | Parameters | Returns | Purpose |
|---|---|---|---|
| `create_initial_population` | `size, population_size=500, start=(0, 0), seed=None` | tuple of candidates | Random permutation population |
| `fitness` | `candidate, size, closed=False` | integer | Number of legal consecutive knight moves; includes last-to-first when closed |
| `tournament_select` | `population, scores, tournament_size=3, seed=None` | candidate | Selects one parent |
| `crossover_candidates` | `parent_one, parent_two, size, start=(0, 0), strategy="edge", seed=None` | candidate | Combines two candidates; strategy is `edge` or `order` |
| `generate_neighbor` | `candidate, size, start=(0, 0), seed=None` | candidate | Returns one mutation neighbor for hill climbing |
| `replace_population` | `population, children, scores, elitism=2` | next population | Keeps the highest-scoring elites and fills the other slots with children |
| `solve_genetic` | `size, start=(0, 0), config=None, seed=None` | `GAResult` | Runs the complete GA |
| `validate_tour` | `tour, size, start=(0, 0), closed=False` | Boolean | Independently checks the candidate as a tour |

## Hill-climbing call pattern

```python
from src.genetic_algorithm import fitness, generate_neighbor

neighbor = generate_neighbor(current, size, start=(0, 0), seed=step_seed)
if fitness(neighbor, size) > fitness(current, size):
    current = neighbor
```

`generate_neighbor` preserves the permutation and fixed start. The new sequence may have fewer legal moves, so the memetic algorithm should compare its fitness and keep or reject it according to its hill-climbing rule. It creates one random mutation (swap, inversion, or segment shuffle); it does not perform the acceptance step itself.

## Example GA call

```python
from src.genetic_algorithm import GAConfig, solve_genetic

result = solve_genetic(
    size=6,
    start=(0, 0),
    config=GAConfig(population_size=500, generations=400),
    seed=20261209,
)
print(result.found, result.tour, result.fitness, result.quality_percent)
```

The solver returns `tour` only when the independent validator accepts it. If it reaches the generation limit first, `tour` is `None` and `best_candidate` still contains the highest-scoring permutation.


## Evaluation counts and comparable benchmarking

`GAResult.fitness_evaluations` counts the number of candidate fitness evaluations performed by the GA, including evaluations after a stagnation restart. Report this count alongside time, memory, and success rate. For the memetic algorithm, count every full fitness evaluation used by both the population and local search; state the counting rule in the final report.

For a fair three-algorithm comparison, use the shared wrapper in `src/benchmarking.py` around each complete solver call, with the same test instance and stopping policy. It owns and closes its `tracemalloc` session, so a solver called inside it must leave an already-active trace running. `solve_genetic` now starts and stops tracing only when it owns the trace; it does not stop a caller's trace. The existing GA experiment data were collected with the previous internal instrumentation and were not rerun for this change.

## Closed-tour input limits

A closed tour on a square board requires an even size of at least 6. The GA now rejects a closed-tour request for odd `n` or `n < 6` before search. The GUI should apply the same validation and explain that these board sizes cannot produce a closed Knight's Tour. Open tours remain available subject to the selected algorithm's capabilities.
