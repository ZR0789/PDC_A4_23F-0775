import os
import csv
import matplotlib.pyplot as plt
# Get project directories.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
FIGURES_DIR = os.path.join(BASE_DIR, "figures")
METRICS_FILE = os.path.join(RESULTS_DIR, "metrics.csv")

def read_metrics():
    """Read performance metrics from the CSV file."""
    data = []
    with open(METRICS_FILE, "r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            data.append({
                "n": int(row["n"]),
                "p": int(row["p"]),
                "execution_time": float(row["parallel_time_sec"]),
                "speedup": float(row["speedup"]),
                "efficiency": float(row["efficiency"]),
                "overhead": float(row["total_overhead_sec"])
            })
    return data


def draw_plot(ax, data, metric, title, ylabel):
    """Draw a metric against process count for all problem sizes."""
    problem_sizes = sorted(set(row["n"] for row in data))
    for n in problem_sizes:
        selected = sorted(
            [row for row in data if row["n"] == n],
            key=lambda row: row["p"]
        )
        processes = [row["p"] for row in selected]
        values = [row[metric] for row in selected]
        ax.plot(
            processes,
            values,
            marker="o",
            label=f"n = {n:,}"
        )
    ax.set_title(title)
    ax.set_xlabel("Number of Processes (p)")
    ax.set_ylabel(ylabel)
    ax.set_xticks([1, 2, 4, 8])
    ax.grid(True)
    ax.legend()

def main():
    # Create figures directory if it does not exist.
    os.makedirs(FIGURES_DIR, exist_ok=True)
    # Read the calculated metrics.
    data = read_metrics()
    fig, ax = plt.subplots()
    draw_plot( ax, data, "execution_time","Execution Time vs. Number of Processes","Execution Time (seconds)")
    fig.savefig(os.path.join(FIGURES_DIR, "execution_time.png"),dpi=300,bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots()
    draw_plot(ax, data, "speedup","Speedup vs. Number of Processes","Speedup")
    # Add ideal linear speedup for comparison.
    ax.plot([1, 2, 4, 8], [1, 2, 4, 8],linestyle="--",color="black",label="Ideal Linear Speedup")
    ax.legend()
    fig.savefig(os.path.join(FIGURES_DIR, "speedup.png"),dpi=300,bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots()
    draw_plot(ax, data, "efficiency","Efficiency vs. Number of Processes","Efficiency")
    fig.savefig(os.path.join(FIGURES_DIR, "efficiency.png"),dpi=300,bbox_inches="tight")
    plt.close(fig)
    fig, ax = plt.subplots()
    draw_plot(ax, data, "overhead","Total Overhead vs. Number of Processes","Total Overhead (seconds)")
    fig.savefig(os.path.join(FIGURES_DIR, "overhead.png"),dpi=300,bbox_inches="tight")
    plt.close(fig)
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    draw_plot(axes[0, 0], data, "execution_time","Execution Time vs. Processes","Execution Time (seconds)")
    draw_plot(axes[0, 1], data, "speedup","Speedup vs. Processes","Speedup")
    axes[0, 1].plot([1, 2, 4, 8],[1, 2, 4, 8],linestyle="--",color="black",label="Ideal Linear Speedup")
    axes[0, 1].legend()
    draw_plot( axes[1, 0], data, "efficiency","Efficiency vs. Processes","Efficiency")
    draw_plot(axes[1, 1], data, "overhead","Total Overhead vs. Processes","Total Overhead (seconds)")

    fig.suptitle("Parallel Performance Analysis Dashboard")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "dashboard.png"),dpi=300,bbox_inches="tight")
    plt.close(fig)
    print("\nAll five plots generated successfully!")
    print("Saved in:", FIGURES_DIR)

if __name__ == "__main__":
    main()

