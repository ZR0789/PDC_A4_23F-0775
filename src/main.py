import os
import sys
import csv
import subprocess
# Set project folder paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(BASE_DIR, "src")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
FIGURES_DIR = os.path.join(BASE_DIR, "figures")
# Create output folders if they do not exist
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(FIGURES_DIR, exist_ok=True)
# Compile an MPI C program using mpicc
def compile_mpi(source, output):
    source_path = os.path.join(SRC_DIR, source)
    output_path = os.path.join(BASE_DIR, output)
    print(f"\nCompiling {source}...")
    subprocess.run(["mpicc", "-O2", source_path, "-o", output_path], check=True)
    return output_path
# Compile a serial C program using gcc
def compile_serial(source, output):
    source_path = os.path.join(SRC_DIR, source)
    output_path = os.path.join(BASE_DIR, output)
    print(f"\nCompiling {source}...")
    subprocess.run(["gcc", "-O2", source_path, "-o", output_path], check=True)
    return output_path
# Run an MPI program with the given number of processes
def run_mpi(program, processes, arguments=None):
    if arguments is None:
        arguments = []
    command = ["mpirun", "--oversubscribe", "-np", str(processes), program] + arguments
    print("\nRunning:", " ".join(command))
    subprocess.run(command, check=True)
# Execute all programs for Question 1
def run_q1():
    print("\nQuestion 1")
    # Q1A: Chain communication with 4 processes
    program = compile_mpi("program1A.c", "program1A")
    run_mpi(program, 4)
    # Q1B: Blocking ring communication with 4 and 6 processes
    program = compile_mpi("q1b_blocking.c", "q1b_blocking")
    for p in [4, 6]:
        run_mpi(program, p)
    # Q1B: Nonblocking ring communication with 4 and 6 processes
    program = compile_mpi("q1b_non_blocking.c", "q1b_non_blocking")
    for p in [4, 6]:
        run_mpi(program, p)
    # Q1C: All-to-all communication with 3 processes
    program = compile_mpi("q1c.c", "q1c")
    run_mpi(program, 3)
    print("\nQuestion 1 completed.")
# Execute all programs for Question 2
def run_q2():
    print("\nQuestion 2")
    # Q2A: Parallel array sum using 1, 2, and 4 processes
    program = compile_mpi("q2a.c", "q2a")
    for p in [1, 2, 4]:
        run_mpi(program, p)
    # Q2B: Distributed prime counting using 4 processes
    program = compile_mpi("q2b.c", "q2b")
    run_mpi(program, 4, ["2", "100000"])
    # Q2C: Matrix-vector multiplication using 2 and 4 processes
    program = compile_mpi("q2c.c", "q2c")
    for p in [2, 4]:
        run_mpi(program, p)
    print("\nQuestion 2 completed.")
# Run a program and extract its execution time
def get_execution_time(command):
    result = subprocess.run(command,capture_output=True,text=True,check=True)
    # Find the line containing the execution time
    for line in result.stdout.splitlines():
        if line.startswith("TIME:"):
            return float(line.split(":")[1].strip())
    raise ValueError("TIME value not found in output.")

# Execute benchmarks and collect performance results for Question 3
def run_q3():
    print("\nQuestion 3")
    # Compile serial and parallel programs
    serial_program = compile_serial("q3_serial.c", "q3_serial")
    parallel_program = compile_mpi("q3_parallel.c", "q3_parallel")
    # Define input sizes, process counts, and repetitions
    problem_sizes = [10**6, 10**7, 10**8]
    process_counts = [1, 2, 4, 8]
    repetitions = 5
    measurements = []
    total_runs = len(problem_sizes) * repetitions * (len(process_counts) + 1)
    current_run = 0
    # Test each problem size
    for n in problem_sizes:
        # Run the serial program five times for the baseline
        for run in range(1, repetitions + 1):
            current_run += 1
            print(f"\n[{current_run}/{total_runs}] Serial n={n}, run={run}")
            elapsed = get_execution_time([serial_program, str(n)])
            measurements.append({"workload": "sum","n": n,"p": 0,"run": run,"time_sec": elapsed})

        # Run the parallel program with different process counts
        for p in process_counts:
            for run in range(1, repetitions + 1):
                current_run += 1
                print(f"\n[{current_run}/{total_runs}] MPI n={n}, p={p}, run={run}")
                command = ["mpirun", "--oversubscribe","-np", str(p),parallel_program,str(n)]
                elapsed = get_execution_time(command)
                measurements.append({"workload": "sum","n": n,"p": p,"run": run,"time_sec": elapsed})
    # Save all execution times in a CSV file
    raw_file = os.path.join(RESULTS_DIR, "raw_timings.csv")
    with open(raw_file, "w", newline="") as file:
        writer = csv.DictWriter(file,fieldnames=["workload", "n", "p", "run", "time_sec"])
        writer.writeheader()
        writer.writerows(measurements)
    print("\nRaw timings saved.")
    # Calculate average time, speedup, and efficiency
    subprocess.run([sys.executable, os.path.join(SRC_DIR, "metrics.py")],check=True)
    # Generate performance graphs using the calculated metrics
    subprocess.run([sys.executable, os.path.join(SRC_DIR, "plot.py")],check=True)
    print("\nQuestion 3 completed.")
    print("Check results/ and figures/ folders.")
# Run all three questions in sequence
def run_all():
    run_q1()
    run_q2()
    run_q3()
    print("\nAll questions completed.")
# Display the menu and execute the selected question
def main():
    print("\nPDC Assignment 4 - MPI Programs")
    print("1. Run Question 1")
    print("2. Run Question 2")
    print("3. Run Question 3")
    print("4. Run All Questions")
    print("0. Exit")
    choice = input("\nEnter your choice: ").strip()
    try:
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
    # Handle compilation or execution errors
    except subprocess.CalledProcessError as error:
        print("\nAn error occurred.")
        print("Command:", error.cmd)
        sys.exit(1)
    # Handle missing files or commands
    except FileNotFoundError as error:
        print("\nRequired file or command not found:")
        print(error)
        sys.exit(1)
if __name__ == "__main__":
    main()

