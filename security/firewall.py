SQL_INJECTION_INDICATORS = ["union", "select", "insert", "drop", "alter", ";", "`", "'"]
XSS_INDICATORS = ["<script>", "<iframe>", "%3Cscript%3E", "%3Ciframe%3E"]
PATH_TRAVERSAL_INDICATORS = ["../", "..", "%2e%2e%2f", "%2e%2e/", "..%2f"]


def detect_attack(request):

    query_string = request.query_string.decode('utf-8').lower()
    path = request.path.lower()

    for indicator in SQL_INJECTION_INDICATORS:
        if indicator in query_string or indicator in path:
            return "SQL Injection"

    for indicator in XSS_INDICATORS:
        if indicator in query_string or indicator in path:
            return "XSS"

    for indicator in PATH_TRAVERSAL_INDICATORS:
        if indicator in query_string or indicator in path:
            return "Path Traversal"

    return None
