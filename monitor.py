"""
API Monitor - Simple health checker for multiple API endpoints.
"""
import time
import httpx
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Endpoint:
    name: str
    url: str
    method: str = "GET"
    headers: dict = field(default_factory=dict)
    timeout: int = 10
    expected_status: int = 200


@dataclass
class CheckResult:
    endpoint: str
    status: str  # up, down, timeout
    status_code: Optional[int]
    latency_ms: int
    error: Optional[str]
    timestamp: float


class APIMonitor:
    """Monitor multiple API endpoints and track uptime."""

    def __init__(self):
        self.endpoints = []
        self.history = []

    def add_endpoint(self, name, url, method="GET", headers=None, timeout=10, expected_status=200):
        """Register an endpoint to monitor."""
        self.endpoints.append(Endpoint(
            name=name,
            url=url,
            method=method,
            headers=headers or {},
            timeout=timeout,
            expected_status=expected_status,
        ))

    def check_all(self):
        """Check all registered endpoints."""
        results = []
        for ep in self.endpoints:
            result = self._check_one(ep)
            results.append(result)
            self.history.append(result)
        return results

    def _check_one(self, ep: Endpoint) -> CheckResult:
        """Check a single endpoint."""
        start = time.time()
        try:
            with httpx.Client(timeout=ep.timeout) as client:
                r = client.request(ep.method, ep.url, headers=ep.headers)
                latency = int((time.time() - start) * 1000)
                
                if r.status_code == ep.expected_status:
                    status = "up"
                    error = None
                else:
                    status = "down"
                    error = f"Expected {ep.expected_status}, got {r.status_code}"
                
                return CheckResult(
                    endpoint=ep.name,
                    status=status,
                    status_code=r.status_code,
                    latency_ms=latency,
                    error=error,
                    timestamp=time.time(),
                )
        except httpx.TimeoutException:
            latency = int((time.time() - start) * 1000)
            return CheckResult(
                endpoint=ep.name,
                status="timeout",
                status_code=None,
                latency_ms=latency,
                error="Request timeout",
                timestamp=time.time(),
            )
        except Exception as e:
            latency = int((time.time() - start) * 1000)
            return CheckResult(
                endpoint=ep.name,
                status="down",
                status_code=None,
                latency_ms=latency,
                error=str(e),
                timestamp=time.time(),
            )

    def uptime(self, endpoint_name, window_seconds=3600):
        """Calculate uptime % for an endpoint in the last N seconds."""
        cutoff = time.time() - window_seconds
        recent = [h for h in self.history if h.endpoint == endpoint_name and h.timestamp >= cutoff]
        if not recent:
            return None
        up_count = sum(1 for r in recent if r.status == "up")
        return (up_count / len(recent)) * 100

    def get_history(self, endpoint_name=None, limit=100):
        """Get recent check history."""
        if endpoint_name:
            filtered = [h for h in self.history if h.endpoint == endpoint_name]
            return filtered[-limit:]
        return self.history[-limit:]


if __name__ == "__main__":
    monitor = APIMonitor()
    monitor.add_endpoint("google", "https://www.google.com")
    monitor.add_endpoint("openai", "https://api.openai.com/v1/models", headers={"Authorization": "Bearer fake"}, expected_status=401)
    
    results = monitor.check_all()
    for r in results:
        print(f"{r.endpoint}: {r.status} ({r.latency_ms}ms)")
