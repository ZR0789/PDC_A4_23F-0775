import os
import csv
import statistics
# Get project directories.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
RAW_FILE = os.path.join(RESULTS_DIR, "raw_timings.csv")
METRICS_FILE = os.path.join(RESULTS_DIR, "metrics.csv")

def read_timings():
    """Read raw execution times and group them by problem size and process count."""
    timings = {}
    with open(RAW_FILE, "r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            n = int(row["n"])
            p = int(row["p"])
            time_sec = float(row["time_sec"])
            key = (n, p)
            if key not in timings:
                timings[key] = []
            timings[key].append(time_sec)
    return timings


def calculate_metrics(serial_time, parallel_time, p):
    """Calculate the five performance metrics."""
    speedup = serial_time / parallel_time
    efficiency = speedup / p
    cost = p * parallel_time
    overhead = cost - serial_time
    # Serial fraction formula is undefined for p = 1.
    if p == 1:
        serial_fraction = None
    else:
        serial_fraction = (
            (1 / speedup - 1 / p) / (1 - 1 / p)
        )
    return speedup, efficiency, cost, overhead, serial_fraction
def main():
    # Read all measurements from the raw CSV file.
    timings = read_timings()
    results = []
    problem_sizes = sorted(set(n for n, p in timings.keys()))
    for n in problem_sizes:
        # Calculate the median serial execution time.
        serial_time = statistics.median(timings[(n, 0)])
        for p in [1, 2, 4, 8]:
            # Calculate the median parallel execution time.
            parallel_time = statistics.median(timings[(n, p)])
            # Calculate all performance metrics.
            speedup, efficiency, cost, overhead, fraction = (calculate_metrics(serial_time, parallel_time, p))
            results.append({"workload": "sum","n": n,"p": p,"serial_time_sec": serial_time,"parallel_time_sec": parallel_time,"speedup": speedup, "efficiency": efficiency,"cost_sec": cost,"total_overhead_sec": overhead,"serial_fraction": (
                    fraction if fraction is not None else "N/A"
                )
            })
    # Save the calculated metrics to CSV
    with open(METRICS_FILE, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )
        writer.writeheader()
        writer.writerows(results)
    print("\nMetrics saved to:", METRICS_FILE)
    # Display all calculated metrics in a formatted table.
    print("\nPERFORMANCE METRICS")
    print(
        f"{'n':>12} {'p':>3} {'T_S':>10} {'T_P':>10} "
        f"{'Speedup':>10} {'Efficiency':>11} "
        f"{'Cost':>10} {'Overhead':>10} {'Serial f':>10}"
    )
    for row in results:
        fraction = row["serial_fraction"]
        if fraction == "N/A":
            fraction = "N/A"
        else:
            fraction = f"{float(fraction):.4f}"
        print(
            f"{row['n']:>12} "
            f"{row['p']:>3} "
            f"{row['serial_time_sec']:>10.6f} "
            f"{row['parallel_time_sec']:>10.6f} "
            f"{row['speedup']:>10.4f} "
            f"{row['efficiency']:>11.4f} "
            f"{row['cost_sec']:>10.6f} "
            f"{row['total_overhead_sec']:>10.6f} "
            f"{fraction:>10}"
        )
    # Bonus: Find the smallest tested problem size
    # that achieves efficiency of at least 0.6.
    print("\nBONUS: Efficiency >= 0.6")
    for p in [2, 4, 8]:
        qualifying_sizes = [
            row["n"] for row in results
            if row["p"] == p and row["efficiency"] >= 0.6]
        if qualifying_sizes:
            print(
                f"p={p}: Smallest qualifying n = "
                f"{min(qualifying_sizes)}"
            )
        else:
            print(f"p={p}: No tested size achieved efficiency >= 0.6")
if __name__ == "__main__":
    main()

