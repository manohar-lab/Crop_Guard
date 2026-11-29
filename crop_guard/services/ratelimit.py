"""Rate limiting service for CropGuard."""

import time
from collections import defaultdict


class RateLimiter:
    """Sliding window in-memory rate limiter per user."""

    def __init__(self, max_requests: int = 10, window_seconds: int = 3600):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._timestamps: dict[int, list[float]] = defaultdict(list)

    def is_allowed(self, user_id: int) -> bool:
        """Check if user is within rate limit and record the request."""
        now = time.time()
        cutoff = now - self.window_seconds

        # Clean timestamps older than the sliding window
        valid_timestamps = [ts for ts in self._timestamps[user_id] if ts > cutoff]
        self._timestamps[user_id] = valid_timestamps

        if len(valid_timestamps) >= self.max_requests:
            return False

        self._timestamps[user_id].append(now)
        return True

    def reset_for_user(self, user_id: int) -> None:
        """Reset rate limit history for a specific user (useful in tests or admin)."""
        self._timestamps.pop(user_id, None)


# Default global rate limiter: 10 diagnoses per hour
default_rate_limiter = RateLimiter(max_requests=10, window_seconds=3600)
