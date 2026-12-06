import json                  # read JSON data: json.load(file) turns JSON into Python lists/dicts
from pathlib import Path     # Path builds file locations that work on any system

# __file__ = this script; .parent = its folder; "/ 'report.json'" = file inside that folder
path = Path(__file__).parent / "report.json"


def count_results(results):                        # def = define a function; results = its input
    counts = {"passed": 0, "failed": 0, "skipped": 0}   # dictionary: key -> value
    for result in results:                         # for = loop over each item in the list
        status = result["status"]                  # get a value from a dictionary
        if status in counts:                       # in = check whether the key exists
            counts[status] += 1                    # += 1 = add one to the current value
    return counts                                  # return = send the answer back to the caller


def main():
    try:                                           # try = attempt code that might fail
        with open(path, encoding="utf-8") as file: # with open = open a file, close it automatically
            results = json.load(file)              # read the JSON into a list of dictionaries
    except FileNotFoundError:                      # except = handle a specific error (like catch in Java)
        print("Report file not found:", path)      # print = show text in the terminal
        raise SystemExit(1)                        # stop the script; 1 = failure, 0 = success
    except json.JSONDecodeError as error:          # "as error" = keep the error details
        print("Report file has invalid JSON:", error)
        raise SystemExit(1)

    for result in results:                         # go through each test
        if result["status"] == "failed":           # == compares two values (= stores a value)
            print(result["test"], "-", result["error"])

    counts = count_results(results)                # call the function and keep its answer
    print("Passed:", counts["passed"])
    print("Failed:", counts["failed"])
    print("Skipped:", counts["skipped"])


if __name__ == "__main__":                         # true only when run directly, not when imported
    main()                                         # so pytest can import the file without running it