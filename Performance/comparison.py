
import csv
from pathlib import Path
from statistics import mean


PROJECT_DIR = Path(__file__).resolve().parent
RESULTS_FILE = PROJECT_DIR / "results.csv"


def load_results(file_path=RESULTS_FILE):
    """Load benchmark results from CSV."""

    with open(file_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        results = []

        for row in reader:
            results.append({
                "algorithm": row["algorithm"],
                "success": row["success"].strip().lower() == "true",
                "execution_time": float(row["elapsed_seconds"]),
                "memory_usage": float(row["memory_mb"]),
                "quality_percent": float(row["quality_percent"]),
            })

    return results


def compare_algorithms(results):
    algorithms = {}

    for run in results:
        name = run["algorithm"]
        algorithms.setdefault(name, []).append(run)

    comparison = {}

    for name, runs in algorithms.items():
        total_runs = len(runs)

        successful_runs = [
            run for run in runs
            if run["success"]
        ]

        comparison[name] = {
            "total_runs": total_runs,
            "successful_runs": len(successful_runs),
            "success_rate": (
                len(successful_runs) / total_runs
            ) * 100,
            "average_time": mean(
                run["execution_time"] for run in runs
            ),
            "average_memory": mean(
                run["memory_usage"] for run in runs
            ),
            "average_quality": mean(
                run["quality_percent"] for run in runs
            ),
        }

    return comparison


def display_comparison(comparison):
    print("\nAlgorithm Comparison")
    print("-" * 90)

    print(
        f"{'Algorithm':<20}"
        f"{'Success %':<13}"
        f"{'Avg Time (s)':<16}"
        f"{'Memory (MB)':<15}"
        f"{'Quality %':<13}"
        f"{'Runs':<8}"
    )

    print("-" * 90)

    for name, metrics in comparison.items():
        print(
            f"{name:<20}"
            f"{metrics['success_rate']:<13.1f}"
            f"{metrics['average_time']:<16.6f}"
            f"{metrics['average_memory']:<15.4f}"
            f"{metrics['average_quality']:<13.1f}"
            f"{metrics['total_runs']:<8}"
        )


if __name__ == "__main__":
    results = load_results()
    comparison = compare_algorithms(results)
    display_comparison(comparison)
