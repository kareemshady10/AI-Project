
import statistics


def calculate_metrics(results):
   
    total_runs = len(results)

    if total_runs == 0:
        return {}

    successful_runs = [
        run for run in results
        if run["success"] is True
    ]

    success_rate = (
        len(successful_runs) / total_runs
    ) * 100

    execution_times = [
        run["execution_time"]
        for run in results
    ]

    memory_values = [
        run["memory_usage"]
        for run in results
    ]

    metrics = {
        "total_runs": total_runs,
        "successful_runs": len(successful_runs),
        "success_rate": success_rate,
        "average_time": statistics.mean(execution_times),
        "median_time": statistics.median(execution_times),
        "best_time": min(execution_times),
        "worst_time": max(execution_times),
        "average_memory": statistics.mean(memory_values),
    }

    return metrics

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
            "algorithm": "Backtracking",
            "execution_time": 1.2,
            "memory_usage": 15,
            "success": False
        }
    ]

    metrics = calculate_metrics(test_results)

    print(metrics)
