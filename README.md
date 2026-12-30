# Syntactic ambiguity and error recovery in C++ and Java parsers - reproduction kit

Code, test programs and raw data for the paper
"Syntactic Ambiguity and Error Recovery in C++ and Java Parsers: An Experimental Study of the Most Vexing Parse and Cascading Diagnostics" (JISKa 2026).

## Environment used for the reported results
- Windows; Clang 23.1.3 (MSVC standard library headers, Visual Studio Build Tools, MSVC 14.50),
  G++ 16.2.0 (MinGW-W64 UCRT, built by Brecht Sanders), javac 26.0.1
- Python 3 with numpy, scipy, matplotlib

## Contents
- `cpp/`, `java/` - three pairs of equivalent test programs (P1 inventory, P2 statistics and matrix product, P3 generic stack)
- `exp1/` - Experiment 1 (ambiguity): sources, `exp1_check.py`, and `exp1_output.txt` (output of the reported run)
- `exp2/` - Experiment 2 (syntax-fault mutation): `run_mutants.py`, `analyze.py`,
  `results.json` (raw diagnostics of the reported run), `analysis_output.txt` (printed statistics), `fig_mean_diag.png`,
  `verify_sample.py` (spot-check of the stored data), `brace_example.py` (the deleted-brace example)

## How to reproduce
1. Make sure `clang++`, `g++`, `javac` and `java` run from the same terminal.
2. Experiment 1: `cd exp1 && python exp1_check.py` -> writes `exp1_output.txt`.
3. Experiment 2: `cd exp2 && python run_mutants.py 4` (the argument is the number of parallel processes),
   then `python analyze.py`. The script first runs sanity checks and stops with an ERROR message if the
   toolchain or the compiler output format is not recognised.

4. Independent spot-check of the stored data (run on the same machine that produced `results.json`):
   `cd exp2 && python verify_sample.py 60` recompiles 60 random mutants and compares every diagnostic with `results.json`;
   `python verify_sample.py --show 2` prints the exact mutated lines and the stored diagnostics so they can be compared with a manual compile.

5. Side-by-side example used in the paper (deleted `{` of `totalValue()` in P1, Clang vs G++ vs javac):
   `cd exp2 && python brace_example.py` recompiles the two mutants with the compilers installed on the machine;
   `python brace_example.py --from-results` prints the diagnostics stored in `results.json`. Both write `brace_example_output.txt`.

Exact counts can differ with other compiler versions, platforms and standard libraries.
