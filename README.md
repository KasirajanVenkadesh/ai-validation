# ai-validation

Learning projects as I move from SDET to AI quality engineering.

## python-basics
Reads a JSON test report, lists failed tests and counts passed, failed and skipped results.

## llm-basics: bug triage evaluation

Python script sends bug reports to a local LLM (llama3.2 through Ollama) and returns a severity, summary and reproduction steps as JSON. An evaluation script runs 20 hand-labelled reports 3 times each and scores the results.

Files:
- `bug_triage.py`: single bug report triage
- `bug_reports.json`: 20 made-up reports with the expected severity
- `run_eval.py`: runs the evaluation and prints accuracy and consistency

### Results (20 reports, 3 runs each)

| Run | Temperature | Accuracy | Consistency |
|---|---|---|---|
| Baseline | 0.8 | 52% | 55% |
| Baseline | 0 | 60% | 100% |
| Stricter severity rules in the prompt | 0 | 55% | 100% |

### Findings
- At temperature 0 every report gave the same answer on all runs, yet 40% of answers were wrong, so consistent is not the same as correct.
- The model tends to rate bugs as critical when I rated them high or medium.
- A stricter prompt did not improve accuracy; the 5-point change is one report, which is within noise on 20 cases.
- Some mismatches may be borderline cases in my own labels rather than model errors.

### Next
Add examples to the prompt, review borderline labels, and test on new reports not used for tuning.
