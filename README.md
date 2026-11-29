## 1. Project Overview

This project implements MPI programs and a performance-analysis workflow for Parallel and Distributed Computing Assignment 4. It covers point-to-point communication, deadlock-safe ring communication, all-to-all exchange, MPI collective operations, and a comparison of serial and parallel execution.

The assignment is divided into three main parts:

- **Question 1 — Ring Communication and Deadlock-Safe MPI:** A point-to-point message chain, blocking and non-blocking ring communication, and an all-to-all exchange.
- **Question 2 — MPI Collective Operations:** Parallel array summation, distributed prime counting, and matrix-vector multiplication using collective communication.
- **Question 3 — Parallel Performance Analyzer:** A serial and MPI implementation of summing the integers from 1 to `n`, repeated timing runs, performance metrics, and automatically generated plots.

### Chosen Workload — Option 1: Sum of n Numbers

For Question 3, **Option 1: Sum of n Numbers** was selected. The workload calculates the sum of all integers from 1 to `n`:

\[
S = 1 + 2 + \cdots + n
\]

This workload was selected because it is straightforward to understand and can be divided among multiple MPI processes. In the parallel implementation, each process receives a portion of the integer range and calculates a local sum. The partial sums are combined at the root process using `MPI_Reduce` with the `MPI_SUM` operation.

The result can be checked using the mathematical formula:

\[
S = \frac{n(n+1)}{2}
\]

This makes correctness verification simple. The workload also helps demonstrate that adding more processes does not necessarily improve performance. MPI introduces process coordination, synchronization, and reduction overhead. By testing different problem sizes and process counts, the project compares execution time, speedup, efficiency, cost, and total overhead to study the scalability of the parallel implementation.

---

## 2. Repository Structure

```text
PDC_A4_23F-0775/
├── src/
│   ├── program1A.c
│   ├── q1b_blocking.c
│   ├── q1b_non_blocking.c
│   ├── q1c.c
│   ├── q2a.c
│   ├── q2b.c
│   ├── q2c.c
│   ├── q3_serial.c
│   ├── q3_parallel.c
│   ├── main.py
│   ├── metrics.py
│   └── plot.py
├── results/
│   ├── raw_timings.csv
│   └── metrics.csv
├── figures/
│   ├── execution_time.png
│   ├── speedup.png
│   ├── efficiency.png
│   ├── overhead.png
│   └── dashboard.png
├── README.md
├── requirements.txt
└── .gitignore
```

The C files contain the MPI and serial implementations. `main.py` compiles and runs the programs. `metrics.py` reads the recorded timings and calculates performance metrics, while `plot.py` generates the figures from `metrics.csv`.

The benchmark results are saved in `results/`, and the generated visualizations are saved in `figures/`.

---

## 3. Machine Specifications

The benchmarks were run in an Ubuntu virtual machine. Complete the bracketed fields below using the specifications of the VM on which the timings were collected.

