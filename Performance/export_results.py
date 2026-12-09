
import csv


def export_results(results, filename="results.csv"):
    

    if not results:
        print("No results to export.")
        return

    fieldnames = results[0].keys()

    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"Results exported successfully to {filename}")

if __name__ == "__main__":

    test_results = [
        {
            "algorithm": "Backtracking",
            "board_size": "6x6",
            "execution_time": 0.5,
            "memory_usage": 10,
            "success": True
        },
        {
            "algorithm": "Genetic Algorithm",
            "board_size": "6x6",
            "execution_time": 0.8,
            "memory_usage": 12,
            "success": True
        },
        {
            "algorithm": "Memetic Algorithm",
            "board_size": "6x6",
            "execution_time": 1.2,
            "memory_usage": 15,
            "success": False
        }
    ]

    export_results(test_results)
