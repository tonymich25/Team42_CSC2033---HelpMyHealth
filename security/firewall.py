"""
    firewall.py

    Provides a firewall from potential attacks.
    This module provides a method for detecting an attack and responding appropriately.
"""

from urllib.parse import unquote

# Declaring the indicators for the different attacks
SQL_INJECTION_INDICATORS = ["union", "select", "insert", "drop", "alter", ";", "`", "'"]
XSS_INDICATORS = ["<script>", "<iframe>", "%3Cscript%3E", "%3Ciframe%3E"]
PATH_TRAVERSAL_INDICATORS = ["../", "..", "%2e%2e%2f", "%2e%2e/", "..%2f"]


def detect_attack(request):
    """
    This function analyzes the request's query string and path to detect potential
    security attacks in the query string or URL path.

    :param request:
    :return: A string indicating type of attack if an attack is detected.
             None otherwise.
    """

    query_string = unquote(request.query_string.decode('utf-8')).lower()
    path = unquote(request.path).lower()

    # Detecting SQL injection
    for indicator in SQL_INJECTION_INDICATORS:
        if indicator in query_string or indicator in path:
            return "SQL Injection"

    # Detecting XSS attack
    for indicator in XSS_INDICATORS:
        if indicator in query_string or indicator in path:
            return "XSS"

    # Detecting a path traversal attack
    for indicator in PATH_TRAVERSAL_INDICATORS:
        if indicator in query_string or indicator in path:
            return "Path Traversal"

    return None
