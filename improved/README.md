# Row 311: our code for the singularity date of Davidson, Halperin, Houlden and Korinek (October 2026)

What this folder adds: code written from the paper that solves the model of section 5.3 ("A simple integrated
AI-economy model", equations (49) to (56)) with the paper's own parameter values and stopping rule, and reports the
singularity date of the main experiment (software research fully automated, 5% automation in every other sector).
It was first checked against the authors' online Automation Shock Simulator at the simulator's own values. The
paper uses no data: every input is a parameter printed in the paper.

## Scripts (code/)

- dhhk_model.py: the model, the paper's values (PAPER), the simulator's values (SIMULATOR), the explosion condition
  (59), date_ivp (adaptive solver with a stop when a growth rate reaches a threshold) and date_rk4_simulator_rule
  (the simulator's fixed-step method and stopping rule applied to our model, for the gate only).
- engine_wrapper.js: evaluates the engine section of the authors' index.html unchanged in node (no browser, no DOM)
  and calls their own makeParams, calibrateBGP and simulateShock for the main shock: as published, with compute
  depreciation 0.20, with rA 0.32 (through their own custom-returns argument), with both. Writes out/engine_runs.tsv.
  The authors' file is only read.
- run_primary.py: the primary run, the specification fixed in the plan (improve/plans/311.md in the census
  repository) before any run with the paper values. Writes out/primary.txt.
- run_checks.py: decomposition (values by stopping rule), sensitivity, checks against printed numbers, the path check
  against the curves of Figure 6. Writes out/decomposition.tsv, out/sensitivity.tsv, out/checks.txt.
- fig6_curves.py: reads the end points of the four curves of Figure 6 from the vector drawing of the October PDF.
- crossings.py: when each growth rate of our model reaches 2, 10, 100, 1000 and 10^3.2 per year.

## Switches

In dhhk_model.date_ivp: series ('Y' output, the primary reading; 'any' the largest of the four growth rates), level
(threshold per year, 100 = 10,000% per year), method, rtol, atol, T. Parameters are plain dicts (PAPER, SIMULATOR);
pass dict(PAPER, key=value) to change one.

## How to run

```sh
W=.   # this folder (improved/)
IDX=<path to index.html of github.com/thoulden/DHHK_BGP_Calculator, commit 6da6c5ad>
node $W/code/engine_wrapper.js $IDX $W/out/engine_runs.tsv          # node 20; expects index.html sha256 851165c3...1ed3
python3 $W/code/run_primary.py $W                # Python 3.11, numpy 1.26, scipy 1.13
python3 $W/code/run_checks.py $W
{ echo "# Figure 6 curves read from the vector drawing (code/fig6_curves.py on the October 2026 PDF, sha256 38ed1718...b58b)"
  python3 -I $W/code/fig6_curves.py <the October 2026 PDF of the paper>   # PyMuPDF
  echo; echo "# Our model, crossing times (code/crossings.py)"
  python3 $W/code/crossings.py; } > $W/out/fig6_curves.txt
```
Each run takes a few seconds.

## Inputs and how to get them

- The paper's values: printed in the October 2026 version, https://thomas-houlden.com/assets/DHHK_oct26.pdf (also
  https://basilhalperin.com/papers/singularities.pdf; sha256 38ed1718...b58b). Every value with its line is in
  out/choices.tsv.
- The authors' simulator (gate and decomposition only): https://github.com/thoulden/DHHK_BGP_Calculator, commit
  6da6c5ad, file index.html; public, no licence stated. Copy on the project's external disk (path above).
- inputs/SOURCES.txt: every file fetched for the gate (authors' pages, the slides, an older January 2026 version,
  four earlier commits of the simulator), with address, date and sha256. No data are needed. These files are
  third-party copies kept on the project's external disk (materials-fetched/gate-2026-12-10/ of the row's folder),
  not in this folder, and are not for publication.

## Results

See out/checks.txt (each pair of numbers and the verdict), out/primary.txt, out/decomposition.tsv,
out/sensitivity.tsv, out/choices.tsv, test/RESULT.txt (the two gates).
