
import argparse
import csv
import statistics
from pathlib import Path

from src.backtracking import BacktrackingConfig, solve_backtracking
from src.genetic_algorithm import GAConfig, solve_genetic
from src.memetic_algorithm import MAConfig, solve_memetic

BOARD_SIZES = [5, 6, 7, 8]
RUNS_PER_SIZE = 10
START = (0, 0)

OUTPUT_DIR = Path("experiment_results")

# Match the final GUI configurations.
BACKTRACKING_CONFIG = BacktrackingConfig(
    closed_tour=False,
    warnsdorff_ordering=True,
    timeout_seconds=15,
)

GA_CONFIG = GAConfig(
    population_size=500,
    generations=400,
    elitism=2,
    crossover_rate=0.85,
    mutation_rate=0.25,
    tournament_size=3,
    closed_tour=False,
    crossover_strategy="edge",
    restart_after_stagnation=100,
)

MA_CONFIG = MAConfig(
    ga=GAConfig(
        population_size=50,
        generations=100,
        elitism=2,
        crossover_rate=0.85,
        mutation_rate=0.25,
        tournament_size=3,
        closed_tour=False,
        crossover_strategy="edge",
        restart_after_stagnation=50,
    ),
    local_search_steps=30,
    heuristic_attempts=100,
)


def run_one(algorithm, size, run_number):
    seed = 1000 + size * 100 + run_number

    if algorithm == "Backtracking":
        result = solve_backtracking(
            size,
            start=START,
            config=BACKTRACKING_CONFIG,
        )

    elif algorithm == "Genetic Algorithm":
        result = solve_genetic(
            size,
            start=START,
            config=GA_CONFIG,
            seed=seed,
        )

    elif algorithm == "Memetic Algorithm":
        result = solve_memetic(
            size,
            start=START,
            config=MA_CONFIG,
            seed=seed,
        )

    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")

    data = result.as_dict()
    tour = data.get("tour")

    return {
        "algorithm": algorithm,
        "board_size": size,
        "start": START,
        "run": run_number,
        "seed": seed if algorithm != "Backtracking" else "",
        "success": bool(data["found"] and tour),
        "quality_percent": data["quality_percent"],
        "execution_time_seconds": data["elapsed_seconds"],
        "memory_mb": data["peak_traced_memory_bytes"] / (1024 * 1024),
        "solution_length": len(tour) if tour else 0,
        "generations_completed": data.get("generations_completed", ""),
        "nodes_expanded": data.get("nodes_expanded", ""),
        "termination_reason": data.get("termination_reason", ""),
        "error": "",
    }


def save_csv(filename, rows):
    if not rows:
        return

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def create_summary(rows):
    summary = []

    for algorithm in [
        "Backtracking",
        "Genetic Algorithm",
        "Memetic Algorithm",
    ]:
        for size in BOARD_SIZES:
            group = [
                row for row in rows
                if row["algorithm"] == algorithm
                and row["board_size"] == size
                and not row["error"]
            ]

            if not group:
                continue

            times = [row["execution_time_seconds"] for row in group]
            memories = [row["memory_mb"] for row in group]
            qualities = [row["quality_percent"] for row in group]

            successful = sum(row["success"] for row in group)

            summary.append({
                "algorithm": algorithm,
                "board_size": size,
                "completed_runs": len(group),
                "successful_runs": successful,
                "success_rate_percent": successful / len(group) * 100,
                "mean_time_seconds": statistics.mean(times),
                "std_time_seconds": (
                    statistics.stdev(times) if len(times) > 1 else 0
                ),
                "mean_memory_mb": statistics.mean(memories),
                "mean_quality_percent": statistics.mean(qualities),
            })

    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Run one test for each algorithm on a 5x5 board.",
    )
    args = parser.parse_args()

    sizes = [5] if args.smoke_test else BOARD_SIZES
    runs = 1 if args.smoke_test else RUNS_PER_SIZE

    OUTPUT_DIR.mkdir(exist_ok=True)

    algorithms = [
        "Backtracking",
        "Genetic Algorithm",
        "Memetic Algorithm",
    ]

    total = len(sizes) * len(algorithms) * runs
    completed = 0
    all_rows = []

    print(f"Starting {total} experiment runs...", flush=True)

    for size in sizes:
        for algorithm in algorithms:
            for run_number in range(1, runs + 1):
                completed += 1

                print(
                    f"\n[{completed}/{total}] "
                    f"{algorithm} | {size}x{size} | Run {run_number}",
                    flush=True,
                )

                try:
                    row = run_one(algorithm, size, run_number)
                    all_rows.append(row)

                    print(
                        f"Success: {row['success']} | "
                        f"Time: {row['execution_time_seconds']:.4f}s | "
                        f"Memory: {row['memory_mb']:.4f} MB | "
                        f"Quality: {row['quality_percent']:.2f}%",
                        flush=True,
                    )

                except Exception as error:
                    print(f"ERROR: {error}", flush=True)

                    all_rows.append({
                        "algorithm": algorithm,
                        "board_size": size,
                        "start": START,
                        "run": run_number,
                        "seed": "",
                        "success": False,
                        "quality_percent": "",
                        "execution_time_seconds": "",
                        "memory_mb": "",
                        "solution_length": 0,
                        "generations_completed": "",
                        "nodes_expanded": "",
                        "termination_reason": "",
                        "error": str(error),
                    })

    raw_file = OUTPUT_DIR / "all_runs.csv"
    save_csv(raw_file, all_rows)

    if not args.smoke_test:
        summary = create_summary(all_rows)
        summary_file = OUTPUT_DIR / "summary.csv"
        save_csv(summary_file, summary)

        print("\nExperiment summary:")
        for row in summary:
            print(
                f"{row['algorithm']} | {row['board_size']}x{row['board_size']} "
                f"| Success: {row['success_rate_percent']:.1f}% "
                f"| Mean time: {row['mean_time_seconds']:.4f}s"
            )

        print(f"\nRaw results: {raw_file}")
        print(f"Summary: {summary_file}")

    else:
        print(f"\nTest results saved to: {raw_file}")
        print("If all three algorithms ran without errors, the test passed.")


if __name__ == "__main__":
    main()
