
import argparse
import csv
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"

RESULTS_DIR.mkdir(exist_ok=True)
FIGURES_DIR.mkdir(exist_ok=True)


def compile_mpi(source, output):
    source_path = SRC_DIR / source
    output_path = BASE_DIR / output

    if not source_path.is_file():
        raise FileNotFoundError(source_path)

    print(f"\nCompiling {source}...")
    subprocess.run(
        ["mpicc", "-O2", str(source_path), "-o", str(output_path)],
        cwd=BASE_DIR,
        check=True
    )
    return str(output_path)


def compile_serial(source, output):
    source_path = SRC_DIR / source
    output_path = BASE_DIR / output

    if not source_path.is_file():
        raise FileNotFoundError(source_path)

    print(f"\nCompiling {source}...")
    subprocess.run(
        ["gcc", "-O2", str(source_path), "-o", str(output_path)],
        cwd=BASE_DIR,
        check=True
    )
    return str(output_path)


def run_mpi(program, processes, arguments=None):
    command = [
        "mpirun", "--oversubscribe", "-np",
        str(processes), program
    ] + (arguments or [])

    print("\nRunning:", " ".join(command))
    subprocess.run(command, cwd=BASE_DIR, check=True)


def run_q1():
    print("\nQUESTION 1")

    program = compile_mpi("program1A.c", "program1A")
    run_mpi(program, 4)

    program = compile_mpi("q1b_blocking.c", "q1b_blocking")
    for p in [4, 6]:
        run_mpi(program, p)

    program = compile_mpi("q1b_non_blocking.c", "q1b_non_blocking")
    for p in [4, 6]:
        run_mpi(program, p)

    program = compile_mpi("q1c.c", "q1c")
    run_mpi(program, 3)

    print("\nQuestion 1 completed.")


def run_q2():
    print("\nQUESTION 2")

    program = compile_mpi("q2a.c", "q2a")
    for p in [1, 2, 4]:
        run_mpi(program, p)

    program = compile_mpi("q2b.c", "q2b")
    run_mpi(program, 4, ["2", "100000"])

    program = compile_mpi("q2c.c", "q2c")
    for p in [2, 4]:
        run_mpi(program, p)

    print("\nQuestion 2 completed.")


def get_execution_time(command):
    result = subprocess.run(
        command,
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        check=True
    )

    for line in result.stdout.splitlines():
        if line.startswith("TIME:"):
            try:
                return float(line.split(":", 1)[1].strip())
            except ValueError:
                raise ValueError(f"Invalid TIME output: {line}")

    raise ValueError(
        f"TIME value not found.\n"
        f"Command: {' '.join(command)}\n"
        f"Output: {result.stdout}\n"
        f"Errors: {result.stderr}"
    )


def run_q3():
    print("\nQUESTION 3")

    serial_program = compile_serial("q3_serial.c", "q3_serial")
    parallel_program = compile_mpi("q3_parallel.c", "q3_parallel")

    problem_sizes = [10**6, 10**7, 10**8]
    process_counts = [1, 2, 4, 8]
    repetitions = 5

    measurements = []
    total_runs = len(problem_sizes) * repetitions * (len(process_counts) + 1)
    current_run = 0

    for n in problem_sizes:

        for run_number in range(1, repetitions + 1):
            current_run += 1
            print(f"\n[{current_run}/{total_runs}] Serial: n={n}, run={run_number}")

            elapsed = get_execution_time([serial_program, str(n)])

            measurements.append({
                "workload": "sum",
                "n": n,
                "p": 0,
                "run": run_number,
                "time_sec": elapsed
            })

        for p in process_counts:
            for run_number in range(1, repetitions + 1):
                current_run += 1
                print(f"\n[{current_run}/{total_runs}] MPI: n={n}, p={p}, run={run_number}")

                command = [
                    "mpirun", "--oversubscribe",
                    "-np", str(p),
                    parallel_program, str(n)
                ]

                elapsed = get_execution_time(command)

                measurements.append({
                    "workload": "sum",
                    "n": n,
                    "p": p,
                    "run": run_number,
                    "time_sec": elapsed
                })

    raw_file = RESULTS_DIR / "raw_timings.csv"

    with raw_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["workload", "n", "p", "run", "time_sec"]
        )
        writer.writeheader()
        writer.writerows(measurements)

    print(f"\nRaw timings saved to: {raw_file}")

    subprocess.run(
        [sys.executable, str(SRC_DIR / "metrics.py")],
        cwd=BASE_DIR,
        check=True
    )

    subprocess.run(
        [sys.executable, str(SRC_DIR / "plot.py")],
        cwd=BASE_DIR,
        check=True
    )

    print("\nQuestion 3 completed.")
    print("Raw timings: results/raw_timings.csv")
    print("Metrics: results/metrics.csv")
    print("Figures: figures/")


def run_all():
    print("\nPDC ASSIGNMENT 4")

    run_q1()
    run_q2()
    run_q3()

    print("\nAll questions completed successfully.")


def run_menu():
    print("\nPDC Assignment 4")
    print("1. Run Question 1")
    print("2. Run Question 2")
    print("3. Run Question 3")
    print("4. Run All Questions")
    print("0. Exit")

    choice = input("\nEnter your choice: ").strip()

    if choice == "1":
        run_q1()
    elif choice == "2":
        run_q2()
    elif choice == "3":
        run_q3()
    elif choice == "4":
        run_all()
    elif choice == "0":
        print("Exiting program.")
    else:
        print("Invalid choice.")


def main():
    parser = argparse.ArgumentParser(
        description="Run PDC Assignment 4 programs."
    )

    group = parser.add_mutually_exclusive_group()
    group.add_argument("--q1", action="store_true")
    group.add_argument("--q2", action="store_true")
    group.add_argument("--q3", action="store_true")
    group.add_argument("--menu", action="store_true")

    args = parser.parse_args()

    try:
        if args.q1:
            run_q1()
        elif args.q2:
            run_q2()
        elif args.q3:
            run_q3()
        elif args.menu:
            run_menu()
        else:
            run_all()

    except subprocess.CalledProcessError as error:
        print(f"\nERROR: Command failed: {error.cmd}", file=sys.stderr)
        sys.exit(error.returncode or 1)

    except FileNotFoundError as error:
        print(f"\nERROR: Required file or command not found: {error}", file=sys.stderr)
        sys.exit(1)

    except (ValueError, KeyboardInterrupt) as error:
        print(f"\nERROR: {error or 'Execution interrupted.'}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

