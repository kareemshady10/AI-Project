"""Run repeatable Knight's Tour backtracking measurements."""

from __future__ import annotations

import csv
import json
import platform
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src import BacktrackingConfig, solve_backtracking, validate_tour  # noqa: E402

SIZES = (5, 6, 8)
REPETITIONS = 10
START = (0, 0)
CONFIG = BacktrackingConfig(closed_tour=False, warnsdorff_ordering=True)
RESULTS = ROOT / "results"
RAW_FIELDS = (
    "size", "repetition", "start_row", "start_column", "closed_tour",
    "found", "termination_reason", "validated", "tour_length", "fitness", "maximum_fitness",
    "quality_percent", "nodes_expanded", "fitness_evaluations", "backtracks",
    "elapsed_seconds", "peak_traced_memory_bytes", "tour",
)


def summarize(rows: list[dict[str, object]]) -> dict[str, object]:
    metrics = (
        "elapsed_seconds", "peak_traced_memory_bytes", "nodes_expanded",
        "backtracks", "quality_percent",
    )
    result: dict[str, object] = {
        "runs": len(rows),
        "successes": sum(bool(row["validated"]) for row in rows),
        "success_rate_percent": 100.0 * sum(bool(row["validated"]) for row in rows) / len(rows),
    }
    for metric in metrics:
        values = [float(row[metric]) for row in rows]
        result[metric] = {
            "mean": statistics.mean(values),
            "median": statistics.median(values),
            "standard_deviation": statistics.stdev(values) if len(values) > 1 else 0.0,
            "best": min(values),
            "worst": max(values),
        }
    return result


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    all_rows: list[dict[str, object]] = []
    by_size: dict[str, object] = {}
    for size in SIZES:
        size_rows = []
        for repetition in range(1, REPETITIONS + 1):
            run = solve_backtracking(size, START, CONFIG)
            independently_validated = bool(
                run.found and run.tour is not None
                and validate_tour(run.tour, size, START, CONFIG.closed_tour)
            )
            row: dict[str, object] = {
                "size": size,
                "repetition": repetition,
                "start_row": START[0],
                "start_column": START[1],
                "closed_tour": CONFIG.closed_tour,
                "found": run.found,
                "termination_reason": run.termination_reason,
                "validated": independently_validated,
                "tour_length": len(run.tour) if run.tour else len(run.best_candidate),
                "fitness": run.fitness,
                "maximum_fitness": run.maximum_fitness,
                "quality_percent": run.quality_percent,
                "nodes_expanded": run.nodes_expanded,
                "fitness_evaluations": run.fitness_evaluations,
                "backtracks": run.backtracks,
                "elapsed_seconds": run.elapsed_seconds,
                "peak_traced_memory_bytes": run.peak_traced_memory_bytes,
                "tour": json.dumps(run.tour) if run.tour else "",
            }
            size_rows.append(row)
            all_rows.append(row)
        by_size[str(size)] = summarize(size_rows)

    with (RESULTS / "backtracking_raw_runs.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RAW_FIELDS)
        writer.writeheader()
        writer.writerows(all_rows)

    metadata = {
        "algorithm": "Depth-first backtracking with dynamic Warnsdorff move ordering",
        "tour_type": "open",
        "board_sizes": list(SIZES),
        "start_square": list(START),
        "repetitions_per_size": REPETITIONS,
        "ordering": "At each step, try the unvisited legal square with the fewest onward unvisited moves first; ties use row-major square index.",
        "randomized": False,
        "repeatability_note": "The solver is deterministic under fixed size, start, and ordering. Repeated runs measure runtime/memory variation; node counts and tours are expected to match.",
        "python_version": sys.version.split()[0],
        "platform": platform.platform(),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "timing_note": "Elapsed time and tracemalloc peak cover adjacency setup and search; independent result validation is outside the measured interval.",
        "summary_by_size": by_size,
    }
    (RESULTS / "backtracking_summary.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(json.dumps({"raw_runs": len(all_rows), "summary_by_size": by_size}, indent=2))


if __name__ == "__main__":
    main()
