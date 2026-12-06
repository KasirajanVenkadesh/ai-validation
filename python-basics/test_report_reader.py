from report_reader import count_results


def test_counts_each_status():
    results = [
        {"test": "a", "status": "passed"},
        {"test": "b", "status": "failed", "error": "x"},
        {"test": "c", "status": "skipped"},
    ]
    assert count_results(results) == {"passed": 1, "failed": 1, "skipped": 1}


def test_empty_list():
    assert count_results([]) == {"passed": 0, "failed": 0, "skipped": 0}


def test_unknown_status_is_ignored():
    results = [{"test": "a", "status": "blocked"}]
    assert count_results(results) == {"passed": 0, "failed": 0, "skipped": 0}