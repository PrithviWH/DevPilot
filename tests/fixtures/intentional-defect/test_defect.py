"""
Test reproducing the intentional defect in api_handler.py.
Demonstrates that passing an invalid/expired token triggers TypeError.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from api_handler import handle_user_profile_request

class TestIntentionalDefect(unittest.TestCase):
    def test_valid_token_succeeds(self):
        result = handle_user_profile_request("Bearer valid_token_123")
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["user_id"], "user_42")

    def test_expired_token_triggers_defect(self):
        # Defect: api_handler doesn't check for None session, causing TypeError
        with self.assertRaises(TypeError):
            handle_user_profile_request("Bearer expired_token_999")

if __name__ == "__main__":
    unittest.main()
