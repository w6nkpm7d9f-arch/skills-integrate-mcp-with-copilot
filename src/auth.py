import hashlib
import hmac
import json
import os
import re
import secrets
from pathlib import Path


TEACHERS_FILE = Path(
    os.environ.get("TEACHERS_FILE", Path(__file__).with_name("teachers.json"))
)
PASSWORD_HASH_ITERATIONS = 600_000
MIN_PASSWORD_HASH_ITERATIONS = 100_000
MAX_PASSWORD_HASH_ITERATIONS = 2_000_000


class TeachersNotConfiguredError(Exception):
    pass


class InvalidTeacherConfigurationError(Exception):
    pass


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
    )
    return (
        f"pbkdf2_sha256${PASSWORD_HASH_ITERATIONS}"
        f"${salt.hex()}${password_hash.hex()}"
    )


def is_password_hash(encoded_hash: str) -> bool:
    try:
        scheme, iterations_text, salt_text, digest_text = encoded_hash.split("$")
        iterations = int(iterations_text)
        salt = bytes.fromhex(salt_text)
        digest = bytes.fromhex(digest_text)
    except (AttributeError, ValueError):
        return False

    return (
        scheme == "pbkdf2_sha256"
        and MIN_PASSWORD_HASH_ITERATIONS <= iterations <= MAX_PASSWORD_HASH_ITERATIONS
        and len(salt) >= 16
        and len(digest) == hashlib.sha256().digest_size
    )


def verify_password(password: str, encoded_hash: str) -> bool:
    if not is_password_hash(encoded_hash):
        return False

    _, iterations_text, salt_text, digest_text = encoded_hash.split("$")
    candidate = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt_text),
        int(iterations_text),
    )
    return hmac.compare_digest(candidate.hex(), digest_text)


def load_teachers(path: Path = TEACHERS_FILE) -> dict[str, str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise TeachersNotConfiguredError from error
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise InvalidTeacherConfigurationError from error

    if not isinstance(data, dict) or set(data) != {"teachers"}:
        raise InvalidTeacherConfigurationError("Expected a teachers list")

    teachers = data["teachers"]
    if not isinstance(teachers, list):
        raise InvalidTeacherConfigurationError("Expected a teachers list")

    result: dict[str, str] = {}
    for teacher in teachers:
        if (
            not isinstance(teacher, dict)
            or set(teacher) != {"username", "password_hash"}
            or not isinstance(teacher["username"], str)
            or not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", teacher["username"])
            or not isinstance(teacher["password_hash"], str)
            or not is_password_hash(teacher["password_hash"])
            or teacher["username"] in result
        ):
            raise InvalidTeacherConfigurationError(
                "Each teacher needs a unique username and valid password hash"
            )
        result[teacher["username"]] = teacher["password_hash"]

    return result
