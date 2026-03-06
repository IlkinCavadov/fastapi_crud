import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt

from config import AuthConfig


def _utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)

def create_access_token(user_id: str, extra_claims: dict = None) -> tuple[str, datetime]:
    """
    Short-lived JWT. Payload is signed, NOT encrypted — keep it minimal.
    Do not include email, PII, or sensitive roles unless truly required.
    """
    now = _utc_now()
    expires = now + timedelta(minutes=AuthConfig.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": user_id,
        "iat": int(now.timestamp()),
        "exp": int(expires.timestamp()),
        "jti": secrets.token_hex(16),
        "type": "access",
    }

    if extra_claims:
        ALLOWED = {"roles", "scope"} # allowlist — never blindly merge user-supplied claims
        for k, v in extra_claims.items():
            if k in ALLOWED:
                payload[k] = v

    token = jwt.encode(payload, AuthConfig.JWT_SECRET, algorithm=AuthConfig.JWT_ALGORITHM)
    return token, expires

def create_refresh_token(user_id: str) -> tuple[str, datetime]:
    """
    Long-lived OPAQUE token (random hex, stored server-side).
    NOT a JWT — just a high-entropy secret that maps to a session record.
    """
    token = secrets.token_hex(48)   # 384 bits of entropy
    expires = _utc_now() + timedelta(days=AuthConfig.REFRESH_TOKEN_EXPIRE_DAYS)
    return token, expires

def decode_access_token(token: str) -> dict:
    """
    Decode and validate a JWT access token.
    Raises jwt.ExpiredSignatureError or jwt.InvalidTokenError on failure.
    """
    payload = jwt.decode(
        token,
        AuthConfig.JWT_SECRET,
        algorithms=[AuthConfig.JWT_ALGORITHM],
        options={"require": ["exp", "iat", "sub", "jti", "type"]},
    )
    if payload.get("type") != "access":
        raise  jwt.InvalidTokenError("Not an access token")

    return payload

class RefreshTokenStore:
    """
    Stores SHA-256 hashes of refresh tokens (never raw tokens).
    If this store is breached, stolen hashes cannot be used directly.

    In production: replace with Redis or a DB table.
    Redis pattern: HSET session:{hash} user_id expires_at revoked  +  EXPIREAT
    """

    def __init__(self):
        self._store: dict[str, dict] = {}   # token_hash -> {user_id, expires_at, revoked}

    @staticmethod
    def _hash(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    def save(self, token: str, user_id: str, expires_at: datetime) -> None:
        self._store[self._hash(token)] = {
            "user_id": user_id,
            "expires_at": expires_at,
            "revoked": False,
        }

    def loolup(self, token: str) -> Optional[dict]:
        return self._store.get(self._hash(token))

    def revoke(self, token: str) -> None:
        record = self._store.get(self._hash(token))
        if record:
            record["revoked"] = True

    def revoke_all_for_users(self, user_id: str) -> None:
        """Nuclear option: kill every session (password change, account compromise)."""
        for record in self._store.values():
            if record["user_id"] == user_id:
                record["revoked"] = True