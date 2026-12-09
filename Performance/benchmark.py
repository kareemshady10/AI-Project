
import time
import tracemalloc


def run_benchmark(algorithm, runs=10):
   

    execution_times = []
    memory_usages = []
    successful_runs = 0

    for _ in range(runs):

        tracemalloc.start()

        start_time = time.perf_counter()

        result = algorithm()

        end_time = time.perf_counter()

        current_memory, peak_memory = tracemalloc.get_traced_memory()

        tracemalloc.stop()

        execution_time = end_time - start_time
        memory_usage = peak_memory / (1024 * 1024)

        execution_times.append(execution_time)
        memory_usages.append(memory_usage)

        if result is not None:
            successful_runs += 1

    average_time = sum(execution_times) / runs
    average_memory = sum(memory_usages) / runs

    success_rate = (successful_runs / runs) * 100

    return {
        "total_runs": runs,
        "successful_runs": successful_runs,
        "success_rate": success_rate,
        "average_time": average_time,
        "average_memory": average_memory
    }


if __name__ == "__main__":

    def test_algorithm():
        # Temporary test function
        time.sleep(0.1)
        return True

    results = run_benchmark(test_algorithm, runs=10)

    print("Benchmark Results:")
    print(results)
