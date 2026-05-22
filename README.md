# API Monitor

Simple health checker for multiple API endpoints. Tracks uptime and latency.

## Why?

When you depend on external APIs (OpenAI, MiMo, payment gateways), you need to know when they're down. This monitors them and tracks uptime %.

## Install

```bash
pip install -r requirements.txt
```

## Usage

```python
from monitor import APIMonitor

monitor = APIMonitor()
monitor.add_endpoint("openai", "https://api.openai.com/v1/models")
monitor.add_endpoint("mimo", "https://token-plan-sgp.xiaomimimo.com/v1/models")

# Check once
results = monitor.check_all()
for r in results:
    print(f"{r.endpoint}: {r.status} ({r.latency_ms}ms)")

# Check uptime over last hour
uptime = monitor.uptime("openai", window_seconds=3600)
print(f"OpenAI uptime: {uptime:.1f}%")
```

## Features

- Multi-endpoint monitoring
- Configurable timeout and expected status
- Latency tracking
- Uptime calculation over time windows
- Check history storage

## Use Cases

- Monitor LLM API availability
- Track payment gateway uptime
- Alert on service degradation
- SLA compliance reporting

## License

MIT
