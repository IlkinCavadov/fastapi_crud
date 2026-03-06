from datetime import datetime, timedelta, timezone
from dataclasses import dataclass, field

@dataclass
class User:
    """
    Minimal user model.
    In a real project: replace with your SQLAlchemy / Tortoise ORM model.
    password_hash is stored here but must NEVER be sent to the client.
    """
    id: str
    username: str
    password_hash: str
    is_active: bool = True

@dataclass
class TokenPair:
    """Returned on successful login or token refresh."""
    access_token: str
    refresh_token: str
    access_expires_at: datetime
    refresh_expires_at: datetime
