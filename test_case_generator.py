import json
import re


class ValidationError(ValueError):
    """Raised when generated test-case data is invalid."""


def extract_json(content):
    if isinstance(content, dict):
        return content

    if not isinstance(content, str):
        raise ValidationError("Model response must be text or JSON.")

    content = content.strip()

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE
    )

    content = re.sub(r"\s*```$", "", content)

    try:
        return json.loads(content)

    except json.JSONDecodeError:
        start = content.find("{")
        end = content.rfind("}")

        if start == -1 or end == -1 or end <= start:
            raise ValidationError(
                "Could not find valid JSON in model response."
            )

        try:
            return json.loads(content[start:end + 1])

        except json.JSONDecodeError as exc:
            raise ValidationError(
                f"Could not parse JSON: {exc}"
            ) from exc


def normalize_string_list(value, default=None):
    if default is None:
        default = []

    if isinstance(value, str):
        value = [value] if value.strip() else []

    if not isinstance(value, list):
        return default.copy()

    return [
        item.strip()
        for item in value
        if isinstance(item, str) and item.strip()
    ]


def validate_analysis(analysis):
    if not isinstance(analysis, dict):
        raise ValidationError("'analysis' must be a JSON object.")

    analysis = analysis.copy()

    feature_summary = analysis.get("feature_summary", "")

    if not isinstance(feature_summary, str):
        feature_summary = str(feature_summary)

    if not feature_summary.strip():
        feature_summary = "Software requirement analysis"

    analysis["feature_summary"] = feature_summary.strip()

    analysis["key_requirements"] = normalize_string_list(
        analysis.get("key_requirements", [])
    )

    analysis["selected_categories"] = normalize_string_list(
        analysis.get("selected_categories", [])
    )

    analysis["assumptions"] = normalize_string_list(
        analysis.get("assumptions", [])
    )

    return analysis


def validate_test_case(case, index):
    if not isinstance(case, dict):
        raise ValidationError(
            f"Test case {index} must be a JSON object."
        )

    case = case.copy()
    expected_id = f"TC-{index:03d}"

    # Reject an explicitly supplied incorrect ID.
    supplied_id = case.get("id")

    if supplied_id is not None and supplied_id != expected_id:
        raise ValidationError(
            f"Expected test case ID '{expected_id}', got '{supplied_id}'."
        )

    required_fields = [
        "title",
        "category",
        "priority",
        "preconditions",
        "steps",
        "test_data",
        "expected_result"
    ]

    for field in required_fields:
        if field not in case:
            raise ValidationError(
                f"{expected_id}: Missing field '{field}'."
            )

    if not isinstance(case["title"], str) or not case["title"].strip():
        raise ValidationError(
            f"{expected_id}: 'title' must be a non-empty string."
        )

    case["title"] = case["title"].strip()

    category = str(case["category"]).strip().capitalize()

    if category not in ["Positive", "Negative", "Edge"]:
        raise ValidationError(
            f"{expected_id}: Invalid category '{category}'."
        )

    case["category"] = category

    priority = str(case["priority"]).strip().capitalize()

    if priority not in ["High", "Medium", "Low"]:
        raise ValidationError(
            f"{expected_id}: Invalid priority '{priority}'."
        )

    case["priority"] = priority

    if not isinstance(case["preconditions"], str):
        case["preconditions"] = str(case["preconditions"])

    case["preconditions"] = case["preconditions"].strip()

    case["steps"] = normalize_string_list(case["steps"])

    if not case["steps"]:
        raise ValidationError(
            f"{expected_id}: 'steps' must contain at least one step."
        )

    test_data = case.get("test_data")

    if isinstance(test_data, list):
        test_data = ", ".join(str(item) for item in test_data)

    elif test_data is None:
        test_data = ""

    elif not isinstance(test_data, str):
        test_data = str(test_data)

    if not test_data.strip():
        test_data = "No specific test data required."

    case["test_data"] = test_data.strip()

    if not isinstance(case["expected_result"], str):
        case["expected_result"] = str(case["expected_result"])

    if not case["expected_result"].strip():
        raise ValidationError(
            f"{expected_id}: 'expected_result' cannot be empty."
        )

    case["expected_result"] = case["expected_result"].strip()

    case["id"] = expected_id

    return case


def parse_and_validate(content, max_cases=12):
    data = extract_json(content)

    if not isinstance(data, dict):
        raise ValidationError(
            "Model response must be a JSON object."
        )

    if "analysis" not in data:
        raise ValidationError(
            "Model response is missing 'analysis'."
        )

    if "test_cases" not in data:
        raise ValidationError(
            "Model response is missing 'test_cases'."
        )

    analysis = validate_analysis(data["analysis"])
    test_cases = data["test_cases"]

    if not isinstance(test_cases, list):
        raise ValidationError("'test_cases' must be a list.")

    if not test_cases:
        raise ValidationError(
            "The model did not generate any test cases."
        )

    test_cases = test_cases[:max_cases]

    validated_cases = []

    for index, case in enumerate(test_cases, start=1):
        validated_cases.append(
            validate_test_case(case, index)
        )

    return {
        "analysis": analysis,
        "test_cases": validated_cases
    }