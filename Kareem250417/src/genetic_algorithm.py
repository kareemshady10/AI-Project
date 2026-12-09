"""Genetic algorithm for open and closed Knight's Tours.

A chromosome is a permutation of all board squares.  The requested starting
square is fixed at index zero. Tournament selection, edge-recombination or order crossover,
permutation-preserving mutation, elitism, and a stagnation restart evolve the
population. Fitness counts legal knight moves between consecutive genes. A
candidate is returned as a solution only when every required edge is legal.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from random import Random
from time import perf_counter
import tracemalloc
from typing import Sequence, TypeVar

Cell = tuple[int, int]
Chromosome = tuple[int, ...]
Candidate = TypeVar("Candidate")


@dataclass(frozen=True)
class GAConfig:
    """Controls one genetic-algorithm run."""

    population_size: int = 500
    generations: int = 400
    crossover_rate: float = 0.85
    mutation_rate: float = 0.25
    tournament_size: int = 3
    elitism: int = 2
    closed_tour: bool = False
    crossover_strategy: str = "edge"
    restart_after_stagnation: int = 100

    def validate(self) -> None:
        """Reject parameter values that would make the run invalid."""
        if self.population_size < 4:
            raise ValueError("population_size must be at least 4")
        if self.generations < 0:
            raise ValueError("generations cannot be negative")
        if self.restart_after_stagnation < 0:
            raise ValueError("restart_after_stagnation cannot be negative")
        if not 0.0 <= self.crossover_rate <= 1.0:
            raise ValueError("crossover_rate must be between 0 and 1")
        if not 0.0 <= self.mutation_rate <= 1.0:
            raise ValueError("mutation_rate must be between 0 and 1")
        if self.crossover_strategy not in {"edge", "order"}:
            raise ValueError("crossover_strategy must be edge or order")
        if not 1 <= self.tournament_size <= self.population_size:
            raise ValueError("tournament_size must be within the population")
        if not 1 <= self.elitism < self.population_size:
            raise ValueError("elitism must be at least 1 and below population_size")


@dataclass(frozen=True)
class GAResult:
    """Summary of a single run.  ``tour`` is set only for a valid solution."""

    size: int
    start: Cell
    closed_tour: bool
    seed: int | None
    found: bool
    tour: tuple[Cell, ...] | None
    best_candidate: tuple[Cell, ...]
    fitness: int
    maximum_fitness: int
    quality_percent: float
    generations_completed: int
    fitness_evaluations: int
    elapsed_seconds: float
    peak_traced_memory_bytes: int

    def as_dict(self) -> dict[str, object]:
        """Return a serializable representation for experiment output."""
        return asdict(self)


def _cell_to_index(cell: Cell, size: int) -> int:
    """Convert a zero-based (row, column) cell to its chromosome index."""
    row, column = cell
    if not (0 <= row < size and 0 <= column < size):
        raise ValueError(f"start cell {cell} is outside a {size}x{size} board")
    return row * size + column


def _index_to_cell(index: int, size: int) -> Cell:
    """Convert a chromosome index to a zero-based (row, column) cell."""
    return divmod(index, size)


def _is_knight_move(first: int, second: int, size: int) -> bool:
    """Return whether two linearized cells differ by a legal knight move."""
    first_row, first_column = divmod(first, size)
    second_row, second_column = divmod(second, size)
    row_difference = abs(first_row - second_row)
    column_difference = abs(first_column - second_column)
    return (row_difference, column_difference) in ((1, 2), (2, 1))


def validate_tour(tour: Sequence[Cell], size: int, start: Cell = (0, 0), closed: bool = False) -> bool:
    """Independently validate a returned open or closed Knight's Tour."""
    if size < 1 or len(tour) != size * size or not tour or tour[0] != start:
        return False
    try:
        indices = tuple(_cell_to_index(cell, size) for cell in tour)
    except (TypeError, ValueError):
        return False
    if len(set(indices)) != size * size:
        return False
    if any(not _is_knight_move(a, b, size) for a, b in zip(indices, indices[1:])):
        return False
    return not closed or _is_knight_move(indices[-1], indices[0], size)


