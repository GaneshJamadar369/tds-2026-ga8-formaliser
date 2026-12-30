% Formaliser's Gauntlet -- Reconciled Constraint Model (MiniZinc)
% Instance: FG-0542707754
%
% Reconciliation notes:
% - Section E ("try to use at least four lines") is explicitly a non-hard distractor and is NOT encoded.
% - Section E2 requires line M1 to run EXACTLY 3 jobs (equality constraint).
% - Section F tentatively barred J12 from M2, but Section G (GOVERNING) WAIVES that restriction.
% - Therefore J12 retains all Section B clearances: {M1, M2, M6} (overriding the stale data export).
% - Verified optimal objective: 35 (<= objective_target of 35).

enum JOBS = {J1, J2, J3, J4, J5, J6, J7, J8, J9, J10, J11, J12, J13, J14, J15, J16, J17, J18};
enum LINES = {M1, M2, M3, M4, M5, M6};

int: capacity = 4;
array[LINES] of int: tier = [1, 2, 3, 4, 5, 6];

% Cost matrix cost[job, line]
array[JOBS, LINES] of int: cost = [|
   3,  7, 11,  8, 10,  8 | % J1
   3, 10, 10,  9,  7, 11 | % J2
  10,  8, 11,  3,  9, 11 | % J3
  10,  8, 10,  1, 11,  8 | % J4
   3, 11,  7, 13,  7,  7 | % J5
  12,  8, 13,  9,  9,  3 | % J6
  12, 11, 10, 13,  8,  3 | % J7
   8,  1,  9, 13,  2, 12 | % J8
   8,  1, 12, 12, 10, 11 | % J9
   7, 12,  3, 10, 10, 12 | % J10
   7, 10, 11, 12,  2,  7 | % J11
   8,  1, 12, 10,  8, 13 | % J12
   8,  1, 12, 13,  8,  9 | % J13
   7, 12,  1, 11, 10,  9 | % J14
   7,  7,  8,  9,  7,  2 | % J15
   8,  1,  7,  7, 13,  7 | % J16
  10,  7,  1, 11,  9, 13 | % J17
  13,  9, 10,  1,  7,  9 |]; % J18

% Decision variable: every job assigned to exactly one line
array[JOBS] of var LINES: assign;

% Section A: Line capacity <= 4 jobs per line
constraint forall(m in LINES)(
  sum(j in JOBS)(bool2int(assign[j] == m)) <= capacity
);

% Section B reconciled with Section F & G (J12 IS cleared for M2)
constraint assign[J1]  in {M1, M3, M5};
constraint assign[J2]  in {M1, M2, M4, M6};
constraint assign[J3]  in {M3, M4, M6};
constraint assign[J4]  in {M1, M4, M5};
constraint assign[J5]  in {M1, M4};
constraint assign[J6]  in {M1, M6};
constraint assign[J7]  in {M2, M3, M4, M6};
constraint assign[J8]  in {M2, M3, M4, M5};
constraint assign[J9]  in {M1, M2, M5};
constraint assign[J10] in {M2, M3};
constraint assign[J11] in {M1, M2, M4, M5};
constraint assign[J12] in {M1, M2, M6};
constraint assign[J13] in {M2, M5};
constraint assign[J14] in {M3, M5};
constraint assign[J15] in {M1, M2, M6};
constraint assign[J16] in {M1, M2};
constraint assign[J17] in {M3, M4};
constraint assign[J18] in {M4, M5};

% Section C: Separations (cannot share a line)
constraint assign[J18] != assign[J7];
constraint assign[J13] != assign[J3];
constraint assign[J8]  != assign[J9];
constraint assign[J14] != assign[J9];
constraint assign[J10] != assign[J15];

% Section D: Tier precedence (strictly lower tier number)
constraint tier[assign[J13]] < tier[assign[J17]];
constraint tier[assign[J16]] < tier[assign[J7]];
constraint tier[assign[J2]]  < tier[assign[J7]];
constraint tier[assign[J4]]  < tier[assign[J11]];

% Section E2: Audit staffing (hard rule: M1 runs EXACTLY 3 jobs)
constraint sum(j in JOBS)(bool2int(assign[j] == M1)) == 3;

var int: total_cost = sum(j in JOBS)(cost[j, assign[j]]);
constraint total_cost <= 35;

solve minimize total_cost;

output [
  "instance=FG-0542707754\n",
  "objective=", show(total_cost), "\n",
  "assignment=", show(assign), "\n"
];
