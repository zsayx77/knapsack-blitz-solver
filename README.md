# Knapsack Blitz — exact 0/1 knapsack solver

Entry for make.fun "0/1 Knapsack Blitz: Fastest Solver Wins"
(`u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`).

`main.py` (Python 3.13, stdlib only) reads the batch from `/input/<id>.in`
and writes one maximum-value answer per case to `/output/<id>.out`.

Per case it picks the cheapest exact method the case's bound allows:
all-usable-items-fit (sum), DP over capacities, DP over values, or
meet-in-the-middle (n <= 30), with a Pareto-frontier fallback.