def _candidate_to_chromosome(candidate: Sequence[Cell], size: int, start: Cell) -> Chromosome:
    """Validate a public cell-sequence candidate and convert it to gene indices."""
    if len(candidate) != size * size:
        raise ValueError("candidate must contain exactly size * size cells")
    indices = tuple(_cell_to_index(cell, size) for cell in candidate)
    if len(set(indices)) != size * size:
        raise ValueError("candidate must visit each board cell exactly once")
    if candidate[0] != start:
        raise ValueError("candidate must begin at the requested start cell")
    return indices


def create_initial_population(
    size: int,
    population_size: int = 500,
    start: Cell = (0, 0),
    seed: int | None = None,
) -> tuple[tuple[Cell, ...], ...]:
    """Create random full-board candidate tours as zero-based cell sequences."""
    if size < 1 or population_size < 1:
        raise ValueError("size and population_size must be positive")
    fixed_start = _cell_to_index(start, size)
    rng = Random(seed)
    return tuple(
        tuple(_index_to_cell(i, size) for i in _make_random_chromosome(size, fixed_start, rng))
        for _ in range(population_size)
    )


def fitness(candidate: Sequence[Cell], size: int, closed: bool = False) -> int:
    """Return the legal-edge count for a complete permutation candidate."""
    chromosome = _candidate_to_chromosome(candidate, size, candidate[0] if candidate else (0, 0))
    return _fitness(chromosome, size, closed)


def tournament_select(
    population: Sequence[Candidate],
    scores: Sequence[int],
    tournament_size: int = 3,
    seed: int | None = None,
) -> Candidate:
    """Select and return the fittest member of a random tournament."""
    if len(population) != len(scores) or not population:
        raise ValueError("population and scores must have the same nonzero length")
    if not 1 <= tournament_size <= len(population):
        raise ValueError("tournament_size must be within the population")
    return _tournament_select(population, scores, tournament_size, Random(seed))


def crossover_candidates(
    parent_one: Sequence[Cell],
    parent_two: Sequence[Cell],
    size: int,
    start: Cell = (0, 0),
    strategy: str = "edge",
    seed: int | None = None,
) -> tuple[Cell, ...]:
    """Cross two complete candidates with edge-recombination or order crossover."""
    first = _candidate_to_chromosome(parent_one, size, start)
    second = _candidate_to_chromosome(parent_two, size, start)
    if strategy == "edge":
        child = _edge_recombination_crossover(first, second, Random(seed))
    elif strategy == "order":
        child = _order_crossover(first, second, Random(seed))
    else:
        raise ValueError("strategy must be 'edge' or 'order'")
    return tuple(_index_to_cell(index, size) for index in child)


def generate_neighbor(
    candidate: Sequence[Cell],
    size: int,
    start: Cell = (0, 0),
    seed: int | None = None,
) -> tuple[Cell, ...]:
    """Return one mutated candidate for a memetic hill-climbing step.

    The neighbor remains a permutation and keeps the start cell at index zero.
    Its knight moves may be illegal; callers can score it with ``fitness``.
    """
    chromosome = _candidate_to_chromosome(candidate, size, start)
    rng = Random(seed)
    neighbor = _mutate(chromosome, rng)
    if neighbor == chromosome and len(chromosome) > 3:
        values = list(neighbor)
        values[1], values[2] = values[2], values[1]
        neighbor = tuple(values)
    return tuple(_index_to_cell(index, size) for index in neighbor)


def replace_population(
    population: Sequence[Candidate],
    children: Sequence[Candidate],
    scores: Sequence[int],
    elitism: int = 2,
) -> tuple[Candidate, ...]:
    """Keep the best elites and fill the remaining slots with generated children."""
    if not population or len(population) != len(scores):
        raise ValueError("population and scores must have the same nonzero length")
    if not 1 <= elitism < len(population):
        raise ValueError("elitism must be at least 1 and below population size")
    if len(children) < len(population) - elitism:
        raise ValueError("not enough children to fill the next population")
    elite_indices = sorted(range(len(population)), key=lambda i: scores[i], reverse=True)[:elitism]
    return tuple([population[i] for i in elite_indices] + list(children[:len(population) - elitism]))


