from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

ADMIN = ('admin',)
STAFF = ('admin', 'content_manager', 'user')


def role_required(*roles):
    """Allow superusers and users whose role is in 'roles'; everyone else gets a 403 page."""
    def decorator(view):
        @login_required
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            u = request.user
            if u.is_superuser or getattr(u, 'role', '') in roles:
                return view(request, *args, **kwargs)
            raise PermissionDenied
        return wrapper
    return decorator
