import time
import threading
from collections import deque, Counter
from fastapi import Request

class Metrics:
    def __init__(self, window_size=1000):
        self.total_requests = 0
        self.decision_counts = Counter()
        self.latencies = deque(maxlen=window_size)
        self.lock = threading.RLock()  # Changed to RLock for reentrant locking

    def record(self, decision: str, latency: float):
        with self.lock:  # Using context manager instead of manual acquire/release
            self.total_requests += 1
            self.decision_counts[decision] += 1
            self.latencies.append(latency)

    def get_p95_latency(self):
        with self.lock:
            if not self.latencies:
                return 0.0
            sorted_lat = list(self.latencies)  # Create a copy to avoid modifying while sorting
            sorted_lat.sort()
            idx = int(0.95 * len(sorted_lat)) - 1
            return sorted_lat[max(idx, 0)]

    def get_metrics(self):
        with self.lock:
            return {
                "total_requests": self.total_requests,
                "decision_counts": dict(self.decision_counts),
                "p95_latency_ms": round(self.get_p95_latency() * 1000, 2)
            }

metrics = Metrics()

async def metrics_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    latency = time.time() - start
    decision = response.headers.get("X-Decision", "unknown")
    metrics.record(decision, latency)
    return response