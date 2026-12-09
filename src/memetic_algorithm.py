
"""Hybrid Memetic Algorithm for the open Knight's Tour."""

from dataclasses import dataclass, asdict
from random import Random
from time import perf_counter
import tracemalloc
from math import exp

try:
    from .genetic_algorithm import (
        GAConfig,
        create_initial_population,
        fitness,
        tournament_select,
        crossover_candidates,
        generate_neighbor,
        replace_population,
        validate_tour,
    )
except ImportError:
    from genetic_algorithm import (
        GAConfig,
        create_initial_population,
        fitness,
        tournament_select,
        crossover_candidates,
        generate_neighbor,
        replace_population,
        validate_tour,
    )


@dataclass(frozen=True)
class MAConfig:
    ga: GAConfig = GAConfig()
    local_search_steps: int = 30
    heuristic_attempts: int = 100


@dataclass(frozen=True)
class MAResult:
    size: int
    start: tuple
    closed_tour: bool
    seed: int | None
    found: bool
    tour: tuple | None
    best_candidate: tuple
    fitness: int
    maximum_fitness: int
    quality_percent: float
    generations_completed: int
    fitness_evaluations: int
    local_search_evaluations: int
    elapsed_seconds: float
    peak_traced_memory_bytes: int

    def as_dict(self):
        return asdict(self)


def get_knight_moves(position, size):
    """Return all legal knight destinations from a square."""

    row, col = position

    offsets = (
        (-2, -1), (-2, 1),
        (-1, -2), (-1, 2),
        (1, -2), (1, 2),
        (2, -1), (2, 1)
    )

    return [
        (row + dr, col + dc)
        for dr, dc in offsets
        if 0 <= row + dr < size
        and 0 <= col + dc < size
    ]


def warnsdorff_candidate(size, start, rng):
    """
    Construct a candidate using randomized Warnsdorff selection.

    If the greedy path gets stuck, append the remaining squares
    randomly so the result remains a complete permutation.
    """

    visited = {start}
    path = [start]
    current = start

    while len(path) < size * size:

        available = [
            move for move in get_knight_moves(current, size)
            if move not in visited
        ]

        if not available:
            break

        # Prefer squares with the fewest onward unvisited moves.
        degrees = {}

        for move in available:
            onward = [
                nxt for nxt in get_knight_moves(move, size)
                if nxt not in visited
                and nxt != move
            ]
            degrees[move] = len(onward)

        minimum_degree = min(degrees.values())

        best_moves = [
            move for move in available
            if degrees[move] == minimum_degree
        ]

        current = rng.choice(best_moves)

        path.append(current)
        visited.add(current)

    # Complete the permutation if the greedy path got stuck.
    remaining = [
        (row, col)
        for row in range(size)
        for col in range(size)
        if (row, col) not in visited
    ]

    rng.shuffle(remaining)
    path.extend(remaining)

    return tuple(path)


def create_heuristic_population(
    size,
    population_size,
    start,
    attempts,
    rng
):
    """Create a diverse population using randomized heuristic attempts."""

    population = []
    seen = set()

    # Generate candidates using randomized Warnsdorff construction.
    for _ in range(attempts):

        candidate = warnsdorff_candidate(size, start, rng)

        if candidate not in seen:
            population.append(candidate)
            seen.add(candidate)

        if len(population) >= population_size:
            break

    # Fill any remaining population slots with random permutations.
    if len(population) < population_size:

        random_candidates = create_initial_population(
            size,
            population_size - len(population),
            start=start,
            seed=rng.randrange(0, 2**32)
        )

        population.extend(random_candidates)

    return population[:population_size]


def simulated_annealing(
    candidate,
    size,
    closed=False,
    max_steps=30,
    rng=None
):
    """Improve a candidate using simulated annealing."""

    current = list(candidate)
    current_fitness = fitness(current, size, closed)

    best_candidate = current.copy()
    best_fitness = current_fitness

    evaluations = 0
    rng = rng or Random()

    if len(current) <= 2:
        return tuple(best_candidate), best_fitness, evaluations

    temperature = 1.5
    cooling_rate = 0.97
    minimum_temperature = 0.02

    for _ in range(max_steps):

        if best_fitness == size * size - 1 + int(closed):
            break

        first_position, second_position = rng.sample(
            range(1, len(current)), 2
        )

        neighbor = current.copy()

        neighbor[first_position], neighbor[second_position] = (
            neighbor[second_position],
            neighbor[first_position]
        )

        neighbor_fitness = fitness(neighbor, size, closed)
        evaluations += 1

        difference = neighbor_fitness - current_fitness

        if (
            difference >= 0
            or rng.random() < exp(difference / temperature)
        ):
            current = neighbor
            current_fitness = neighbor_fitness

        if current_fitness > best_fitness:
            best_candidate = current.copy()
            best_fitness = current_fitness

        temperature = max(
            temperature * cooling_rate,
            minimum_temperature
        )

    return tuple(best_candidate), best_fitness, evaluations


