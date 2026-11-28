#include <stdio.h>
#include <stdlib.h>
#include <time.h>
int main(int argc, char *argv[])
{
    long long n;
    long long sum = 0;
    struct timespec start, end;
    double time_sec;
    // Check whether the user provided n as a command-line argument.
    if (argc != 2)
    {
        printf("Usage: ./q3_serial n\n");
        return 1;
    }
    // Convert the command-line argument into a long long integer.
    n = atoll(argv[1]);
    // Start measuring time immediately before the summation loop.
    clock_gettime(CLOCK_MONOTONIC, &start);
    // Calculate the sum of all integers from 1 to n.
    for (long long i = 1; i <= n; i++)
    {
        sum += i;
    }
    // Stop measuring time after the summation is complete.
    clock_gettime(CLOCK_MONOTONIC, &end);
    // Calculate the elapsed time in seconds, including nanoseconds.
    time_sec = (end.tv_sec - start.tv_sec) + (end.tv_nsec - start.tv_nsec) / 1000000000.0;
    // Display the calculated sum and serial execution time.
    printf("RESULT: %lld\n", sum);
    printf("TIME: %.9f\n", time_sec);
    return 0;
}
