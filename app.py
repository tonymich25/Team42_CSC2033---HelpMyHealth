"""
    app.py

    Provides primary functionality for the application.
    This module provides functionality for the firewall, routes the index and runs the app.
"""

from config import app
from flask import render_template, request
from security.firewall import detect_attack


@app.before_request
def firewall():
    """
       Checks each request for an attack and renders the attack page if one is detected

       :return: A render of the attack detected page.
    """
    attack_type = detect_attack(request)
    if attack_type:
        return render_template('security/attack_detected.html',
                               attack_type=attack_type), 403



@app.route('/')
def index():
    """
       This function is the route for displaying the index page.

       :return: A render of the index page.
    """
    return render_template('home/index.html')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, ssl_context=("certificates/cert.pem",
                                                    "certificates/key.pem"))
