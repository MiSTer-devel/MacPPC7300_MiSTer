# Benchmarks by build

Scores of the core's builds, to compare fitter seeds. The CPU does the same work per clock whatever the seed, so two
seeds at one speed should score the same within a per cent or so. A seed that scores clearly lower, or crashes, is
suspect. What a seed does change is whether the build starts and stays up.

How the runs are made: a SuperStation One (128 MB SDRAM module), Mac OS 7.6.1 (`os761.hda`), virtual memory off,
832 x 624. Speedometer 4.02 from `floppy/speedo.img`, one iteration. MacBench 4.0 from its CD, "Main Tests". Higher is
better, except the times in seconds.

## Speedometer 4.02

| | Seed 23 | Real 7300/120 |
|---|---|---|
| Date | 2026-12-20 | 2026-10-10 |
| CPU clock | 100 MHz | 120 MHz |
| Memory | 60 MB | 256 MB |
| **CPU** (Quadra 605 = 1) | **5.487** | 7.800 |
| Graphics | skipped | skipped |
| **Disk** | **1.363** | 3.544 |
| **Math** | **369.591** | 320.232 |

Benchmark Mix (Quadra 605 = 1), each result and its rating:

| | Seed 23 | | Real 7300/120 | |
|---|---|---|---|---|
| KWhetstones/s | 45,595.476 | 155.041 | 51,514.527 | 175.168 |
| Dhrystones/s | 97,726.108 | 5.658 | 162,591.579 | 9.413 |
| Towers (s) | 0.093 | 6.869 | 0.057 | 11.192 |
| Quick Sort (s) | 0.082 | 8.677 | 0.050 | 14.182 |
| Bubble Sort (s) | 0.156 | 4.869 | 0.079 | 9.640 |
| Queens (s) | 0.083 | 4.856 | 0.048 | 8.448 |
| Puzzle (s) | 0.155 | 7.059 | 0.067 | 16.248 |
| Permutations (s) | 0.116 | 6.999 | 0.076 | 10.776 |
| Int. Matrix (s) | 0.089 | 9.073 | 0.057 | 14.173 |
| Sieve (s) | 0.275 | 4.983 | 0.121 | 11.343 |
| **Average** | | **21.408** | | 28.058 |

The average is mostly KWhetstones: compare the single tests.

FPU Benchmarks (Quadra 650 = 1):

| | Seed 23 | | Real 7300/120 | |
|---|---|---|---|---|
| KWhetstones/s | 45,483.489 | 8.735 | 52,518.250 | 10.086 |
| Matrix Mult. (s) | 0.083 | 8.515 | 0.038 | 18.838 |
| Fast Fourier (s) | 0.046 | 6.190 | 0.020 | 14.065 |
| **Average** | | **7.813** | | 14.329 |

Color QuickDraw: not run on seed 23. The real 7300: 8-bit 3.379 s (3.136), 16-bit 4.334 s (3.134), average 3.135.

## MacBench 4.0 (Power Macintosh 6100/60 = 100)

| | Seed 23 | October 2026 build, 100 MHz | Real 7300/120 |
|---|---|---|---|
| **Processor** | **167** | 167 | 271 |
| **Floating Point** | **149** | 142 | 214 |
| Disk | 172 | - | - |
| Graphics | 167 | - | - |
| CD-ROM | 616 | - | - |

## The 100 MHz seeds (commit 586c29e, built 2026-12-19 and 20)

Slack is the CPU clock's worst setup slack. "Starts" is loads that reached the Mac's grey screen, on the same
SuperStation One. Seed 23 is the release file `MacPPC7300_OC_20261220.rbf`; the README's "For developers" lists the seed
of every release file. The 70 MHz release, `MacPPC7300_20261220.rbf`, is seed 1 (-2.521 ns; seed 3 gave -3.935), not
benchmarked.

| Seed | Slack (ns) | Starts | Benchmarked |
|---|---|---|---|
| **23** | **-6.065** | every load (6 without a disk, 4 Mac OS boots) | yes, above |
| 11 | -6.501 | 5 of 5 | no |
| 13 | -6.552 | 4 of 4 | no |
| 24 | -6.641 | 4 of 4 | no |
| 19 | -6.736 | 4 of 4 | no |
| 22 | -7.835 | 2 of 4: do not use | no |
| 2 to 10, 12, 15, 16, 17, 20, 21, 25 | -6.493 to -7.518 | none: black screen | - |
| 1, 14, 18 | - | do not fit the chip | - |

Slack does not say which will start: seed 25 (-6.493) does not, seed 19 (-6.736) does. The release of 2026-11-13
(seed 4 of its own source, -7.383) starts on this board.

## Adding a build

Add a column to each table (or a row to the seeds), with the date, the CPU clock and the memory. Run the same tests on
the same disk, and keep a screenshot beside the build.
