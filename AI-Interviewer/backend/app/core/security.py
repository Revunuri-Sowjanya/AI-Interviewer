import uuid
import hashlib
import hmac
import secrets
import base64
import binascii


PASSWORD_HASH_ITERATIONS = 600_000


def random_storage_name(filename: str) -> str:
    suffix = ""
    if "." in filename:
        suffix = "." + filename.rsplit(".", 1)[1].lower()
    return f"{uuid.uuid4().hex}{suffix}"


def create_session_token() -> tuple[str, str]:
    token = secrets.token_urlsafe(32)
    return token, hashlib.sha256(token.encode("utf-8")).hexdigest()


def token_matches(token: str | None, token_hash: str | None) -> bool:
    if not token or not token_hash:
        return False
    presented_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    return hmac.compare_digest(presented_hash, token_hash)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    )
    encoded_salt = base64.urlsafe_b64encode(salt).decode("ascii")
    return f"pbkdf2_sha256${PASSWORD_HASH_ITERATIONS}${encoded_salt}${digest.hex()}"


def verify_password(password: str, stored_hash: str | None) -> bool:
    if not stored_hash:
        hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            b"ai-interviewer-dummy-salt",
            PASSWORD_HASH_ITERATIONS,
        )
        return False
    try:
        algorithm, iterations_text, encoded_salt, expected_digest = stored_hash.split("$")
        iterations = int(iterations_text)
        if algorithm != "pbkdf2_sha256" or iterations < 100_000 or iterations > 2_000_000:
            return False
        salt = base64.urlsafe_b64decode(encoded_salt.encode("ascii"))
        actual_digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations,
        ).hex()
    except (ValueError, TypeError, binascii.Error):
        return False
    return hmac.compare_digest(actual_digest, expected_digest)
