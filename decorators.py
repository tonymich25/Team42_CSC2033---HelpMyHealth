"""
    decorators.py

    Provides functionality for the decorator that enforces role based access.
    This module provides a decorator that utilises a wrapper function in order to check if the
    given role is part of the given list of roles and if it is then allows access to the provided
    function.
"""

from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user


def allow_roles(roles=None):
    """
        Restricts access based on user access role

        :parameter roles: List of allowed roles
        :return: A decorator used to restrict access based on role
    """
    roles = roles or []

    def decorator(func):
        """
            Decorator that checks user role and restricts access if necessary

            :parameter func: The function that needs decorating
            :returns: Wrapped function that uses role based access control
        """
        @wraps(func)
        def wrapped(*args, **kwargs):
            """
                Wrapper function that checks if the current user's role is one of the allowed roles

                :parameter args: Positional arguments
                :parameter kwargs: Keyword arguments
                :returns: The given function if the role is
                allowed or the forbidden page if it is not
            """
            user_role = getattr(current_user, "role", None)

            if roles and user_role not in roles:

                #uncomment when the security stuff is made
                #log_unauthorised_role_access(user=current_user, requested_url=request.url)
                flash("You do not have permission to access this page.", category="danger")
                return redirect(url_for('errors.forbidden'))

            return func(*args, **kwargs)

        return wrapped

    return decorator
