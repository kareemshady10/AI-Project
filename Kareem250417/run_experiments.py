"""Reproducible GA experiment runner for the assigned Knight's Tour work."""
from __future__ import annotations

import csv
import json
import platform
import statistics
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src.genetic_algorithm import GAConfig, solve_genetic  # noqa: E402

REPETITIONS = 10
SIZES = (5, 6, 8)
BASE = GAConfig(population_size=500, generations=400, crossover_rate=0.85,
                mutation_rate=0.25, tournament_size=3, elitism=2,
                crossover_strategy="edge", restart_after_stagnation=100)


def summarize(rows: list[dict[str, object]], group: str) -> dict[str, object]:
    times = [float(row["elapsed_seconds"]) for row in rows]
    memories = [int(row["peak_traced_memory_bytes"]) for row in rows]
    qualities = [float(row["quality_percent"]) for row in rows]
    successes = [bool(row["found"]) for row in rows]
    fitness = [int(row["fitness"]) for row in rows]
    evaluations = [int(row["fitness_evaluations"]) for row in rows]
    def stats(values: list[float | int], higher_is_better: bool = False) -> dict[str, float]:
        return {"mean": statistics.mean(values), "median": statistics.median(values),
                "stdev": statistics.stdev(values) if len(values) > 1 else 0.0,
                "best": max(values) if higher_is_better else min(values),
                "worst": min(values) if higher_is_better else max(values)}
    return {"group": group, "runs": len(rows), "successes": sum(successes),
            "success_rate_percent": 100.0 * sum(successes) / len(rows),
            "quality_mean_percent": statistics.mean(qualities), "quality_percent": stats(qualities, higher_is_better=True),
            "fitness_mean": statistics.mean(fitness), "fitness_evaluations": stats(evaluations),
            "time_seconds": stats(times),
            "peak_traced_memory_bytes": stats(memories)}


def rebuild_summary_from_csv() -> None:
    """Recompute grouped statistics from the existing CSV without rerunning GA."""
    path = ROOT / "results/ga_raw_runs.csv"
    with path.open(newline="", encoding="utf-8") as f:
        raw_rows = list(csv.DictReader(f))
    groups: dict[str, list[dict[str, object]]] = {}
    for row in raw_rows:
        row["found"] = row["found"].strip().lower() in {"true", "1"}
        for key in ("elapsed_seconds", "quality_percent"):
            row[key] = float(row[key])
        for key in ("peak_traced_memory_bytes", "fitness", "fitness_evaluations"):
            row[key] = int(row[key])
        groups.setdefault(str(row["experiment"]), []).append(row)
    summaries = [summarize(rows, group) for group, rows in groups.items()]
    (ROOT / "results/ga_summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")

def main() -> None:
    if "--summarize-existing" in sys.argv[1:]:
        rebuild_summary_from_csv()
        print("Rebuilt ga_summary.json from existing ga_raw_runs.csv; no experiments rerun.")
        return
    raw: list[dict[str, object]] = []
    groups: dict[str, list[dict[str, object]]] = {}
    # Baseline across three board sizes, ten independent deterministic seeds each.
    for size in SIZES:
        label = f"baseline_n{size}"
        groups[label] = []
        for rep in range(REPETITIONS):
            seed = 20261209 + size * 100 + rep
            result = solve_genetic(size, config=BASE, seed=seed)
            row = {"experiment": label, "replicate": rep + 1, "size": size,
                   "seed": seed, **result.as_dict(),
                   "population_size": BASE.population_size,
                   "generations_limit": BASE.generations,
                   "crossover_rate": BASE.crossover_rate,
                   "mutation_rate": BASE.mutation_rate,
                   "crossover_strategy": BASE.crossover_strategy,
                   "restart_after_stagnation": BASE.restart_after_stagnation,
                   "tournament_size": BASE.tournament_size, "elitism": BASE.elitism}
            raw.append(row); groups[label].append(row)
            print(f"{label} {rep + 1}/{REPETITIONS}: found={result.found}, "
                  f"quality={result.quality_percent:.1f}%, time={result.elapsed_seconds:.3f}s", flush=True)

    # One-factor sensitivity analysis on n=6. Each setting changes one parameter.
    variants = [
        ("population_100", GAConfig(100, 400, 0.85, 0.25, 3, 2, False, "edge", 100)),
        ("population_300", GAConfig(300, 400, 0.85, 0.25, 3, 2, False, "edge", 100)),
        ("mutation_005", GAConfig(300, 400, 0.85, 0.05, 3, 2, False, "edge", 100)),
        ("mutation_040", GAConfig(300, 400, 0.85, 0.40, 3, 2, False, "edge", 100)),
        ("order_crossover", GAConfig(300, 400, 0.85, 0.25, 3, 2, False, "order", 100)),
    ]
    for label, config in variants:
        key = f"{label}_n6"; groups[key] = []
        for rep in range(REPETITIONS):
            seed = 20261209 + 6000 + len(groups) * 100 + rep
            result = solve_genetic(6, config=config, seed=seed)
            row = {"experiment": key, "replicate": rep + 1, "size": 6,
                   "seed": seed, **result.as_dict(),
                   "population_size": config.population_size,
                   "generations_limit": config.generations,
                   "crossover_rate": config.crossover_rate,
                   "mutation_rate": config.mutation_rate,
                   "crossover_strategy": config.crossover_strategy,
                   "restart_after_stagnation": config.restart_after_stagnation,
                   "tournament_size": config.tournament_size, "elitism": config.elitism}
            raw.append(row); groups[key].append(row)
            print(f"{key} {rep + 1}/{REPETITIONS}: found={result.found}, "
                  f"quality={result.quality_percent:.1f}%, time={result.elapsed_seconds:.3f}s", flush=True)

    result_dir = ROOT / "results"
    result_dir.mkdir(exist_ok=True)
    fields = list(raw[0])
    with (result_dir / "ga_raw_runs.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in raw:
            writer.writerow({k: json.dumps(v) if isinstance(v, (tuple, list, dict)) else v for k, v in row.items()})
    summaries = [summarize(rows, name) for name, rows in groups.items()]
    (result_dir / "ga_summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    metadata = {"generated_utc": datetime.now(timezone.utc).isoformat(),
                "python": sys.version, "platform": platform.platform(),
                "replicates_per_setting": REPETITIONS,
                "baseline": asdict(BASE), "sizes": SIZES,
                "sensitivity_settings": {label: asdict(config) for label, config in variants},
                "measurement_note": "Elapsed time includes Python tracemalloc instrumentation; peak memory is Python-traced allocation, not total process RSS."}
    (result_dir / "experiment_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Saved {len(raw)} runs in {result_dir}")
    for item in summaries:
        print(item["group"], "success", item["successes"], "/", item["runs"],
              "mean quality", round(float(item["quality_mean_percent"]), 2),
              "mean time", round(float(item["time_seconds"]["mean"]), 3), "s")

if __name__ == "__main__":
    main()
