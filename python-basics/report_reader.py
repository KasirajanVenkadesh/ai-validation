import json
from pathlib import Path

path = Path(__file__).parent / "report.json"

with open(path, encoding="utf-8") as file:
    results = json.load(file)
passed =0
failed =0
skip =0

for result in results:
    if result["status"] == "failed":
        failed += 1
        print(result["test"], "-", result["error"])
    elif result["status"] == "skipped":
        skip += 1
    else:
        passed += 1

print("Passed:", passed)
print("Failed:", failed)
print("Skipped:", skip)