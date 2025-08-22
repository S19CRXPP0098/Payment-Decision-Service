# app/services/rate_limiter.py

import time
import threading
from collections import defaultdict

class TokenBucket:
    def __init__(self, rate: int, capacity: int):
        self.rate = rate
        self.capacity = capacity
        self.tokens = capacity
        self.last_refill = time.time()
        self.lock = threading.Lock()

    def consume(self, n: int = 1) -> bool:
        with self.lock:
            now = time.time()
            elapsed = now - self.last_refill
            refill = int(elapsed * self.rate)
            if refill > 0:
                self.tokens = min(self.capacity, self.tokens + refill)
                self.last_refill = now
            if self.tokens >= n:
                self.tokens -= n
                return True
            return False

class RateLimiter:
    def __init__(self, rate: int = 5, capacity: int = 5):
        self.buckets = defaultdict(lambda: TokenBucket(rate, capacity))
        self.lock = threading.Lock()

    def check(self, customer_id: str) -> bool:
        bucket = self.buckets[customer_id]
        return bucket.consume()

    def retry_after(self, customer_id: str) -> int:
        bucket = self.buckets[customer_id]
        if bucket.tokens > 0:
            return 0
        return int(1 / bucket.rate)