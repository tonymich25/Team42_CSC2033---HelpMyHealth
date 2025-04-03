from functools import wraps
from flask import flash, redirect, url_for, request
from flask_login import current_user


def allow_roles(roles=None):
    roles = roles or []

    def decorator(func):
        @wraps(func)
        def wrapped(*args, **kwargs):
            user_role = getattr(current_user, "role", None)

            if roles and user_role not in roles:

                #uncomment when the security stuff is made
                #log_unauthorised_role_access(user=current_user, requested_url=request.url)
                flash("You do not have permission to access this page.", category="danger")
                return redirect(url_for('errors.forbidden'))

            return func(*args, **kwargs)

        return wrapped

    return decorator
