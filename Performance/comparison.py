
def compare_algorithms(results):
    
    algorithms = {}

    for run in results:
        name = run["algorithm"]

        if name not in algorithms:
            algorithms[name] = []

        algorithms[name].append(run)

    comparison = {}

    for name, runs in algorithms.items():

        total_runs = len(runs)

        successful_runs = [
            run for run in runs
            if run["success"] is True
        ]

        success_rate = (
            len(successful_runs) / total_runs
        ) * 100

        average_time = sum(
            run["execution_time"]
            for run in runs
        ) / total_runs

        average_memory = sum(
            run["memory_usage"]
            for run in runs
        ) / total_runs

        comparison[name] = {
            "success_rate": success_rate,
            "average_time": average_time,
            "average_memory": average_memory
        }

    return comparison


def display_comparison(comparison):
    """
    Display comparison results in the terminal.
    """

    print("\nAlgorithm Comparison")
    print("-" * 65)

    print(
        f"{'Algorithm':<25}"
        f"{'Success %':<15}"
        f"{'Time (s)':<15}"
        f"{'Memory (MB)':<15}"
    )

    print("-" * 65)

    for name, metrics in comparison.items():

        print(
            f"{name:<25}"
            f"{metrics['success_rate']:<15.2f}"
            f"{metrics['average_time']:<15.3f}"
            f"{metrics['average_memory']:<15.2f}"
        )

if __name__ == "__main__":

    test_results = [
        {
            "algorithm": "Backtracking",
            "execution_time": 0.5,
            "memory_usage": 10,
            "success": True
        },
        {
            "algorithm": "Backtracking",
            "execution_time": 0.8,
            "memory_usage": 12,
            "success": True
        },
        {
            "algorithm": "Genetic Algorithm",
            "execution_time": 0.7,
            "memory_usage": 15,
            "success": True
        },
        {
            "algorithm": "Genetic Algorithm",
            "execution_time": 1.0,
            "memory_usage": 18,
            "success": False
        },
        {
            "algorithm": "Memetic Algorithm",
            "execution_time": 0.6,
            "memory_usage": 14,
            "success": True
        }
    ]

    comparison = compare_algorithms(test_results)

    display_comparison(comparison)
