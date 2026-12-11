# Improvement of "When Does Automating AI Research Produce Explosive Growth?" (Davidson, Halperin, Houlden and Korinek)

Version of October 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and our results. The model needs no data: its inputs are the
parameter values the paper prints.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors' online simulator (a public GitHub repository, not copied here) and how it differs from the paper | the authors' code is linked, not copied |
| `improved/` | Python code that solves the paper's model with the paper's own parameter values and stopping rule, a wrapper that runs the authors' simulator unchanged for the checks, our outputs, and the list of choices | the census project |

## Running

Python 3 with numpy and scipy (PyMuPDF to read the figure; node to run the authors' simulator). From `improved/`:

    python3 code/run_primary.py .
    python3 code/run_checks.py .

The full run block, with the simulator check and the figure reading, is in `improved/README.md`. The census project ran
both commands again from this repository's copy: the four output files came out byte for byte the same.
