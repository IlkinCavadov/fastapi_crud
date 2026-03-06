from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHashError
from argon2.low_level import Type

from config import AuthConfig

# Module-level singleton — PasswordHasher is thread-safe, build it once.
_ph = PasswordHasher(
    time_cost= AuthConfig.ARGON2_TIME_COST,
    memory_cost=AuthConfig.ARGON2_MEMORY_COST,
    parallelism=AuthConfig.ARGON2_PARALLELISM,
    hash_len=AuthConfig.ARGON2_HASH_LEN,
    salt_len=AuthConfig.ARGON2_SALT_LEN,
    type=Type.ID,
)

def hash_password(password: str) -> str:
    """
     Hash using Argon2id. The returned string includes salt + params — safe to store as-is.
    Raises ValueError on invalid input.
    """
    if not password or len(password) < 8:
        raise ValueError("Password must be at least 8 characters")

    if len(password) > 1000:
        raise ValueError("Password too Long ")

    return _ph.hash(password)

def verify_password(stored_hash: str, password: str) -> bool:
    """
    Verify against a stored Argon2id hash.
    Always returns bool — never raises on mismatch (timing-safe internally).
    """
    try:
        return _ph.verify(stored_hash, password)
    except (VerifyMismatchError, VerificationError,InvalidHashError):
        return False


def needs_rehash(stored_hash: str) -> bool:
    """
    True if the hash was made with weaker params than current config.
    Call after a successful login and transparently rehash — no password reset needed.
    """
    return _ph.check_needs_rehash(stored_hash)

