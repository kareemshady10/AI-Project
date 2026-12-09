
import csv

from src.memetic_algorithm import solve_memetic, MAConfig
from src.genetic_algorithm import GAConfig


config = MAConfig(
    ga=GAConfig(
        population_size=100,
        generations=100,
        elitism=2
    ),
    local_search_steps=10
)

board_sizes = [5, 6, 7, 8]

for size in board_sizes:

    print(f"\n========== {size}x{size} BOARD ==========")

    results = []

    for seed in range(1, 11):

        print(f"Running experiment {seed}/10...")

        result = solve_memetic(
            size,
            config=config,
            seed=seed
        )

        data = result.as_dict()

        results.append({
            "experiment": seed,
            "size": data["size"],
            "seed": data["seed"],
            "found": data["found"],
            "fitness": data["fitness"],
            "maximum_fitness": data["maximum_fitness"],
            "quality_percent": data["quality_percent"],
            "generations_completed": data["generations_completed"],
            "fitness_evaluations": data["fitness_evaluations"],
            "local_search_evaluations": data["local_search_evaluations"],
            "elapsed_seconds": data["elapsed_seconds"],
            "peak_traced_memory_bytes": data["peak_traced_memory_bytes"]
        })

        print(
            f"Found: {data['found']} | "
            f"Quality: {data['quality_percent']:.2f}% | "
            f"Time: {data['elapsed_seconds']:.3f}s"
        )

    filename = f"ma_{size}x{size}_raw_results.csv"

    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

    successes = sum(row["found"] for row in results)
    average_quality = sum(
        row["quality_percent"] for row in results
    ) / len(results)
    average_time = sum(
        row["elapsed_seconds"] for row in results
    ) / len(results)

    print(f"\nResults saved to {filename}")
    print(f"Success rate: {successes}/10 ({successes * 10}%)")
    print(f"Average quality: {average_quality:.2f}%")
    print(f"Average execution time: {average_time:.3f}s")

print("\n========== ALL 40 EXPERIMENTS COMPLETED ==========")
