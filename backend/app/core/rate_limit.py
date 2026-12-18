"""Rate limiting for login and two-factor codes (Episode 037).

Without it, a script can try 10,000 passwords on one account, or all
1,000,000 six-digit codes, as fast as the server answers.

The rule (a "sliding window"): count the FAILURES of one key (an email,
an IP address, a user) in the last N minutes. Too many → 429 Too Many
Requests until the oldest failure is older than N minutes. A success
clears the email's count.

Stored in memory: simple and fast, but each server process has its own
counts, and a restart forgets them. With several servers (later, on AWS)
the same idea moves to Redis.
"""
import math
import threading
import time
from collections import deque

from .config import settings


class RateLimiter:
    def __init__(self, max_failures: int, window_seconds: float, clock=time.monotonic):
        self.max_failures = max_failures
        self.window = window_seconds
        self.clock = clock                    # tests pass a fake clock
        self._failures: dict[str, deque[float]] = {}
        self._lock = threading.Lock()         # FastAPI runs sync endpoints in many threads

    def _recent(self, key: str, now: float) -> deque[float]:
        times = self._failures.setdefault(key, deque())
        while times and times[0] <= now - self.window:
            times.popleft()                   # forget failures older than the window
        return times

    def retry_after(self, key: str) -> int:
        """0 = allowed. Otherwise: seconds until the next try is allowed."""
        with self._lock:
            now = self.clock()
            times = self._recent(key, now)
            if len(times) < self.max_failures:
                return 0
            return max(1, math.ceil(times[0] + self.window - now))

    def fail(self, key: str) -> None:
        with self._lock:
            now = self.clock()
            self._recent(key, now).append(now)

    def reset(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._failures.clear()


# One limiter per rule. Imported by the services that count failures.

_window = settings.login_window_minutes * 60
login_email_limiter = RateLimiter(settings.login_max_failures, _window)    # protects one account
login_ip_limiter = RateLimiter(settings.login_ip_max_failures, _window)    # stops one attacker, many emails
two_factor_limiter = RateLimiter(settings.two_factor_max_failures, _window)  # 6 digits = only 1,000,000 codes

ALL_LIMITERS = (login_email_limiter, login_ip_limiter, two_factor_limiter)


def too_many_attempts(retry_after: int):
    """The 429 answer. Retry-After (seconds) is the HTTP standard way to say "wait"."""
    from fastapi import HTTPException, status     # here: this module stays free of FastAPI otherwise
    minutes = math.ceil(retry_after / 60)
    return HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                         f"Too many failed attempts. Try again in {minutes} minute{'s' if minutes > 1 else ''}.",
                         headers={"Retry-After": str(retry_after)})
