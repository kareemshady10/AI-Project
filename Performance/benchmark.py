
import csv
from pathlib import Path
from statistics import mean

from Performance.Src.backtracking import (
    solve_backtracking,
    BacktrackingConfig,
)
from Performance.Src.genetic_algorithm import (
    solve_genetic,
    GAConfig,
)
from Performance.Src.memetic_algorithm import (
    solve_memetic,
    MAConfig,
)


PROJECT_DIR = Path(__file__).resolve().parent
RESULTS_FILE = PROJECT_DIR / "results.csv"


def run_benchmark(algorithm_name, solver, runs=10, size=5):
    """Benchmark one algorithm using its own measured runtime and memory."""

    rows = []

    for run_number in range(runs):
        seed = 42 + run_number

        if algorithm_name == "Backtracking":
            result = solver(
                size,
                start=(0, 0),
                config=BacktrackingConfig(
                    max_nodes=500_000,
                    timeout_seconds=10,
                ),
            )
        else:
            result = solver(
                size,
                start=(0, 0),
                seed=seed,
            )

        rows.append({
            "algorithm": algorithm_name,
            "board_size": size,
            "run": run_number + 1,
            "seed": seed,
            "success": bool(result.found),
            "quality_percent": getattr(
                result, "quality_percent", 0
            ),
            "fitness": getattr(result, "fitness", ""),
            "elapsed_seconds": result.elapsed_seconds,
            "memory_mb": (
                result.peak_traced_memory_bytes
                / (1024 * 1024)
            ),
            "generations": getattr(
                result, "generations_completed", ""
            ),
            "fitness_evaluations": getattr(
                result, "fitness_evaluations", ""
            ),
            "local_search_evaluations": getattr(
                result, "local_search_evaluations", ""
            ),
            "nodes_expanded": getattr(
                result, "nodes_expanded", ""
            ),
            "backtracks": getattr(
                result, "backtracks", ""
            ),
        })

    successful_runs = sum(row["success"] for row in rows)

    summary = {
        "algorithm": algorithm_name,
        "board_size": size,
        "total_runs": runs,
        "successful_runs": successful_runs,
        "success_rate": successful_runs / runs * 100,
        "average_time": mean(
            row["elapsed_seconds"] for row in rows
        ),
        "average_memory_mb": mean(
            row["memory_mb"] for row in rows
        ),
        "average_quality": mean(
            row["quality_percent"] for row in rows
        ),
    }

    return rows, summary


def main():
    # Use the same GA settings for GA and MA.
    ga_config = GAConfig(
        population_size=100,
        generations=100,
    )

    algorithms = [
        (
            "Backtracking",
            lambda size, start, config: solve_backtracking(
                size, start=start, config=config
            ),
        ),
        (
            "Genetic",
            lambda size, start, config: solve_genetic(
                size, start=start, config=config
            ),
        ),
        (
            "Memetic",
            lambda size, start, config: solve_memetic(
                size,
                start=start,
                config=MAConfig(ga=ga_config),
            ),
        ),
    ]

    all_rows = []
    summaries = []

    # Start with 5x5. We can add larger boards after this works.
    board_sizes = [5,6,7]
    runs = 10

    for size in board_sizes:
        print(f"\nBenchmarking board size: {size}x{size}")

        for name, solver in algorithms:
            print(f"Running {name}...")

            if name == "Backtracking":
                rows, summary = run_benchmark(
                    name,
                    solve_backtracking,
                    runs=runs,
                    size=size,
                )
            elif name == "Genetic":
                rows, summary = run_benchmark(
                    name,
                    lambda n, start, seed: solve_genetic(
                        n, start=start, config=ga_config, seed=seed
                    ),
                    runs=runs,
                    size=size,
                )
            else:
                rows, summary = run_benchmark(
                    name,
                    lambda n, start, seed: solve_memetic(
                        n,
                        start=start,
                        config=MAConfig(ga=ga_config),
                        seed=seed,
                    ),
                    runs=runs,
                    size=size,
                )

            all_rows.extend(rows)
            summaries.append(summary)

            print(
                f"Success: {summary['success_rate']:.1f}% | "
                f"Avg time: {summary['average_time']:.6f}s | "
                f"Avg memory: {summary['average_memory_mb']:.4f} MB | "
                f"Avg quality: {summary['average_quality']:.1f}%"
            )

    if all_rows:
        with open(
            RESULTS_FILE,
            "w",
            newline="",
            encoding="utf-8",
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=all_rows[0].keys(),
            )
            writer.writeheader()
            writer.writerows(all_rows)

    print(f"\nDetailed results saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    main()
