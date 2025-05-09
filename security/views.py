"""
    views.py

    Provides view functions for routes related to security.
    This module provides functionality for the security page, each error handler, logging security
    events and HTTP security headers.
"""
import random

# pylint: disable=unused-argument

from flask import Blueprint, render_template, request
from flask_login import login_required
from sqlalchemy import asc

from config import db, SecurityLog, Log, User
from decorators import allow_roles

# Declaring the security page blueprint
security_bp = Blueprint('security', __name__)


@security_bp.route('/security')
@allow_roles('sec_admin')
@login_required
def security():
    # Get current page numbers
    reg_page = request.args.get('reg_page', 1, type=int)
    sec_page = request.args.get('sec_page', 1, type=int)
    # Entries per page
    per_page = 15
    # Paginate both logs
    registration_logs = Log.query.order_by(asc('id')).paginate(page=reg_page,
                                                               per_page=per_page, error_out=False)
    sec_logs = SecurityLog.query.order_by(asc('id')).paginate(page=sec_page,
                                                              per_page=per_page, error_out=False)
    # Preload security logs
    preload_security_logs()

    return render_template('security/security.html',
                           registration_logs=registration_logs, sec_logs=sec_logs,
                           reg_page=reg_page, sec_page=sec_page)


def log_security_event(user, event_type, description, security_type):
    """
    This function is called every time a security log needs to be generated.
    It logs a security-related event into the database
    every time a significant security event occurs,
    and stores information about the event

    :param user: user responsible
    :param event_type: Successful Login, Failed Login
    :param description: description of the event
    :param security_type: INFO, WARNING
    :return: None
    """
    log = SecurityLog(
        user_id=user.id,
        event_type=event_type, # Successful Login, Failed Login
        description=description,
        type=security_type, # INFO, WARNING
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()


def preload_security_logs(num_logs=40):
    # Make no more than 40 logs
    if SecurityLog.query.count() > 39:
        return

    user = User.query.first()
    # Example event types
    event_types = ['Successful Login', 'Failed Login', 'Password Change', 'Account Locked']
    security_types = ['INFO', 'WARNING']

    # Create logs, add them to DB and commit
    for i in range(num_logs):
        log = SecurityLog(
            user_id=user.id,
            event_type=random.choice(event_types),
            description=f"Test event {i + 1}",
            type=random.choice(security_types),
            ip_address=f"192.168.1.{random.randint(1, 254)}"
        )
        db.session.add(log)
    db.session.commit()


def security_headers(response):
    """
    This function adds HTTP security headers to the response to secure
    the content and interactions between server and browser.

    :param response: The HTTP response object.
    :return: The modified response object with added security headers.
    """
    response.headers['Content-Security-Policy'] = """
        default-src 'self'; 
        script-src 'self' https://www.google.com/recaptcha/ 
        https://www.gstatic.com https://cdn.jsdelivr.net; 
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
    """
    This function informs the user of a 400 Bad Request error.

    :param error: The error object that contains details about the 400 error.
    :return: A tuple containing the rendered error page and the HTTP status code 400.
    """
    return render_template("errors/400.html"), 400


@security_bp.app_errorhandler(401)
def unauthorised_error(error):
    """
    This function informs the user of a 401 Unauthorised error.

    :param error: The error object that contains details about the 401 error.
    :return: A tuple containing the rendered error page and the HTTP status code 401.
    """
    return render_template("errors/401.html"), 401


@security_bp.app_errorhandler(404)
def not_found_error(error):
    """
    This function informs the user of a 404 Not Found error.

    :param error: The error object that contains details about the 404 error.
    :return: A tuple containing the rendered error page and the HTTP status code 404.
    """
    return render_template("errors/404.html"), 404


@security_bp.app_errorhandler(429)
def ratelimit_error(error):
    """
    This function informs the user of a 429 Rate Limit error.

    :param error: The error object that contains details about the 429 error.
    :return: A tuple containing the rendered error page and the HTTP status code 429.
    """
    return render_template("errors/429.html"), 429


@security_bp.app_errorhandler(500)
def internal_server_error(error):
    """
    This function informs the user of a 500 Internal Server error.

    :param error: The error object that contains details about the 500 error.
    :return: A tuple containing the rendered error page and the HTTP status code 500.
    """
    return render_template("errors/500.html"), 500


@security_bp.app_errorhandler(501)
def not_implemented_error(error):
    """
    This function informs the user of a 501 Not Implemented error.

    :param error: The error object that contains details about the 501 error.
    :return: A tuple containing the rendered error page and the HTTP status code 501.
    """
    return render_template("errors/501.html"), 501
