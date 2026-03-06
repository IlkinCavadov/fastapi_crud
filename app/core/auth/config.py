import os
from dotenv import load_dotenv

load_dotenv()

class AuthConfig:

    JWT_SECRET = os.getenv("JWT_SECRET")
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 15))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 30))

    # Argon2id parameters — OWASP 2023 recommended minimums
    # These are deliberately conservative (higher than defaults).
    # Tune `time_cost` and `memory_cost` so hashing takes ~300–500ms on your hardware.

    ARGON2_TIME_COST=3
    ARGON2_MEMORY_COST=65536
    ARGON2_PARALLELISM=4
    ARGON2_HASH_LEN=32
    ARGON2_SALT_LEN=16

    # Rate limiting (per username)
    MAX_FAILED_ATTEMPTS=5
    LOCKOUT_SECONDS=900

