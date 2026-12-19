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

## rag-basics: chunking and retrieval

Embeds a made-up test environment guide with nomic-embed-text and tests which chunk is retrieved for 12 questions (9 answerable, 3 with no answer in the document).

| Chunking method | Chunks | Retrieval accuracy |
|---|---|---|
| Fixed 300 characters, overlap 50 | 4 | 8/9 (89%) |
| By paragraph | 6 | 9/9 (100%) |

Findings:
- Fixed-size chunking cut a keyword across a boundary and missed one question; the difference is one question, so the sample is too small to generalise.
- Similarity scores for unanswerable questions (0.50 to 0.67) overlap with answerable ones (0.66 to 0.79), so a score cutoff cannot reliably detect "no answer".
- Near-miss questions (production vs staging passwords) are a hallucination risk for the generation step.

### Generation test (llama3.2, temperature 0, top 2 chunks)

12 questions: 9 answerable, 3 with no answer in the document.
- All 3 unanswerable questions were refused correctly, including a near-miss (production vs staging passwords).
- 9 answerable: 6 fully correct, 3 with problems that keyword checks would miss: 1 oversimplified a rule (test data on Tuesday), 1 widened a restriction (Friday afternoons became Friday), 1 dropped the word "normally".
- Lesson: fluent answers can overgeneralise; checks need written expected answers, not just keywords.

## tool-calling and mcp-basics

- `mcp-basics/bugs_server.py`: an MCP server with two read-only tools (`get_bug`, `list_bugs`) that read bug data from `tool-calling/bugs.json`.
- `mcp-basics/mcp_client.py`: calls the tools directly and checks the results, including errors for a missing bug and missing input.
- `mcp-basics/ask_bugs.py`: connects a local model (llama3.2 via Ollama) to the MCP tools and checks which tool it chooses from plain questions.

### Findings (6 questions, 1 run, temperature 0)

- Tool choice was correct on 3 of 6 questions.
- For a specific bug ID, the model once chose the list tool instead of the lookup tool.
- Once it was given the right data and still said it did not know the answer.
- It mentioned a "list I provided earlier" that never existed.
- It called a tool for an unrelated question (capital of France). This was harmless only because both tools are read-only.
- For a missing bug it guessed instead of clearly reporting "not found".
- Limits: very small question set, one run, one small model.

## Docker and CI

- `Dockerfile`: packages the `python-basics` tests in a Python 3.11 container, so they run the same way on any machine.
- `.github/workflows/tests.yml`: GitHub Actions builds the image and runs the tests on every push and pull request.
- Currently covers 11 tests (report reader and API checks). The LLM, RAG and MCP checks need a local Ollama model, so they run on my machine only and are not in the pipeline.
- Known limit: `test_api.py` calls a public website, so a network problem there can fail the pipeline even when the code is fine.