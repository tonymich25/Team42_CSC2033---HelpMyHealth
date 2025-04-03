from flask import Blueprint, render_template
from flask_limiter import RateLimitExceeded

security_bp = Blueprint('security', __name__)


def add_security_headers(response):
    response.headers['Content-Security-Policy'] = """
        default-src 'self'; 
        script-src 'self' https://www.google.com/recaptcha/ https://www.gstatic.com https://cdn.jsdelivr.net; 
        style-src 'self' https://fonts.googleapis.com https://cdn.jsdelivr.net; 
        font-src 'self' https://fonts.gstatic.com; 
        img-src 'self'; 
        connect-src 'self' # add external api's here
        object-src 'none';  
    """
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['Feature-Policy'] = "geolocation 'self'; microphone 'none'; camera 'none'"

    return response


@security_bp.app_errorhandler(400)
def bad_request_error(error):
    return render_template("errors/400.html"), 400


@security_bp.app_errorhandler(401)
def unauthorised_error(error):
    return render_template("errors/401.html"), 401


@security_bp.app_errorhandler(404)
def not_found_error(error):
    return render_template("errors/404.html"), 404


@security_bp.app_errorhandler(429)
def ratelimit_error(error: RateLimitExceeded):
    return render_template("errors/429.html"), 429


@security_bp.app_errorhandler(500)
def internal_server_error(error):
    return render_template("errors/500.html"), 500


@security_bp.app_errorhandler(501)
def not_implemented_error(error):
    return render_template("errors/501.html"), 501
