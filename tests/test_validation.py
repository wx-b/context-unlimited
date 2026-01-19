import unittest
from unittest.mock import patch
from context_unlimited.validate import validate_result, validate_request

class TestValidation(unittest.TestCase):
    @patch("context_unlimited.validate.jsonschema.validate")
    def test_valid_result_call(self, mock_validate):
        example = {
            "version": "rlm.solve.result.v1",
            "status": "ok",
            "answer": "foo"
        }
        # This calls validate_result -> jsonschema.validate(example, schema)
        validate_result(example)
        
        # Verify validate was called
        mock_validate.assert_called()
        args, _ = mock_validate.call_args
        self.assertEqual(args[0], example)
        # Check if schema looks like our schema
        self.assertEqual(args[1]["title"], "rlm.solve result v1")

    @patch("context_unlimited.validate.jsonschema.validate")
    def test_valid_request_call(self, mock_validate):
        example = {"query": "foo", "text": "bar"}
        validate_request(example)
        mock_validate.assert_called()
        args, _ = mock_validate.call_args
        self.assertEqual(args[0], example)
        self.assertEqual(args[1]["title"], "rlm.solve request v1")

if __name__ == "__main__":
    unittest.main()
