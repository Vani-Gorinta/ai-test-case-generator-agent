from io import BytesIO
import pandas as pd


def to_csv_bytes(test_cases) -> bytes:
    rows = []
    for case in test_cases:
        rows.append({
            "Test Case ID": case.get("id", ""),
            "Category": case.get("category", ""),
            "Title": case.get("title", ""),
            "Preconditions": case.get("preconditions", ""),
            "Test Steps": "\n".join(case.get("steps", [])),
            "Test Data": case.get("test_data", ""),
            "Expected Result": case.get("expected_result", ""),
            "Priority": case.get("priority", ""),
        })
    frame = pd.DataFrame(rows, columns=[
        "Test Case ID", "Category", "Title", "Preconditions",
        "Test Steps", "Test Data", "Expected Result", "Priority"
    ])
    buffer = BytesIO()
    frame.to_csv(buffer, index=False, encoding="utf-8-sig")
    return buffer.getvalue()
