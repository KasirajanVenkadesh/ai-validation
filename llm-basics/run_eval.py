import json
from pathlib import Path
from typing import Literal

from ollama import chat
from pydantic import BaseModel, ValidationError

RUNS = 3            # how many times each report is run
TEMPERATURE = 0    # 0 = least random;

SYSTEM_PROMPT = (
    "You triage software bug reports. "
    "severity: "
    "critical only if most users cannot pay or log in, or there is data loss, "
    "a security breach or customers are charged wrongly; "
    "high if a major feature is broken for many users but paying and logging in still work; "
    "medium if a feature is broken or degraded for some users or has a workaround; "
    "low if cosmetic, such as a typo or alignment. "
    "summary: one sentence. "
    "steps: 3 to 5 steps to reproduce the bug, not troubleshooting advice."
    
    # "You triage software bug reports. "
    # "severity: critical if users cannot complete a core task such as paying, "
    # "high if a major feature is broken, medium if there is a workaround, low if cosmetic. "
    # "summary: one sentence. "
    # "steps: 3 to 5 steps to reproduce the bug, not troubleshooting advice."
)


class Bug(BaseModel):
    severity: Literal["low", "medium", "high", "critical"]
    summary: str
    steps: list[str]


def triage(report):
    response = chat(
        model="llama3.2",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": report},
        ],
        format=Bug.model_json_schema(),
        options={"temperature": TEMPERATURE},
    )
    return Bug.model_validate_json(response.message.content)


def main():
    path = Path(__file__).parent / "bug_reports.json"
    cases = json.loads(path.read_text(encoding="utf-8"))

    correct = 0
    consistent = 0
    invalid = 0

    for case in cases:
        answers = []
        for _ in range(RUNS):
            try:
                answers.append(triage(case["report"]).severity)
            except ValidationError:
                answers.append("INVALID")
                invalid += 1
        correct += answers.count(case["expected"])
        if len(set(answers)) == 1:
            consistent += 1
        print(case["id"], "expected:", case["expected"], "got:", answers)

    total_runs = len(cases) * RUNS
    print()
    print(f"Accuracy:    {correct}/{total_runs} = {correct / total_runs:.0%}")
    print(f"Consistency: {consistent}/{len(cases)} reports gave the same answer every run")
    print(f"Invalid outputs: {invalid}")


if __name__ == "__main__":
    main()