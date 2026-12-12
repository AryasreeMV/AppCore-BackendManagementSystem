from .models import ActivityLog


def client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')       # set by hosting services
    return forwarded.split(',')[0].strip() if forwarded else request.META.get('REMOTE_ADDR')


def log_activity(request, action, user=None, detail=''):
    """Save one row in the activity log."""
    app = getattr(request, 'application', None) or (user.application if user else None)
    ActivityLog.objects.create(
        user=user, application=app, action=action,
        ip_address=client_ip(request), detail=detail)