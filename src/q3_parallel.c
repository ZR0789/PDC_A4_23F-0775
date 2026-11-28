#include <stdio.h>
#include <stdlib.h>
#include <mpi.h>
int main(int argc, char *argv[])
{
    int rank, p;
    long long n;
    long long start, end;
    long long local_sum = 0;
    long long total_sum = 0;
    double start_time, end_time;

    // Initialize the MPI environment.
    MPI_Init(&argc, &argv);
    // Get the rank (ID) of the current process.
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    // Get the total number of processes participating.
    MPI_Comm_size(MPI_COMM_WORLD, &p);
    // Ensure that n is provided as a command-line argument.
    if (argc != 2)
    {
        if (rank == 0)
            printf("Usage: mpirun -np 4 ./q3_parallel n\n");
        MPI_Abort(MPI_COMM_WORLD, 1);
    }
    // Convert the input argument into a long long integer.
    n = atoll(argv[1]);
    // Ensure that the problem size is positive.
    if (n < 1)
    {
        if (rank == 0)
            printf("n must be positive.\n");
        MPI_Abort(MPI_COMM_WORLD, 1);
    }
    // Calculate how many numbers each process should handle.
    long long chunk = n / p;
    // Calculate the remaining numbers that cannot be divided equally.
    long long remainder = n % p;
    // Calculate the starting number assigned to this process.
    start = rank * chunk + 1;
    // Give one extra number to each of the first 'remainder' processes.
    if (rank < remainder)
        start += rank;
    else
        start += remainder;
    // Calculate the ending number of this process's assigned range.
    end = start + chunk - 1;
    // Extend the range by one if this process receives an extra number.
    if (rank < remainder)
        end++;
    // Synchronize all processes before starting the timer.
    MPI_Barrier(MPI_COMM_WORLD);
    // Start measuring the parallel computation time.
    start_time = MPI_Wtime();
    // Calculate the sum of the numbers assigned to this process.
    for (long long i = start; i <= end; i++)
    {
        local_sum += i;
    }
    // Combine all local sums using addition and store the result at root.
    MPI_Reduce(&local_sum, &total_sum, 1, MPI_LONG_LONG_INT, MPI_SUM, 0, MPI_COMM_WORLD);
    // Stop timing after the reduction has completed.
    end_time = MPI_Wtime();
    // Only the root process prints the final result and execution time.
    if (rank == 0)
    {
        printf("RESULT: %lld\n", total_sum);
        printf("TIME: %.9f\n", end_time - start_time);
    }
    // Terminate the MPI environment.
    MPI_Finalize();
    return 0;
}
