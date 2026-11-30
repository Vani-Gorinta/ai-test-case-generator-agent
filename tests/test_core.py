import json
import tempfile
import unittest
from pathlib import Path

import database
from test_case_generator import parse_and_validate, ValidationError
from export_utils import to_csv_bytes


def valid_payload():
    return {
        "analysis": {
            "feature_summary": "Users can sign in with credentials.",
            "key_requirements": ["A user signs in with credentials."],
            "selected_categories": ["Positive", "Negative", "Edge"],
            "assumptions": ["Password policy is not specified."]
        },
        "test_cases": [
            {
                "id": "TC-001", "category": "Positive", "title": "Sign in with valid credentials",
                "preconditions": "An active account exists.",
                "steps": ["Open the sign-in page.", "Enter valid credentials.", "Submit the form."],
                "test_data": "Registered email and correct password.",
                "expected_result": "The user is authenticated and reaches the signed-in experience.",
                "priority": "High"
            }
        ]
    }


class ValidationTests(unittest.TestCase):
    def test_valid_response(self):
        result = parse_and_validate(json.dumps(valid_payload()))
        self.assertEqual(len(result["test_cases"]), 1)
        self.assertEqual(result["test_cases"][0]["id"], "TC-001")

    def test_invalid_json(self):
        with self.assertRaises(ValidationError):
            parse_and_validate("{not json")

    def test_invalid_priority(self):
        payload = valid_payload()
        payload["test_cases"][0]["priority"] = "Urgent"
        with self.assertRaises(ValidationError):
            parse_and_validate(json.dumps(payload))

    def test_non_sequential_id(self):
        payload = valid_payload()
        payload["test_cases"][0]["id"] = "TC-004"
        with self.assertRaises(ValidationError):
            parse_and_validate(json.dumps(payload))

    def test_empty_cases(self):
        payload = valid_payload()
        payload["test_cases"] = []
        with self.assertRaises(ValidationError):
            parse_and_validate(json.dumps(payload))


class ExportTests(unittest.TestCase):
    def test_csv_export_contains_headers_and_case(self):
        result = to_csv_bytes(valid_payload()["test_cases"]).decode("utf-8-sig")
        self.assertIn("Test Case ID", result)
        self.assertIn("TC-001", result)
        self.assertIn("Sign in with valid credentials", result)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_dir.name) / "test.db"
        database.init_db()

    def tearDown(self):
        database.DB_PATH = self.original_path
        self.temp_dir.cleanup()

    def test_save_and_reload_run(self):
        payload = valid_payload()
        run_id = database.save_run("A user can sign in.", payload["analysis"], payload["test_cases"], "test-model")
        loaded = database.get_run(run_id)
        self.assertEqual(loaded["requirement"], "A user can sign in.")
        self.assertEqual(loaded["test_cases"][0]["id"], "TC-001")
        self.assertEqual(len(database.list_runs()), 1)

    def test_delete_run(self):
        payload = valid_payload()
        run_id = database.save_run("Requirement", payload["analysis"], payload["test_cases"])
        database.delete_run(run_id)
        self.assertIsNone(database.get_run(run_id))


if __name__ == "__main__":
    unittest.main()
