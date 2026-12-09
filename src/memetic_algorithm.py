
"""Memetic Algorithm for the Knight's Tour."""

from dataclasses import dataclass, asdict
from random import Random
from time import perf_counter
import tracemalloc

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
    local_search_steps: int = 10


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


def hill_climbing(
    candidate,
    size,
    start=(0, 0),
    closed=False,
    max_steps=10,
    rng=None
):
    """Improve a candidate using Hill Climbing."""

    current = tuple(candidate)
    current_fitness = fitness(current, size, closed)
    evaluations = 0
    rng = rng or Random()

    for step in range(max_steps):
        neighbor = generate_neighbor(
            current,
            size,
            start=start,
            seed=rng.randrange(0, 2**32)
        )

        neighbor_fitness = fitness(neighbor, size, closed)
        evaluations += 1

        if neighbor_fitness <= current_fitness:
            break

        current = neighbor
        current_fitness = neighbor_fitness

    return current, current_fitness, evaluations


def solve_memetic(size, start=(0, 0), config=None, seed=None):
    """Run the Memetic Algorithm."""

    if size < 1:
        raise ValueError("Board size must be positive.")

    config = config or MAConfig()
    ga = config.ga
    ga.validate()

    if config.local_search_steps < 0:
        raise ValueError("Local search steps cannot be negative.")

    rng = Random(seed)
    maximum_fitness = size * size - 1 + int(ga.closed_tour)

    # Start memory tracing only if it is not already active.
    # This allows the shared benchmarking wrapper to manage tracing.
    tracing_started_here = not tracemalloc.is_tracing()

    if tracing_started_here:
        tracemalloc.start()

    try:
        start_time = perf_counter()

        population = list(create_initial_population(
            size,
            ga.population_size,
            start=start,
            seed=rng.randrange(0, 2**32)
        ))

        scores = [
            fitness(candidate, size, ga.closed_tour)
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

        for generation in range(1, ga.generations + 1):

            if best_score == maximum_fitness:
                break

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

                child = crossover_candidates(
                    parent_one,
                    parent_two,
                    size,
                    start=start,
                    strategy=ga.crossover_strategy,
                    seed=rng.randrange(0, 2**32)
                )

                # Local improvement using Hill Climbing.
                child, child_score, evaluations = hill_climbing(
                    child,
                    size,
                    start=start,
                    closed=ga.closed_tour,
                    max_steps=config.local_search_steps,
                    rng=rng
                )

                local_search_evaluations += evaluations

                # Count the initial candidate evaluation and
                # all neighbor evaluations inside Hill Climbing.
                fitness_evaluations += 1 + evaluations

                children.append(child)

                if child_score > best_score:
                    best_candidate = child
                    best_score = child_score

            population = list(replace_population(
                population,
                children,
                scores,
                elitism=ga.elitism
            ))

            scores = [
                fitness(candidate, size, ga.closed_tour)
                for candidate in population
            ]

            fitness_evaluations += len(population)
            generations_completed = generation

            best_index = max(
                range(len(population)),
                key=lambda i: scores[i]
            )

            if scores[best_index] > best_score:
                best_candidate = population[best_index]
                best_score = scores[best_index]

        elapsed_seconds = perf_counter() - start_time
        _, peak_memory = tracemalloc.get_traced_memory()

    finally:
        # Stop tracing only if this function started it.
        # If an external benchmark started it, leave it active.
        if tracing_started_here:
            tracemalloc.stop()

    found = (
        best_score == maximum_fitness
        and validate_tour(
            best_candidate,
            size,
            start,
            ga.closed_tour
        )
    )

    quality_percent = (
        100 * best_score / maximum_fitness
        if maximum_fitness > 0
        else 100.0
    )

    return MAResult(
        size=size,
        start=start,
        closed_tour=ga.closed_tour,
        seed=seed,
        found=found,
        tour=best_candidate if found else None,
        best_candidate=best_candidate,
        fitness=best_score,
        maximum_fitness=maximum_fitness,
        quality_percent=quality_percent,
        generations_completed=generations_completed,
        fitness_evaluations=fitness_evaluations,
        local_search_evaluations=local_search_evaluations,
        elapsed_seconds=elapsed_seconds,
        peak_traced_memory_bytes=peak_memory
    )
