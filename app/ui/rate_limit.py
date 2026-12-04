from collections import deque
from collections.abc import Callable
from threading import Lock
from time import monotonic

class SessionRateLimiter:
    def __init__(
        self,
        limit: int = 8,
        window_seconds: float = 60.0,
        clock: Callable[[], float] = monotonic,
    ):
        if limit < 1 or window_seconds <= 0:
            raise ValueError("Invalid rate limit settings")

        self.limit = limit
        self.window_seconds = window_seconds
        self.clock = clock
        self._requests: dict[str, deque[float]] = {}
        self._lock = Lock()

    def allow(self, session_hash: str) -> bool:
        if not session_hash:
            return False

        now = self.clock()
        cutoff = now - self.window_seconds

        with self._lock:
            # Remove sessions with no requests in the window.
            for session_id, timestamps in list(
                self._requests.items()
            ):
                if not timestamps or timestamps[-1] <= cutoff:
                    del self._requests[session_id]

            timestamps = self._requests.setdefault(
                session_hash, deque()
            )

            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) >= self.limit:
                return False

            timestamps.append(now)
            return True

class ApiCooldown:
    def __init__(
        self,
        duration_seconds: float = 30.0,
        clock: Callable[[], float] = monotonic,
    ):
        if duration_seconds <= 0:
            raise ValueError("Cooldown duration must be positive")

        self.duration_seconds = duration_seconds
        self.clock = clock
        self._until = 0.0
        self._lock = Lock()

    def active(self) -> bool:
        with self._lock:
            return self.clock() < self._until

    def start(self) -> None:
        with self._lock:
            self._until = max(
                self._until,
                self.clock() + self.duration_seconds
            )