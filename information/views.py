"""
    views.py

    Provides view functions for routes related to the information page.
    This module provides functionality for accessing the information page.
"""

# pylint: disable=too-few-public-methods

from flask import Blueprint, render_template
from flask_login import login_required

information_bp = Blueprint('information', __name__, template_folder='templates')


@information_bp.route('/information')
@login_required
def information():
    """
    This function is the route for the information page.
    The information page contains facts about UNSDG Goal 3.4
    and the importance of maintaining health and fitness.

    :return: A render of the information page.
    """
    return render_template('information/info.html')
