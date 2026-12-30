import getpass
import json
import os
import re
import sys

from src.auth import (
    TEACHERS_FILE,
    InvalidTeacherConfigurationError,
    TeachersNotConfiguredError,
    hash_password,
    load_teachers,
)


def main() -> int:
    username = input("Teacher username: ").strip()
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", username):
        print("Use 1-64 letters, numbers, dots, underscores, or hyphens.")
        return 1

    try:
        teachers = load_teachers()
    except TeachersNotConfiguredError:
        teachers = {}
    except InvalidTeacherConfigurationError:
        print(f"Teacher credentials are invalid: {TEACHERS_FILE}", file=sys.stderr)
        return 1

    if username in teachers:
        print(f"Teacher already exists: {username}", file=sys.stderr)
        return 1

    password = getpass.getpass("Teacher password (at least 12 characters): ")
    if len(password) < 12:
        print("Teacher passwords must be at least 12 characters.")
        return 1
    if password != getpass.getpass("Confirm password: "):
        print("Passwords do not match.")
        return 1

    teachers[username] = hash_password(password)
    data = {
        "teachers": [
            {"username": name, "password_hash": password_hash}
            for name, password_hash in sorted(teachers.items())
        ]
    }

    try:
        file_descriptor = os.open(
            TEACHERS_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600
        )
        with os.fdopen(file_descriptor, "w", encoding="utf-8") as credentials_file:
            json.dump(data, credentials_file, indent=2)
            credentials_file.write("\n")
        os.chmod(TEACHERS_FILE, 0o600)
    except OSError as error:
        print(f"Could not save teacher credentials: {error}", file=sys.stderr)
        return 1

    print(f"Teacher {username} added to {TEACHERS_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
