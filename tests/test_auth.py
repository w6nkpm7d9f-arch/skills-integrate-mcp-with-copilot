import json
import tempfile
import unittest
from pathlib import Path

from src.auth import (
    InvalidTeacherConfigurationError,
    hash_password,
    load_teachers,
    verify_password,
)


class PasswordAuthenticationTests(unittest.TestCase):
    def test_password_hash_verifies_without_storing_plaintext(self):
        password = "a-long-test-password"
        encoded_hash = hash_password(password)

        self.assertNotIn(password, encoded_hash)
        self.assertTrue(verify_password(password, encoded_hash))
        self.assertFalse(verify_password("incorrect-password", encoded_hash))

    def test_load_teachers_requires_unique_valid_teacher_entries(self):
        with tempfile.TemporaryDirectory() as directory:
            credentials_path = Path(directory) / "teachers.json"
            encoded_hash = hash_password("a-long-test-password")
            credentials_path.write_text(
                json.dumps(
                    {
                        "teachers": [
                            {
                                "username": "coach",
                                "password_hash": encoded_hash,
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            self.assertEqual(load_teachers(credentials_path), {"coach": encoded_hash})

            credentials_path.write_text(
                json.dumps(
                    {
                        "teachers": [
                            {"username": "coach", "password_hash": encoded_hash},
                            {"username": "coach", "password_hash": encoded_hash},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(InvalidTeacherConfigurationError):
                load_teachers(credentials_path)


if __name__ == "__main__":
    unittest.main()