def _fitness(chromosome: Chromosome, size: int, closed: bool) -> int:
    """Count legal adjacent moves in a complete permutation chromosome."""
    score = sum(
        _is_knight_move(first, second, size)
        for first, second in zip(chromosome, chromosome[1:])
    )
    if closed and _is_knight_move(chromosome[-1], chromosome[0], size):
        score += 1
    return int(score)


def _make_random_chromosome(size: int, fixed_start: int, rng: Random) -> Chromosome:
    """Build a random permutation while preserving the requested start cell."""
    remaining = [index for index in range(size * size) if index != fixed_start]
    rng.shuffle(remaining)
    return (fixed_start, *remaining)


def _order_crossover(first: Chromosome, second: Chromosome, rng: Random) -> Chromosome:
    """Apply order crossover while keeping the fixed starting gene at index 0."""
    chromosome_length = len(first)
    if chromosome_length <= 3:
        return first if rng.random() < 0.5 else second

    left, right = sorted(rng.sample(range(1, chromosome_length), 2))
    child = [-1] * chromosome_length
    child[0] = first[0]
    child[left:right + 1] = first[left:right + 1]
    used = set(child[left:right + 1])
    fill_positions = [position for position in range(1, chromosome_length) if child[position] == -1]
    fill_values = [gene for gene in second[1:] if gene not in used]
    for position, gene in zip(fill_positions, fill_values):
        child[position] = gene
    return tuple(child)


def _edge_recombination_crossover(first: Chromosome, second: Chromosome, rng: Random) -> Chromosome:
    """Build a child by favoring adjacent square pairs present in either parent."""
    if len(first) <= 2:
        return first if rng.random() < 0.5 else second
    neighbors: dict[int, set[int]] = {gene: set() for gene in first}
    for parent in (first, second):
        for left, right in zip(parent, parent[1:]):
            neighbors[left].add(right)
            neighbors[right].add(left)
    child = [first[0]]
    unused = set(first[1:])
    while unused:
        current = child[-1]
        candidates = neighbors[current] & unused
        if candidates:
            fewest_options = min(len(neighbors[gene] & unused) for gene in candidates)
            tied = [gene for gene in candidates if len(neighbors[gene] & unused) == fewest_options]
            next_gene = rng.choice(tied)
        else:
            # Parent order provides a deterministic fallback when no inherited edge remains.
            ordered = [gene for gene in second[1:] if gene in unused]
            next_gene = ordered[0] if ordered else rng.choice(tuple(unused))
        child.append(next_gene)
        unused.remove(next_gene)
    return tuple(child)


def _mutate(chromosome: Chromosome, rng: Random) -> Chromosome:
    """Apply a random swap, inversion, or short scramble to the chromosome."""
    result = list(chromosome)
    if len(result) <= 3:
        return chromosome
    left, right = sorted(rng.sample(range(1, len(result)), 2))
    operation = rng.randrange(3)
    if operation == 0:
        result[left], result[right] = result[right], result[left]
    elif operation == 1:
        result[left:right + 1] = reversed(result[left:right + 1])
    else:
        segment = result[left:right + 1]
        rng.shuffle(segment)
        result[left:right + 1] = segment
    return tuple(result)


def _tournament_select(
    population: Sequence[Chromosome], scores: Sequence[int], tournament_size: int, rng: Random
) -> Chromosome:
    """Select the fittest chromosome in a randomly sampled tournament."""
    candidates = rng.sample(range(len(population)), tournament_size)
    winner = max(candidates, key=lambda index: scores[index])
    return population[winner]


