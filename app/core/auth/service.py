import secrets

from app.core.config import settings
from exceptions import AuthenticationError
from app.models.user import User, TokenPair
from hashing import hash_password, verify_password, needs_rehash
from tokens import (create_access_token, create_refresh_token, decode_access_token, RefreshTokenStore, _utc_now)
from rate_limiter import InMemoryRateLimiter, logger

_rate_limiter = InMemoryRateLimiter()
_refresh_store = RefreshTokenStore()

# Simulated DB — replace with SQLAlchemy / async DB queries
_fake_db : dict[str, User] = {}

def register_user(username: str, password: str) -> User:

    """
    Create a new user. Raises ValueError on bad input or duplicate username.
    Note: returning a duplicate-username error is an enumeration risk at the API layer.
    Consider returning a generic 'check your email' response in public-facing APIs.
    """

    username = username.strip().lower()
    if len(username) < 3:
        raise ValueError("Username must be at least 3 characters.")
    if username in _fake_db:
        raise  ValueError("Username already exists.")

    user = User(
        id=secrets.token_hex(16),
        username=username,
        password_hash=hash_password(password),
    )
    _fake_db[username] = user
    logger.info("User registered: %s", username)
    return user

def login(username: str, password: str) -> TokenPair:
    """
    Authenticate and return a TokenPair.
    Raises AuthenticationError with a GENERIC message on any failure —
    never reveal whether the username or password was wrong.
    """
    username = username.strip().lower()
    if _rate_limiter.is_locked(username):
        raise AuthenticationError("Too many failed attempts. Try again later.")

    user = _fake_db.get(username)
    if user is None:
        # Always run the hash to prevent timing-based username enumeration.
        _DUMMY = "$argon2id$v=19$m=65536,t=3,p=4$dGVzdHNhbHRkYXRh$AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        verify_password(_DUMMY, password)
        _rate_limiter.record_failure(username)
        raise AuthenticationError("Invalid username or password")

    if not user.is_active:
        raise AuthenticationError("Account is diasbled.")

    if not verify_password(user.password_hash,password):
        _rate_limiter.record_failure(username)
        raise AuthenticationError("Invalid username or password.")
    _rate_limiter.record_success(username)

    # Transparent rehash if Argon2 params were upgraded since last login
    if needs_rehash(user.password_hash):
        user.password_hash = hash_password(password)
        logger.info("Rehashed password for user: %s", username)

    access_token, access_expires = create_access_token(user.id)
    refresh_token, refresh_expires = create_refresh_token(user.id)
    _refresh_store.save(refresh_token, user.id, refresh_expires)

    logger.info("User logged in: %s", username)
    return TokenPair(access_token, refresh_token, access_expires, refresh_expires)

def refresh_access_token(refresh_token: str) -> TokenPair:
    """
    Rotate tokens: old refresh token is immediately revoked and replaced.
    If a revoked token is reused -> possible theft -> all sessions killed.
    """
    record = _refresh_store.loolup(refresh_token)
    if not record:
        raise AuthenticationError("Invalid refresh token.")

    if record["revoked"]:
        logger.warning(
            "Revoked refresh token reuse for user %s - killing all sessions",
            record["user_id"]
        )
        _refresh_store.revoke_all_for_users(record["user_id"])
        raise AuthenticationError("Token already used. All sessions revoked for security..")

    if _utc_now() > record["expires_at"]:
        raise AuthenticationError("Refresh token expired.")

    _refresh_store.revoke(refresh_token)

    user_id = record["user_id"]
    access_token, access_expires = create_access_token(user_id)
    new_refresh_token, refresh_expires = create_refresh_token(user_id)
    _refresh_store.save(new_refresh_token, user_id, refresh_expires)

    return TokenPair(access_token, new_refresh_token, access_expires, refresh_expires)

def logout(refresh_token:str) -> None:
    """Revoke one refresh token (logout current device)."""
    _refresh_store.revoke(refresh_token)

def logout_all(user_id: str) -> None:
    """Revoke all refresh tokens for a user (logout all devices)."""
    _refresh_store.revoke_all_for_users(user_id)

def get_current_user(access_token: str) -> str:
    """
    Validate JWT and return user_id (the 'sub' claim).
    Use as a FastAPI Depends() / Flask before_request dependency.
    Raises jwt.InvalidTokenError on failure.
    """
    payload = decode_access_token(access_token)
    return payload["sub"]

