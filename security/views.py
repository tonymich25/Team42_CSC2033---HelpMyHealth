from flask import Blueprint, render_template, request
from flask_limiter import RateLimitExceeded
from flask_login import current_user, login_required
from sqlalchemy import asc

from config import db, SecurityLog, Log

security_bp = Blueprint('security', __name__)


@security_bp.route('/security')
@login_required
#@roles_required('sec_admin')
def security():
    # Get current page numbers
    reg_page = request.args.get('reg_page', 1, type=int)
    sec_page = request.args.get('sec_page', 1, type=int)
    # Entries per page
    per_page = 25
    # Paginate both logs
    registration_logs = Log.query.order_by(asc('id')).paginate(page=reg_page, per_page=per_page, error_out=False)
    sec_logs = SecurityLog.query.order_by(asc('id')).paginate(page=sec_page, per_page=per_page, error_out=False)

    return render_template('security/security.html', registration_logs=registration_logs, sec_logs=sec_logs, reg_page=reg_page, sec_page=sec_page)


# Method is called everytime a security log needs to be generated
def log_security_event(user, event_type, description, type):
    log = SecurityLog(
        user_id=user.id,
        event_type=event_type, # Successful Login, Failed Login
        description=description,
        type=type, # INFO, WARNING
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()


def security_headers(response):
    response.headers['Content-Security-Policy'] = """
        default-src 'self'; 
        script-src 'self' https://www.google.com/recaptcha/ https://www.gstatic.com https://cdn.jsdelivr.net; 
        style-src 'self' https://fonts.googleapis.com https://cdn.jsdelivr.net; 
        font-src 'self' https://fonts.gstatic.com; 
        img-src 'self'; 
        connect-src 'self';
        frame-ancestors 'none'; 
        object-src 'none';  
        upgrade-insecure-requests;
        base-uri 'none';
    """
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains; preload'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['Permissions-Policy'] = "geolocation=(self), microphone=(), camera=()"
    response.headers['Cross-Origin-Opener-Policy'] = 'same-origin'
    response.headers['Cross-Origin-Embedder-Policy'] = 'require-corp'
    response.headers['Cross-Origin-Resource-Policy'] = 'same-origin'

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
