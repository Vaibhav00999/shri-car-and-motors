from functools import wraps

from flask import abort, flash, g, redirect, request, session, url_for

from .models import Role, User


def load_current_user():
    user_id = session.get("user_id")
    g.user = User.query.get(user_id) if user_id else None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not g.get("user"):
            flash("Please sign in to continue.", "error")
            return redirect(url_for("auth.login", next=request.full_path))
        return view(*args, **kwargs)

    return wrapped


def roles_required(*roles: Role | str):
    allowed = {role.value if isinstance(role, Role) else role for role in roles}

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not g.get("user"):
                flash("Please sign in to continue.", "error")
                return redirect(url_for("auth.login"))
            if g.user.role not in allowed:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator


def can_manage_inventory(user: User) -> bool:
    return bool(user and user.role in {Role.ADMIN.value, Role.DEALER.value})
