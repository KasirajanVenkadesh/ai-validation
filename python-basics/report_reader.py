import json                     # read the json data
from pathlib import Path             # Path handles/reads the file location 

path = Path(__file__).parent / "report.json"              # finds the report.json file in the same directory 

def count_results(results):
    counts = {"passed": 0, "failed": 0, "skipped": 0}
    for result in results:
        status = result["status"]
        if status in counts:
            counts[status] += 1
    return counts

try:
    with open(path, encoding="utf-8") as file:           # opens the file in read mode and reads the data and close automatically after reading  
            results = json.load(file)                # Read the JSON into list of dictionaries
except FileNotFoundError:
    print("Report file not found:", path)
    raise SystemExit(1)
except json.JSONDecodeError as error:
    print("Report file has invalid JSON:", error)
    raise SystemExit(1)     
    
for result in results:                      # go through each test
    if result["status"] == "failed":        # show only failed tests and their errors
        print(result["test"], "-", result["error"])

counts = count_results(results)             # the function does the counting
print("Passed:", counts["passed"])
print("Failed:", counts["failed"])
print("Skipped:", counts["skipped"])