# Improvement report: When Does Automating AI Research Produce Explosive Growth?

| | |
|---|---|
| Study | When Does Automating AI Research Produce Explosive Growth? |
| Authors | Tom Davidson, Basil Halperin, Thomas Houlden and Anton Korinek, 2026 |
| Version used | Version of October 2026 (the authors' PDF) |
| Census score before | 5 of 7: the authors' simulator runs but does not match: 5.54 years against 5.87 in Figure 6 |
| Census score after | 6 of 7: code written by the census project from the paper, inputs as printed, matches Figure 6 (5.86 against 5.87); marks "our code" and "inputs as printed" |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 6.28 dollars at list prices (search, plan, code and checks) |

## 1. Summary
The paper's main output is the date at which growth explodes after AI research is fully automated: 5.87 years in
Figure 6. The authors' online simulator, run at its own settings, gives 5.54 years, because its parameter values and
its stopping rule differ from the paper's. This repository solves the paper's model in Python with the values the
paper prints and the stopping rule the paper states, and gets 5.86 years, within 0.2 percent of the figure. The
study moves from 5 to 6 of 7.

## 2. What the authors published
The paper and an online simulator in a public GitHub repository. See `original/README.md`.

## 3. What was improved
`improved/code/dhhk_model.py` writes the model's equations and solves them with a standard solver; `run_primary.py` runs
the paper's main shock with the paper's values; `run_checks.py` runs the checks below; `engine_wrapper.js` runs the
authors' simulator unchanged, for comparison.

## 4. How it was checked
- First against the authors' simulator: run unchanged, it gives 5.53999999999997 years; our code, set to the
  simulator's values, its step method and its stopping rule, gives the same number.
- Then with the paper's values: 5.8588 years against 5.87 in Figure 6 (5.8655 read from the drawing), 0.19 percent
  apart. The paper's values alone (depreciation 0.20, research share 0.32) move the simulator's date only from 5.54 to
  5.62; the gap closes with the paper's stopping rule.
- Other numbers the paper prints: the capital investment rate 0.405 (paper 0.41), the compute investment ratio 0.601
  (0.6), the explosion condition 1.327 (1.33), and the dates for uniform automation (16.29 against 16, 8.67 against
  "within 9", 1.17 against "about one year"; no explosion at 0.10 and 0.13, as the paper says).
- The four curves of Figure 6 leave the frame within 0.002 years of where ours reach the same level.
- Three other solvers, tighter tolerances and two other labour-share sets give the same date to four decimals.
- The census project ran the code again from this repository's copy with the same outputs.

## 5. What it does not do
It does not change the authors' simulator. It does not settle which growth rate the paper's stopping rule means (next
section).

## 6. Choices the paper does not state
All in `improved/out/choices.tsv`. The one that matters: the paper stops the run when "growth in the system exceeds
10,000% per year" without saying which growth rate. Read as output growth (the reading fixed before any run), the date
is 5.86, a match. Read as the largest of the four growth rates, it is 5.634, 0.001 years outside the 4 percent band.
The project lead chose the output-growth reading. As the threshold rises, both readings converge on 5.867. Growth is
measured as a continuous rate (read as an annual percent change, the date is 5.69, also a match). A small finding on
the paper: Figure 7's legend prints an explosion condition of 1.00 for automation of 0.13, where the condition is
0.979; the knife edge is at 0.1327.

## 7. How to get the data
None is needed. The paper is at the address in `improved/inputs/SOURCES.txt`; the simulator is in the authors' GitHub
repository.

## 8. How to run it
Two commands in the README.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the model and the runs. `improved/out/`: the main
run, the checks, the decomposition, the sensitivity runs, the simulator runs and the figure reading.
