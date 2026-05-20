"""Tests for APIMonitor."""
from monitor import APIMonitor, Endpoint


def test_init():
    m = APIMonitor()
    assert m.endpoints == []
    assert m.history == []


def test_add_endpoint():
    m = APIMonitor()
    m.add_endpoint("test", "https://example.com")
    assert len(m.endpoints) == 1
    assert m.endpoints[0].name == "test"
    assert m.endpoints[0].url == "https://example.com"


def test_add_endpoint_with_options():
    m = APIMonitor()
    m.add_endpoint("api", "https://x.com/v1", method="POST", timeout=5, expected_status=201)
    ep = m.endpoints[0]
    assert ep.method == "POST"
    assert ep.timeout == 5
    assert ep.expected_status == 201


def test_uptime_no_data():
    m = APIMonitor()
    m.add_endpoint("test", "https://example.com")
    uptime = m.uptime("test")
    assert uptime is None


def test_get_history_empty():
    m = APIMonitor()
    history = m.get_history()
    assert history == []