def solve_memetic(size, start=(0, 0), config=None, seed=None):
    """Run the hybrid Memetic Algorithm."""

    if size < 1:
        raise ValueError("Board size must be positive.")

    if (
        not isinstance(start, tuple)
        or len(start) != 2
        or not all(isinstance(value, int) for value in start)
        or not (0 <= start[0] < size and 0 <= start[1] < size)
    ):
        raise ValueError("Starting position is outside the board.")

    config = config or MAConfig()
    ga = config.ga
    ga.validate()

    if config.local_search_steps < 0:
        raise ValueError("Local search steps cannot be negative.")

    if config.heuristic_attempts < 1:
        raise ValueError("Heuristic attempts must be positive.")

    if ga.closed_tour:
        raise ValueError("This hybrid implementation supports open tours only.")

    rng = Random(seed)
    maximum_fitness = size * size - 1

    tracing_started_here = not tracemalloc.is_tracing()

    if tracing_started_here:
        tracemalloc.start()

    try:
        start_time = perf_counter()

        population = create_heuristic_population(
            size,
            ga.population_size,
            start,
            config.heuristic_attempts,
            rng
        )

        scores = [
            fitness(candidate, size, False)
            for candidate in population
        ]

        fitness_evaluations = len(population)
        local_search_evaluations = 0
        generations_completed = 0

        best_index = max(
            range(len(population)),
            key=lambda i: scores[i]
        )

        best_candidate = population[best_index]
        best_score = scores[best_index]

        # Check whether heuristic initialization already found a tour.
        if best_score == maximum_fitness and validate_tour(
            best_candidate, size, start, False
        ):
            elapsed_seconds = perf_counter() - start_time
            _, peak_memory = tracemalloc.get_traced_memory()

            return MAResult(
                size=size,
                start=start,
                closed_tour=False,
                seed=seed,
                found=True,
                tour=best_candidate,
                best_candidate=best_candidate,
                fitness=best_score,
                maximum_fitness=maximum_fitness,
                quality_percent=100.0,
                generations_completed=0,
                fitness_evaluations=fitness_evaluations,
                local_search_evaluations=0,
                elapsed_seconds=elapsed_seconds,
                peak_traced_memory_bytes=peak_memory
            )

        last_improvement_generation = 0

        for generation in range(1, ga.generations + 1):

            if best_score == maximum_fitness:
                break

            # Restart part of the population after stagnation.
            if (
                ga.restart_after_stagnation
                and generation - last_improvement_generation
                >= ga.restart_after_stagnation
            ):

                fresh_population = create_heuristic_population(
                    size,
                    ga.population_size - 1,
                    start,
                    config.heuristic_attempts,
                    rng
                )

                population = [best_candidate] + fresh_population

                scores = [
                    fitness(candidate, size, False)
                    for candidate in population
                ]

                fitness_evaluations += len(population)
                generations_completed = generation
                last_improvement_generation = generation
                continue

            children = []
            required_children = ga.population_size - ga.elitism

            while len(children) < required_children:

                parent_one = tournament_select(
                    population,
                    scores,
                    ga.tournament_size,
                    seed=rng.randrange(0, 2**32)
                )

                parent_two = tournament_select(
                    population,
                    scores,
                    ga.tournament_size,
                    seed=rng.randrange(0, 2**32)
                )

                if rng.random() < ga.crossover_rate:
                    child = crossover_candidates(
                        parent_one,
                        parent_two,
                        size,
                        start=start,
                        strategy=ga.crossover_strategy,
                        seed=rng.randrange(0, 2**32)
                    )
                else:
                    child = parent_one

                if rng.random() < ga.mutation_rate:
                    child = generate_neighbor(
                        child,
                        size,
                        start=start,
                        seed=rng.randrange(0, 2**32)
                    )

                child_score = fitness(child, size, False)
                fitness_evaluations += 1

                child, child_score, evaluations = simulated_annealing(
                    child,
                    size,
                    closed=False,
                    max_steps=config.local_search_steps,
                    rng=rng
                )

                local_search_evaluations += evaluations
                fitness_evaluations += evaluations

                children.append(child)

                if child_score > best_score:
                    best_candidate = child
                    best_score = child_score
                    last_improvement_generation = generation

            population = list(replace_population(
                population,
                children,
                scores,
                elitism=ga.elitism
            ))

            scores = [
                fitness(candidate, size, False)
                for candidate in population
            ]

            fitness_evaluations += len(population)
            generations_completed = generation

            generation_best = max(
                range(len(population)),
                key=lambda i: scores[i]
            )

            if scores[generation_best] > best_score:
                best_candidate = population[generation_best]
                best_score = scores[generation_best]
                last_improvement_generation = generation

        elapsed_seconds = perf_counter() - start_time
        _, peak_memory = tracemalloc.get_traced_memory()

    finally:
        if tracing_started_here:
            tracemalloc.stop()

    found = (
        best_score == maximum_fitness
        and validate_tour(best_candidate, size, start, False)
    )

    return MAResult(
        size=size,
        start=start,
        closed_tour=False,
        seed=seed,
        found=found,
        tour=best_candidate if found else None,
        best_candidate=best_candidate,
        fitness=best_score,
        maximum_fitness=maximum_fitness,
        quality_percent=(
            100 * best_score / maximum_fitness
            if maximum_fitness else 100.0
        ),
        generations_completed=generations_completed,
        fitness_evaluations=fitness_evaluations,
        local_search_evaluations=local_search_evaluations,
        elapsed_seconds=elapsed_seconds,
        peak_traced_memory_bytes=peak_memory
    )
