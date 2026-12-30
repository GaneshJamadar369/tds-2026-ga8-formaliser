"""Formaliser's Gauntlet -- Reconciled ILP Solver (SciPy / HiGHS)
Instance: FG-0542707754

Reconciliation summary:
- Section E ("try to use at least four lines") is explicitly guidance only (distractor).
- Section E2 is a hard equality rule: line M1 must run EXACTLY 3 jobs.
- Section F tentatively barred J12 from M2, but Section G (GOVERNING) WAIVES it.
- Thus J12 is eligible for {M1, M2, M6}, overriding the stale snapshot data export.
"""
import json
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds

INSTANCE = "FG-0542707754"
JOBS = [f"J{i}" for i in range(1, 19)]
LINES = [f"M{i}" for i in range(1, 7)]
TIER = {m: i + 1 for i, m in enumerate(LINES)}
CAPACITY = 4
EXACT_M1 = 3
TARGET = 35

COST = {
    "J1":  {"M1": 3,  "M2": 7,  "M3": 11, "M4": 8,  "M5": 10, "M6": 8},
    "J2":  {"M1": 3,  "M2": 10, "M3": 10, "M4": 9,  "M5": 7,  "M6": 11},
    "J3":  {"M1": 10, "M2": 8,  "M3": 11, "M4": 3,  "M5": 9,  "M6": 11},
    "J4":  {"M1": 10, "M2": 8,  "M3": 10, "M4": 1,  "M5": 11, "M6": 8},
    "J5":  {"M1": 3,  "M2": 11, "M3": 7,  "M4": 13, "M5": 7,  "M6": 7},
    "J6":  {"M1": 12, "M2": 8,  "M3": 13, "M4": 9,  "M5": 9,  "M6": 3},
    "J7":  {"M1": 12, "M2": 11, "M3": 10, "M4": 13, "M5": 8,  "M6": 3},
    "J8":  {"M1": 8,  "M2": 1,  "M3": 9,  "M4": 13, "M5": 2,  "M6": 12},
    "J9":  {"M1": 8,  "M2": 1,  "M3": 12, "M4": 12, "M5": 10, "M6": 11},
    "J10": {"M1": 7,  "M2": 12, "M3": 3,  "M4": 10, "M5": 10, "M6": 12},
    "J11": {"M1": 7,  "M2": 10, "M3": 11, "M4": 12, "M5": 2,  "M6": 7},
    "J12": {"M1": 8,  "M2": 1,  "M3": 12, "M4": 10, "M5": 8,  "M6": 13},
    "J13": {"M1": 8,  "M2": 1,  "M3": 12, "M4": 13, "M5": 8,  "M6": 9},
    "J14": {"M1": 7,  "M2": 12, "M3": 1,  "M4": 11, "M5": 10, "M6": 9},
    "J15": {"M1": 7,  "M2": 7,  "M3": 8,  "M4": 9,  "M5": 7,  "M6": 2},
    "J16": {"M1": 8,  "M2": 1,  "M3": 7,  "M4": 7,  "M5": 13, "M6": 7},
    "J17": {"M1": 10, "M2": 7,  "M3": 1,  "M4": 11, "M5": 9,  "M6": 13},
    "J18": {"M1": 13, "M2": 9,  "M3": 10, "M4": 1,  "M5": 7,  "M6": 9},
}

# Reconciled Section B + Section F + Section G (J12 includes M2)
ELIGIBILITY = {
    "J1":  ["M1", "M3", "M5"],
    "J2":  ["M1", "M2", "M4", "M6"],
    "J3":  ["M3", "M4", "M6"],
    "J4":  ["M1", "M4", "M5"],
    "J5":  ["M1", "M4"],
    "J6":  ["M1", "M6"],
    "J7":  ["M2", "M3", "M4", "M6"],
    "J8":  ["M2", "M3", "M4", "M5"],
    "J9":  ["M1", "M2", "M5"],
    "J10": ["M2", "M3"],
    "J11": ["M1", "M2", "M4", "M5"],
    "J12": ["M1", "M2", "M6"],
    "J13": ["M2", "M5"],
    "J14": ["M3", "M5"],
    "J15": ["M1", "M2", "M6"],
    "J16": ["M1", "M2"],
    "J17": ["M3", "M4"],
    "J18": ["M4", "M5"],
}

CONFLICTS = [("J18", "J7"), ("J13", "J3"), ("J8", "J9"), ("J14", "J9"), ("J10", "J15")]
PRECEDENCE = [("J13", "J17"), ("J16", "J7"), ("J2", "J7"), ("J4", "J11")]

def solve():
    n_j, n_m = len(JOBS), len(LINES)
    ji = {j: i for i, j in enumerate(JOBS)}
    mi = {m: i for i, m in enumerate(LINES)}
    idx = lambda j, m: ji[j] * n_m + mi[m]

    c = np.array([COST[j][m] for j in JOBS for m in LINES], dtype=float)
    lb = np.zeros(n_j * n_m)
    ub = np.zeros(n_j * n_m)
    for j in JOBS:
        for m in ELIGIBILITY[j]:
            ub[idx(j, m)] = 1.0

    rows, lhs, rhs = [], [], []
    # Exactly one line per job
    for j in JOBS:
        r = np.zeros(n_j * n_m)
        for m in LINES:
            r[idx(j, m)] = 1.0
        rows.append(r); lhs.append(1.0); rhs.append(1.0)
    # Capacity <= 4
    for m in LINES:
        r = np.zeros(n_j * n_m)
        for j in JOBS:
            r[idx(j, m)] = 1.0
        rows.append(r); lhs.append(0.0); rhs.append(float(CAPACITY))
    # Exact cardinality M1 == 3
    r = np.zeros(n_j * n_m)
    for j in JOBS:
        r[idx(j, "M1")] = 1.0
    rows.append(r); lhs.append(float(EXACT_M1)); rhs.append(float(EXACT_M1))
    # Separations
    for a, b in CONFLICTS:
        for m in LINES:
            r = np.zeros(n_j * n_m)
            r[idx(a, m)] = 1.0
            r[idx(b, m)] = 1.0
            rows.append(r); lhs.append(0.0); rhs.append(1.0)
    # Precedence: tier(a) < tier(b)
    for a, b in PRECEDENCE:
        r = np.zeros(n_j * n_m)
        for m in LINES:
            r[idx(a, m)] += TIER[m]
            r[idx(b, m)] -= TIER[m]
        rows.append(r); lhs.append(-np.inf); rhs.append(-1.0)

    res = milp(c=c, integrality=np.ones(n_j * n_m), bounds=Bounds(lb, ub), constraints=LinearConstraint(np.array(rows), lhs, rhs))
    assert res.success
    assignment = {j: next(m for m in LINES if round(res.x[idx(j, m)]) == 1) for j in JOBS}
    objective = sum(COST[j][assignment[j]] for j in JOBS)
    assert objective <= TARGET
    print(json.dumps({"instance": INSTANCE, "objective": objective, "assignment": assignment}, indent=2))

if __name__ == "__main__":
    solve()
