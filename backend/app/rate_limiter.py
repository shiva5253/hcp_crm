import time
from collections import defaultdict
from fastapi import HTTPException
from threading import Lock

class RateLimiter:
    """
    In-memory token bucket rate limiter keyed by session_id.
    Not for distributed production use (use Redis instead).
    """
    def __init__(self, requests_per_minute: int = 10):
        self.requests_per_minute = requests_per_minute
        self.tokens = defaultdict(lambda: self.requests_per_minute)
        self.last_refill = defaultdict(time.time)
        self.lock = Lock()
        self.refill_rate = self.requests_per_minute / 60.0

    def check_rate_limit(self, session_id: str):
        """
        Check if the session has exceeded the rate limit.
        Raises HTTPException(429) if limit is exceeded.
        """
        with self.lock:
            now = time.time()
            
            # Refill tokens based on time passed
            time_passed = now - self.last_refill[session_id]
            new_tokens = time_passed * self.refill_rate
            
            if new_tokens > 0:
                self.tokens[session_id] = min(
                    self.requests_per_minute,
                    self.tokens[session_id] + new_tokens
                )
                self.last_refill[session_id] = now
            
            # Check if we can consume a token
            if self.tokens[session_id] >= 1.0:
                self.tokens[session_id] -= 1.0
                return True
            else:
                raise HTTPException(
                    status_code=429,
                    detail="Rate limit exceeded. Please wait before sending more messages."
                )

# Global instance for the FastAPI app
rate_limiter = RateLimiter(requests_per_minute=10)
