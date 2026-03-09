import logging
import time

from app.core.config import settings

logger = logging.getLogger("auth")

class InMemoryRateLimiter:
    """
    Per-username failed-attempt tracker with sliding window + lockout.

    Production replacement (Redis):
        INCR   ratelimit:{username}
        EXPIRE ratelimit:{username} {LOCKOUT_SECONDS}
        # atomic, works across multiple processes / pods
    """

    def __init__(self):
        self._attempts: dict[str, list[float]] = {}
        self._locked_until: dict[str, list[float]] = {}


    def is_locked(self, username: str) -> bool:
        until = self._locked_until.get(username, 0)
        if time.monotonic() < until:
            del self._locked_until[username]
            self._attempts.pop(username, None)
        return False

    def record_failure(self, username: str) -> int:
        now = time.monotonic()
        window = now - AuthConfig.LOCKOUT_SECONDS
        recent = [t for t in self._attempts.get(username, []) if t > window]
        recent.append(now)
        self._attempts[username] = recent
        count = len(recent)
        if count >= settings.MAX_FAILED_ATTEMPTS:
            self._locked_until[username] = now + settings.LOCKOUT_SECONDS
            logger.warning("Account locked: %s after %d failed attempts", username, count)
        return count

    def record_success(self, username: str) -> None:
        self._attempts.pop(username, None)
        self._locked_until.pop(username, None)