def solve_genetic(
    size: int,
    start: Cell = (0, 0),
    config: GAConfig | None = None,
    seed: int | None = None,
) -> GAResult:
    """Search for a Knight's Tour with a permutation-based genetic algorithm.

    Args:
        size: Number of rows and columns on the square board.
        start: Fixed starting cell using zero-based (row, column) coordinates.
        config: Population and operator settings; defaults to ``GAConfig()``.
        seed: Optional random seed for a reproducible run.

    A closed tour is impossible on odd square boards and on square boards
    smaller than 6, so those closed-tour requests are rejected immediately.

    Returns:
        A ``GAResult``.  ``tour`` is populated only if the independent
        validity conditions are met; otherwise the best permutation and its
        fitness are returned for experiment analysis.
    """
    if size < 1:
        raise ValueError("size must be a positive integer")
    run_config = config or GAConfig()
    run_config.validate()
    fixed_start = _cell_to_index(start, size)
    rng = Random(seed)
    if run_config.closed_tour and (size < 6 or size % 2):
        raise ValueError("closed square-board tours require an even board size of at least 6")
    maximum_fitness = size * size - 1 + int(run_config.closed_tour)
    owns_tracemalloc = not tracemalloc.is_tracing()
    if owns_tracemalloc:
        tracemalloc.start()
    start_time = perf_counter()
    population = [
        _make_random_chromosome(size, fixed_start, rng)
        for _ in range(run_config.population_size)
    ]
    fitness_evaluations = 0
    generations_completed = 0
    best_chromosome = population[0]
    best_score = -1
    last_improvement_generation = 0

    try:
        scores = [_fitness(chromosome, size, run_config.closed_tour) for chromosome in population]
        fitness_evaluations += len(population)
        best_index = max(range(len(population)), key=lambda index: scores[index])
        best_chromosome, best_score = population[best_index], scores[best_index]

        for generation in range(1, run_config.generations + 1):
            if best_score == maximum_fitness:
                break
            if (run_config.restart_after_stagnation and
                    generation - last_improvement_generation >= run_config.restart_after_stagnation):
                population = [best_chromosome] + [
                    _make_random_chromosome(size, fixed_start, rng)
                    for _ in range(run_config.population_size - 1)
                ]
                scores = [_fitness(chromosome, size, run_config.closed_tour) for chromosome in population]
                fitness_evaluations += len(population)
                generations_completed = generation
                restart_best = max(range(len(population)), key=lambda index: scores[index])
                if scores[restart_best] > best_score:
                    best_chromosome, best_score = population[restart_best], scores[restart_best]
                last_improvement_generation = generation
                continue
            ranked_indices = sorted(range(len(population)), key=lambda index: scores[index], reverse=True)
            next_population = [population[index] for index in ranked_indices[:run_config.elitism]]

            while len(next_population) < run_config.population_size:
                parent_one = _tournament_select(
                    population, scores, run_config.tournament_size, rng
                )
                parent_two = _tournament_select(
                    population, scores, run_config.tournament_size, rng
                )
                if rng.random() < run_config.crossover_rate:
                    if run_config.crossover_strategy == "edge":
                        child = _edge_recombination_crossover(parent_one, parent_two, rng)
                    else:
                        child = _order_crossover(parent_one, parent_two, rng)
                else:
                    child = parent_one
                if rng.random() < run_config.mutation_rate:
                    child = _mutate(child, rng)
                next_population.append(child)

            population = next_population
            scores = [_fitness(chromosome, size, run_config.closed_tour) for chromosome in population]
            fitness_evaluations += len(population)
            generations_completed = generation
            generation_best = max(range(len(population)), key=lambda index: scores[index])
            if scores[generation_best] > best_score:
                best_chromosome, best_score = population[generation_best], scores[generation_best]
                last_improvement_generation = generation

        elapsed_seconds = perf_counter() - start_time
        _, peak_memory_bytes = tracemalloc.get_traced_memory()
    finally:
        if owns_tracemalloc:
            tracemalloc.stop()

    best_candidate = tuple(_index_to_cell(index, size) for index in best_chromosome)
    found = best_score == maximum_fitness and validate_tour(
        best_candidate, size, start, run_config.closed_tour
    )
    return GAResult(
        size=size,
        start=start,
        closed_tour=run_config.closed_tour,
        seed=seed,
        found=found,
        tour=best_candidate if found else None,
        best_candidate=best_candidate,
        fitness=best_score,
        maximum_fitness=maximum_fitness,
        quality_percent=100.0 * best_score / maximum_fitness if maximum_fitness else 100.0,
        generations_completed=generations_completed,
        fitness_evaluations=fitness_evaluations,
        elapsed_seconds=elapsed_seconds,
        peak_traced_memory_bytes=peak_memory_bytes,
    )
