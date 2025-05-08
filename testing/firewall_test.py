"""
    firewall_test.py

    Provides tests for the firewall.
"""

from types import SimpleNamespace
import pytest
from security.firewall import detect_attack


def make_request(query_string: str, path: str):
    """Helper to create a mock request object."""
    return SimpleNamespace(query_string=query_string.encode('utf-8'), path=path)


# SQL Injection tests
@pytest.mark.parametrize("query,path", [
    ("?id=1 union select password from users", "/home"),
    ("", "/products/drop-table"),
    ("?query='", "/"),
    ("?cmd=insert", "/"),
    ("", "/admin/alter`"),
    ("?end=;", "/home"),
])
def test_detect_sql_injection(query, path):
    """Test detection of SQL injection patterns."""
    req = make_request(query, path)
    assert detect_attack(req) == "SQL Injection"


# XSS tests
@pytest.mark.parametrize("query,path", [
    ("?comment=<script>alert(1)</script>", "/"),
    ("", "/profile/<iframe>"),
    ("?code=%3Cscript%3Ealert%281%29%3C%2Fscript%3E", "/"),
    ("?load=%3Ciframe%3E", "/"),
])
def test_detect_xss(query, path):
    """Test detection of XSS patterns."""
    req = make_request(query, path)
    assert detect_attack(req) == "XSS"


# Path Traversal tests
@pytest.mark.parametrize("query,path", [
    ("?file=../../etc/passwd", "/"),
    ("?path=%2e%2e%2fconfig", "/"),
    ("", "/..%2fadmin/config"),
    ("", "/files/.."),
])
def test_detect_path_traversal(query, path):
    """Test detection of path traversal patterns."""
    req = make_request(query, path)
    assert detect_attack(req) == "Path Traversal"


# Mixed/ambiguous inputs that should match only one attack type
@pytest.mark.parametrize("query,path,expected", [
    ("?q=<script>drop table users</script>", "/", "SQL Injection"),
    ("?q=../select", "/", "SQL Injection"),
    ("?input=..%2f<script>", "/", "XSS"),
])
def test_detect_mixed_indicators(query, path, expected):
    """Test mixed indicators to ensure order of detection is respected."""
    req = make_request(query, path)
    assert detect_attack(req) == expected


# Negative test: no attack indicators
@pytest.mark.parametrize("query,path", [
    ("?user=admin", "/login"),
    ("", "/about"),
    ("?q=hello", "/products/view"),
])
def test_no_attack_detected(query, path):
    """Test benign requests that should not trigger detection."""
    req = make_request(query, path)
    assert detect_attack(req) is None


# Edge cases: empty inputs
def test_empty_inputs():
    """Test detection function with completely empty query and path."""
    req = make_request("", "")
    assert detect_attack(req) is None


# Case insensitivity check
def test_case_insensitivity():
    """Ensure detection is case-insensitive."""
    req = make_request("?Q=<ScRiPt>", "/")
    assert detect_attack(req) == "XSS"


# Unicode or unexpected encodings
def test_unusual_encoding():
    """Test robustness against weird encodings that decode to known indicators."""
    req = make_request("?a=%3cScRipT%3e", "/")
    assert detect_attack(req) == "XSS"