| Component | Specification |
|---|---|
| CPU model | **[Fill in from `lscpu`]** |
| CPU cores | **[Fill in the number of cores available to the VM]** |
| CPU threads / logical CPUs | **[Fill in from `lscpu` or `nproc`]** |
| RAM | **[Fill in the VM's available RAM]** |
| Operating system | Ubuntu **[add exact version]** |
| MPI implementation | Open MPI **[add version]** |
| C compiler | GCC **[add version]** |
| Python | Python 3 **[add version]** |

Use the following commands in the Ubuntu terminal to obtain the values:

```bash
lscpu
nproc
free -h
cat /etc/os-release
mpirun --version
gcc --version
python3 --version
```

The CPU and RAM values reported inside the virtual machine should be used in this table, because the VM may have access to fewer resources than the host computer.

---

## 4. Technologies and Dependencies

The project uses:

- **C:** Implementation of the serial and MPI programs.
- **MPI / Open MPI:** Message passing between processes and collective communication.
- **GCC:** Compilation of the serial C program.
- **`mpicc`:** Compilation of MPI C programs.
- **Python 3:** Benchmark automation, metrics calculation, and plotting.
- **Matplotlib:** Generation of performance graphs.
- **NumPy and Pandas:** Listed in `requirements.txt` as Python dependencies.

### System Requirements

On Ubuntu, install the compiler, MPI implementation, and Python tools:

```bash
sudo apt update
sudo apt install build-essential openmpi-bin libopenmpi-dev python3 python3-pip
```

Install the Python dependencies from the repository root:

```bash
python3 -m pip install -r requirements.txt
```

The contents of `requirements.txt` are:

```text
numpy
matplotlib
pandas
```

---

## 5. How to Compile and Run

Run the Python program from the repository root:

```bash
python3 src/main.py
```

The runner displays a menu:

| Menu option | Operation |
|---|---|
| `1` | Compile and run Question 1 programs |
| `2` | Compile and run Question 2 programs |
| `3` | Run Question 3 benchmarks, calculate metrics, and generate plots |
| `4` | Run Questions 1, 2, and 3 in sequence |
| `0` | Exit |

To execute the complete assignment workflow, enter **`4`** when the menu appears. To run only the performance analyzer, enter **`3`**.

The runner uses `mpicc -O2` for MPI programs and `gcc -O2` for the serial program. MPI runs use `mpirun --oversubscribe` with the process counts specified for each question.

### Question 1 Run Configuration

| Program | Process count(s) |
|---|---:|
| 1A — Point-to-point message chain | 4 |
| 1B — Blocking ring | 4 and 6 |
| 1B — Non-blocking ring | 4 and 6 |
| 1C — All-to-all exchange | 3 |

### Question 2 Run Configuration

| Program | Process count(s) | Input |
|---|---:|---|
| 2A — Parallel array sum | 1, 2, and 4 | `N = 1,000,000` |
| 2B — Distributed prime counter | 4 | Range `[2, 100000]` |
| 2C — Matrix-vector multiplication | 2 and 4 | `M = 8` |

### Question 3 Benchmark Configuration

| Setting | Values |
|---|---|
| Workload | Sum of integers from 1 to `n` |
| Problem sizes | `1,000,000`, `10,000,000`, `100,000,000` |
| MPI process counts | 1, 2, 4, and 8 |
| Repetitions | 5 runs for every problem-size/process-count combination |
| Serial baseline | 5 serial runs for each problem size |
| Raw measurements | `results/raw_timings.csv` |
| Calculated metrics | `results/metrics.csv` |
| Generated plots | `figures/` |

For the raw CSV, `p = 0` is used to identify the serial baseline. The MPI runs are recorded with `p = 1`, `2`, `4`, and `8`. The metrics program uses the median of the five serial timings as \(T_S\) and the median of the five timings for each MPI process count as \(T_P\).

There are 75 raw measurements in total: 3 problem sizes multiplied by 5 serial runs plus 3 problem sizes multiplied by 4 MPI process counts multiplied by 5 runs.

---

## 6. Implementation Summary

### Question 1 — Ring Communication and Deadlock-Safe MPI

| Program | Description |
|---|---|
| **1A — Point-to-Point Message Chain** | Runs with exactly four processes. Process 0 sends `42` to process 1. Process 1 multiplies the value by 2 and sends `84` to process 2. Process 2 adds 10 and sends `94` to process 3, which prints the final value. The messages use tags to identify the communication steps. |
| **1B — Blocking Ring** | Each process sends its rank to the next process and receives a value from the previous process. Even-ranked processes send first, while odd-ranked processes receive first, avoiding the circular wait that can cause deadlock. |
| **1B — Non-Blocking Ring** | Performs the same ring exchange using `MPI_Irecv`, `MPI_Isend`, and `MPI_Waitall` to complete both communication operations. |
| **1C — All-to-All Exchange** | Each process exchanges one integer with every other process using `MPI_Send` and `MPI_Recv`. Lower-ranked and higher-ranked processes use complementary send/receive ordering to avoid deadlock. The receive-buffer entry for the process itself remains `-1`, since no self-message is exchanged. |

For Program 1C, the data sent by process `i` to process `j` is `i * 10 + j`. Therefore, process `j` should receive `i * 10 + j` in `recv_buf[i]`.

### Question 2 — MPI Collective Operations

| Program | Description |
|---|---|
| **2A — Parallel Array Sum** | Process 0 initializes an array of one million integers, where `arr[i] = i + 1`. `MPI_Scatter` distributes equal chunks, each process calculates a local sum, and `MPI_Reduce` combines the partial sums using `MPI_SUM`. The root compares the result with \(N(N+1)/2\) and prints PASS or FAIL. |
| **2B — Distributed Prime Counter** | Process 0 reads the range endpoints from command-line arguments and broadcasts them together in a two-element array using `MPI_Bcast`. Each process counts primes in its assigned sub-range. `MPI_Gather` collects the local counts at the root, which prints each process's count and the total. |
| **2C — Matrix-Vector Multiplication** | The root initializes an \(8 \times 8\) matrix with `A[i][j] = i + j` and a vector with `x[i] = i + 1`. The vector is broadcast using `MPI_Bcast`, matrix rows are distributed using `MPI_Scatter`, and each process calculates its assigned part of the result. `MPI_Gather` collects the final vector, which is compared with a serial result. |

---

## 7. Q3 Metrics Engine

The `metrics.py` module reads `results/raw_timings.csv`, groups the measurements by problem size and process count, calculates median execution times, and computes the required performance metrics.

| Metric | Formula | Description |
|---|---|---|
| Speedup | \(S = T_S / T_P\) | Ratio of serial execution time to parallel execution time. |
| Efficiency | \(E = S / p\) | Speedup per process; indicates how effectively the processes are being used. |
| Cost | \(C = p \times T_P\) | Total process-time cost of the parallel execution. |
| Total Overhead | \(T_o = p \times T_P - T_S\) | Extra process-time cost compared with the serial execution time. |
| Amdahl Serial Fraction | \(f = \frac{1/S - 1/p}{1 - 1/p}\) | Estimates the serial fraction implied by the measured speedup. |

Here, \(T_S\) is the median serial execution time, \(T_P\) is the median parallel execution time, and `p` is the number of MPI processes. The Amdahl serial-fraction formula is undefined for `p = 1`, so the program reports `N/A` for that case.

The module saves the calculated values to `results/metrics.csv` and prints a formatted performance table in the terminal.

### Bonus — Efficiency Threshold

The current bonus code checks the tested problem sizes for an efficiency of at least 0.6. It reports the smallest tested size that meets the threshold for each process count. It does **not** extrapolate an untested problem size.

For the current measurements:

- `p = 2`: the smallest tested size meeting the numerical threshold is `1,000,000`.
- `p = 4`: none of the tested sizes reaches the threshold.
- `p = 8`: none of the tested sizes reaches the threshold.

The `p = 2`, `n = 1,000,000` efficiency is greater than 1, so this threshold result should be interpreted cautiously because the timing measurements are very short and affected by measurement variation.

---

## 8. Benchmark Results

The following table contains the values calculated by `metrics.py` and saved in `results/metrics.csv`. Execution times and overhead are in seconds.

| n | p | Serial Time \(T_S\) | Parallel Time \(T_P\) | Speedup | Efficiency | Cost | Total Overhead | Serial Fraction |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,000,000 | 1 | 0.000726 | 0.000649 | 1.1189 | 1.1189 | 0.000649 | -0.000077 | N/A |
| 1,000,000 | 2 | 0.000726 | 0.000354 | 2.0520 | 1.0260 | 0.000707 | -0.000018 | -0.0254 |
| 1,000,000 | 4 | 0.000726 | 0.003737 | 0.1941 | 0.0485 | 0.014950 | 0.014224 | 6.5344 |
| 1,000,000 | 8 | 0.000726 | 0.003537 | 0.2051 | 0.0256 | 0.028299 | 0.027573 | 5.4286 |
| 10,000,000 | 1 | 0.006185 | 0.005776 | 1.0709 | 1.0709 | 0.005776 | -0.000410 | N/A |
| 10,000,000 | 2 | 0.006185 | 0.003512 | 1.7614 | 0.8807 | 0.007023 | 0.000838 | 0.1355 |
| 10,000,000 | 4 | 0.006185 | 0.005065 | 1.2211 | 0.3053 | 0.020262 | 0.014077 | 0.7586 |
| 10,000,000 | 8 | 0.006185 | 0.005619 | 1.1008 | 0.1376 | 0.044953 | 0.038767 | 0.8954 |
| 100,000,000 | 1 | 0.061783 | 0.054378 | 1.1362 | 1.1362 | 0.054378 | -0.007405 | N/A |
| 100,000,000 | 2 | 0.061783 | 0.034108 | 1.8114 | 0.9057 | 0.068216 | 0.006432 | 0.1041 |
| 100,000,000 | 4 | 0.061783 | 0.039168 | 1.5774 | 0.3943 | 0.156674 | 0.094891 | 0.5120 |
| 100,000,000 | 8 | 0.061783 | 0.036284 | 1.7028 | 0.2128 | 0.290271 | 0.228488 | 0.5283 |

---

## 9. Results Analysis

The benchmark results show that increasing the number of MPI processes does not always reduce execution time. Across the three tested problem sizes, two processes provide the strongest measured performance overall. For \(n = 10^6\), the two-process run has a speedup of approximately 2.05 and an efficiency of 1.026. For \(n = 10^7\), it has a speedup of approximately 1.76 and an efficiency of 0.881. For \(n = 10^8\), it achieves a speedup of approximately 1.81 and an efficiency of 0.906. These results indicate that dividing the summation work between two processes reduces the measured execution time compared with the serial baseline.

Using four or eight processes does not consistently improve performance. For \(n = 10^6\), both four and eight processes are slower than the serial baseline. For \(n = 10^7\), speedup drops from approximately 1.76 with two processes to 1.22 with four processes and 1.10 with eight processes. For \(n = 10^8\), four and eight processes still achieve speedup, but neither outperforms the two-process configuration. This shows that adding more workers does not automatically provide better scalability.

The results can be explained by parallel overhead. Each process calculates only part of the sum, but the program must also coordinate the processes and combine their local results using `MPI_Reduce`. Process scheduling, MPI communication, synchronization, and the reduction operation all contribute to overhead. When the computation is small, this overhead can be greater than the time saved by distributing the work. This is particularly visible for \(n = 10^6\), where the efficiencies for four and eight processes are approximately 0.049 and 0.026.

Efficiency generally decreases as the number of processes increases. For \(n = 10^8\), efficiency decreases from approximately 0.906 with two processes to 0.394 with four processes and 0.213 with eight processes. The cost also increases with process count: for the largest problem size, the measured cost is approximately 0.068 seconds with two processes, 0.157 seconds with four, and 0.290 seconds with eight. Thus, using more processes consumes more total process-time without providing a proportional reduction in elapsed time.

The speedup curve remains below ideal linear speedup for most configurations. Ideal speedup would increase in direct proportion to the number of processes, but the actual results show the effect of communication and coordination costs. Amdahl's serial-fraction estimates for \(n = 10^8\) are approximately 0.104 for two processes, 0.512 for four, and 0.528 for eight. The larger estimates at four and eight processes indicate greater observed limits on scaling. These estimates are derived from measured speedup and should be treated as approximations rather than exact properties of the code.

Some results require caution. Efficiency values above 1 and negative overhead values occur in several configurations. They do not demonstrate genuinely super-linear efficiency; they indicate that the serial and parallel times are very short and affected by measurement variation. The serial timer measures the summation loop, while the MPI timer begins after a barrier and includes the local summation and `MPI_Reduce`. The timing scopes are therefore not identical. Similarly, Amdahl serial-fraction estimates outside the expected 0-to-1 range are not physically meaningful and reflect timing noise or limitations of the simple model for these measurements. Overall, two processes are the best-performing tested configuration, while the additional overhead of four and eight processes limits the benefit of parallelization.

---

## 10. Generated Performance Figures

The `plot.py` script reads `results/metrics.csv` and generates five figures in the `figures/` directory. Each plot includes a title, labelled axes, and a legend. The speedup plot also includes the ideal linear speedup reference.

### 10.1 Execution Time vs. Number of Processes

![Execution Time vs. Number of Processes](figures/execution_time.png)

### 10.2 Speedup vs. Number of Processes

![Speedup vs. Number of Processes](figures/speedup.png)

### 10.3 Efficiency vs. Number of Processes

![Efficiency vs. Number of Processes](figures/efficiency.png)

### 10.4 Total Overhead vs. Number of Processes

![Total Overhead vs. Number of Processes](figures/overhead.png)

### 10.5 Combined Performance Dashboard

![Parallel Performance Analysis Dashboard](figures/dashboard.png)

---

## 11. GitHub Commit History

The repository contains separate commits for the MPI programs, benchmark implementation, and performance-analysis outputs. The commit history is included in the submitted ZIP archive through the `.git` directory.

| Date | Commit | Description |
|---|---|---|
| 2026-11-25 | `284b7de` | Add MPI point-to-point message chain program |
| 2026-11-25 | `3a04b90` | Add blocking and non-blocking MPI ring communication |
| 2026-11-25 | `87bff1a` | Add all-to-all MPI ring communication |
| 2026-11-27 | `906ce37` | Add Q2A parallel array sum using MPI Scatter and Reduce |
| 2026-11-27 | `2a37249` | Add Q2B distributed prime counter using MPI Broadcast and Gather |
| 2026-11-28 | `dab2057` | Add Q2C parallel matrix-vector multiplication using MPI |
| 2026-11-28 | `12e4a5c` | Add Q3 serial implementation for performance analysis |
| 2026-11-28 | `19591c5` | Add Q3 MPI parallel implementation for performance analysis |
| 2026-11-28 | `2dc80a3` | Add automated MPI benchmark runner |
| 2026-11-29 | `bcb8bc3` | Add Q3 benchmark results and performance visualizations |

---

## 12. Limitations and Notes

- Benchmark results depend on the CPU resources, memory allocation, virtualization, and system load of the machine used during testing.
- The serial baseline is identified by `p = 0` in `raw_timings.csv`; this is only a marker for serial execution, not an MPI run with zero processes.
- The Amdahl serial-fraction formula is undefined for `p = 1`, so the metrics output displays `N/A`.
- Very short execution times are sensitive to operating-system scheduling and timer variation. Using five repetitions and the median reduces the effect of individual outliers but does not remove all measurement noise.
- The serial implementation measures the summation loop. The MPI implementation starts timing after `MPI_Barrier` and measures the local summation and reduction. MPI process startup and initialization are outside the parallel timed section.
- The current bonus code checks only the problem sizes that were tested. It does not estimate an untested problem size by extrapolation.
- The current `main.py` is menu-driven. Run `python3 src/main.py` and select option `4` to execute all three questions.

---
