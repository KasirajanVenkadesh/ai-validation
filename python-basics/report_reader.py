import json                     # read the json data
from pathlib import Path             # Path handles/reads the file location 

path = Path(__file__).parent / "report.json"              # finds the report.json file in the same directory 

try:
    with open(path, encoding="utf-8") as file:           # opens the file in read mode and reads the data and close automatically after reading  
            results = json.load(file)                # Read the JSON into list of dictionaries
except FileNotFoundError:
    print("Report file not found:", path)
    raise SystemExit(1)
except json.JSONDecodeError as error:
    print("Report file has invalid JSON:", error)
    raise SystemExit(1)     
    
passed =0
failed =0
skip =0

for result in results:                   # Repeats the intended block of code for each item 
    if result["status"] == "failed":                   # shows the failed test cases and the error message
        failed += 1
        print(result["test"], "-", result["error"])
    elif result["status"] == "skipped":                  # if it didn't fail, checks if it was skipped 
        skip += 1                                 # Add 1 to the skip counter
    else:                           # Handles any other status
        passed += 1

print("Passed:", passed)
print("Failed:", failed)
print("Skipped:", skip)