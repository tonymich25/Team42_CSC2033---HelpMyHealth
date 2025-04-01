from flask import Blueprint, render_template
from flask_limiter import RateLimitExceeded

security_bp = Blueprint('security', __name__)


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
