
# """
# Custom admin panel views (no Django admin). Every page is protected by role_required.
# """
# from datetime import timedelta

# from django.contrib import messages
# from django.contrib.auth import get_user_model
# from django.core.paginator import Paginator
# from django.db.models import Avg, Count, Q
# from django.db.models.functions import TruncDate, TruncHour, TruncMinute
# from django.shortcuts import get_object_or_404, redirect, render
# from django.utils import timezone
# from django.views.decorators.http import require_POST

# from analytics.models import ActivityLog, APIRequestLog
# from applications.models import Application
# from content.models import Category, Post
# from notifications.models import Notification

# from .forms import ApplicationForm, CategoryForm, NotificationForm, PostForm, UserForm
# from .permissions import ADMIN, STAFF, role_required

# User = get_user_model()


# # ---------- helpers ----------
# def is_scoped(user):
#     return getattr(user, 'role', '') == 'content_manager' and user.application_id


# def app_scope(qs, user):
#     """Content managers only see rows of their own application."""
#     return qs.filter(application_id=user.application_id) if is_scoped(user) else qs


# def scope_apps(user):
#     return app_scope(Application.objects.all(), user) if not is_scoped(user) else Application.objects.filter(pk=user.application_id)


# def paginate(request, qs, per=20):
#     return Paginator(qs, per).get_page(request.GET.get('page'))


# def form_errors(request, form):
#     for field, errs in form.errors.items():
#         for e in errs:
#             messages.error(request, e if field == '__all__' else f"{field.replace('_', ' ').title()}: {e}")


# def daily(qs, field, days):
#     """Return (labels, counts) with one value per day, including days that have zero rows."""
#     start = timezone.localdate() - timedelta(days=days - 1)
#     found = {r['d']: r['n'] for r in qs.filter(**{f'{field}__date__gte': start})
#              .annotate(d=TruncDate(field)).values('d').annotate(n=Count('id')).values('d', 'n')}
#     dates = [start + timedelta(days=i) for i in range(days)]
#     return [d.strftime('%d %b') for d in dates], [found.get(d, 0) for d in dates]


# def notification_history(qs, limit=25):
#     rows = (qs.annotate(minute=TruncMinute('created_at'))
#             .values('title', 'application__name', 'minute')
#             .annotate(total=Count('id'), read=Count('id', filter=Q(is_read=True)))
#             .order_by('-minute')[:limit])
#     return [dict(title=r['title'], app=r['application__name'], delivered=r['total'],
#                  read=round(100 * r['read'] / r['total']),
#                  sent=timezone.localtime(r['minute']).strftime('%d %b, %H:%M')) for r in rows]


# # ---------- generic create / update / delete ----------
# def make_crud(Model, Form, list_url, label, roles, scoped=False, on_save=None, protect=None):
#     def queryset(user):
#         qs = Model.objects.all()
#         return app_scope(qs, user) if scoped else qs

#     @role_required(*roles)
#     @require_POST
#     def create(request):
#         form = Form(request.POST, request.FILES, user=request.user)
#         if form.is_valid():
#             obj = form.save(commit=False)
#             if on_save:
#                 on_save(request, obj, True)
#             obj.save()
#             messages.success(request, f'{label} created.')
#         else:
#             form_errors(request, form)
#         return redirect(list_url)

#     @role_required(*roles)
#     @require_POST
#     def update(request, pk):
#         obj = get_object_or_404(queryset(request.user), pk=pk)
#         form = Form(request.POST, request.FILES, instance=obj, user=request.user)
#         if form.is_valid():
#             obj = form.save(commit=False)
#             if on_save:
#                 on_save(request, obj, False)
#             obj.save()
#             messages.success(request, f'{label} updated.')
#         else:
#             form_errors(request, form)
#         return redirect(list_url)

#     @role_required(*roles)
#     @require_POST
#     def delete(request, pk):
#         obj = get_object_or_404(queryset(request.user), pk=pk)
#         problem = protect(request, obj) if protect else None
#         if problem:
#             messages.error(request, problem)
#         else:
#             obj.delete()
#             messages.success(request, f'{label} deleted.')
#         return redirect(list_url)

#     return create, update, delete


# def post_hook(request, post, created):
#     if created:
#         post.author = request.user
#     if post.is_published and not post.published_at:
#         post.published_at = timezone.now()
#     elif not post.is_published:
#         post.published_at = None


# def protect_self(request, obj):
#     return 'You cannot delete your own account.' if obj == request.user else None


# application_create, application_update, application_delete = make_crud(Application, ApplicationForm, 'applications', 'Application', ADMIN)
# user_create, user_update, user_delete = make_crud(User, UserForm, 'users', 'User', ADMIN, protect=protect_self)
# category_create, category_update, category_delete = make_crud(Category, CategoryForm, 'categories', 'Category', STAFF, scoped=True)
# post_create, post_update, post_delete = make_crud(Post, PostForm, 'posts', 'Post', STAFF, scoped=True, on_save=post_hook)


# # ---------- small POST actions ----------
# @role_required(*ADMIN)
# @require_POST
# def application_regen(request, pk):
#     get_object_or_404(Application, pk=pk).regenerate_key()
#     messages.warning(request, 'New API key generated. Apps using the old key will stop working.')
#     return redirect('applications')


# @role_required(*ADMIN)
# @require_POST
# def user_toggle(request, pk):
#     u = get_object_or_404(User, pk=pk)
#     if u == request.user:
#         messages.error(request, 'You cannot suspend your own account.')
#     else:
#         u.status = User.Status.SUSPENDED if u.status == User.Status.ACTIVE else User.Status.ACTIVE
#         u.save()
#         messages.success(request, f'{u.username} is now {u.get_status_display().lower()}.')
#     return redirect('users')


# @role_required(*STAFF)
# @require_POST
# def post_toggle(request, pk):
#     p = get_object_or_404(app_scope(Post.objects.all(), request.user), pk=pk)
#     p.is_published = not p.is_published
#     p.published_at = timezone.now() if p.is_published else None
#     p.save()
#     messages.success(request, f'Post {"published" if p.is_published else "moved to draft"}.')
#     return redirect('posts')


# @role_required(*STAFF)
# @require_POST
# def notification_send(request):
#     form = NotificationForm(request.POST, user=request.user)
#     if not form.is_valid():
#         form_errors(request, form)
#         return redirect('notifications')
#     d = form.cleaned_data
#     if d['target'] == 'all':
#         recipients = list(User.objects.filter(application=d['application'], status=User.Status.ACTIVE, role=User.Role.USER))
#     else:
#         r = d['recipient']
#         recipients = list(User.objects.filter(application=d['application']).filter(Q(email__iexact=r) | Q(username__iexact=r))[:1])
#     if not recipients:
#         messages.error(request, 'No matching users found in that application.')
#     else:
#         Notification.objects.bulk_create([
#             Notification(title=d['title'], message=d['message'], application=d['application'],
#                          sender=request.user, recipient=u) for u in recipients])
#         messages.success(request, f'Notification sent to {len(recipients)} user(s).')
#     return redirect('notifications')


# # ---------- pages ----------
# @role_required(*STAFF)
# def dashboard(request):
#     user = request.user
#     days = int(request.GET.get('range') or 30)
#     days = days if days in (7, 30, 90) else 30
#     app_id = str(user.application_id) if is_scoped(user) else (request.GET.get('app') or '')
#     role = request.GET.get('role') or ''
#     since = timezone.now() - timedelta(days=days)

#     users_qs, logs, api, notes = User.objects.all(), ActivityLog.objects.all(), APIRequestLog.objects.all(), Notification.objects.all()
#     if app_id:
#         users_qs, logs, api, notes = (users_qs.filter(application_id=app_id), logs.filter(application_id=app_id),
#                                       api.filter(application_id=app_id), notes.filter(application_id=app_id))
#     if role:
#         users_qs = users_qs.filter(role=role)

#     new_users = users_qs.filter(date_joined__gte=since).count()
#     active = logs.filter(created_at__gte=since).exclude(user=None).values('user').distinct().count()
#     sent = notes.filter(created_at__gte=since).count()
#     k = lambda label, value, icon, bg, color, note: dict(label=label, value=f'{value:,}', icon=icon, bg=bg, color=color, note=note)
#     labels, growth = daily(users_qs, 'date_joined', days)
#     _, logins = daily(logs.filter(action='login'), 'created_at', days)
#     _, api_counts = daily(api, 'created_at', days)

#     return render(request, 'dashboard/dashboard.html', {
#         'days': days, 'app_sel': app_id, 'role_sel': role, 'applications': scope_apps(user),
#         'kpis': [k('Total users', users_qs.count(), 'bi-people', '#eef2ff', '#4f46e5', f'+{new_users} in {days} days'),
#                  k('Active users', active, 'bi-activity', '#dcfce7', '#16a34a', f'Last {days} days'),
#                  k('Registrations today', users_qs.filter(date_joined__date=timezone.localdate()).count(), 'bi-person-plus', '#fef3c7', '#d97706', 'Since midnight'),
#                  k('Notifications sent', sent, 'bi-bell', '#fee2e2', '#dc2626', f'Last {days} days')],
#         'recent_users': [dict(name=u.get_full_name() or u.username, email=u.email, role=u.get_role_display(),
#                               app=u.application or '-', status=u.get_status_display())
#                          for u in users_qs.select_related('application').order_by('-date_joined')[:5]],
#         'recent_notifications': notification_history(notes, 3),
#         'api_logs': [dict(endpoint=l.endpoint, method=l.method, status=l.status_code, ms=l.response_time_ms) for l in api[:5]],
#         'chart_data': {'labels': labels, 'growth': growth, 'logins': logins, 'api': api_counts}})


# @role_required(*ADMIN)
# def applications(request):
#     apps = Application.objects.annotate(user_count=Count('users', distinct=True), post_count=Count('posts', distinct=True),
#                                         request_count=Count('request_logs', distinct=True)).order_by('name')
#     return render(request, 'dashboard/applications.html', {'apps': apps})


# @role_required(*ADMIN)
# def users(request):
#     qs = User.objects.select_related('application').order_by('-date_joined')
#     return render(request, 'dashboard/users.html', {'page_obj': paginate(request, qs), 'apps': Application.objects.all()})


# @role_required(*STAFF)
# def categories(request):
#     qs = app_scope(Category.objects.select_related('application').annotate(post_count=Count('posts')), request.user)
#     return render(request, 'dashboard/categories.html', {'page_obj': paginate(request, qs), 'apps': scope_apps(request.user)})


# @role_required(*STAFF)
# def posts(request):
#     qs = app_scope(Post.objects.select_related('category', 'author', 'application'), request.user)
#     cats = app_scope(Category.objects.select_related('application'), request.user)
#     return render(request, 'dashboard/posts.html', {'page_obj': paginate(request, qs), 'apps': scope_apps(request.user), 'cats': cats})


# @role_required(*STAFF)
# def notifications(request):
#     return render(request, 'dashboard/notifications.html', {
#         'history': notification_history(app_scope(Notification.objects.all(), request.user)),
#         'apps': scope_apps(request.user)})


# @role_required(*ADMIN)
# def activity_logs(request):
#     qs = ActivityLog.objects.select_related('user', 'application')
#     return render(request, 'dashboard/activity_logs.html', {'page_obj': paginate(request, qs, 25), 'apps': Application.objects.all()})


# @role_required(*ADMIN)
# def api_monitoring(request):
#     since = timezone.now() - timedelta(hours=24)
#     recent = APIRequestLog.objects.filter(created_at__gte=since)
#     total, errors = recent.count(), recent.filter(status_code__gte=400).count()
#     avg = recent.aggregate(a=Avg('response_time_ms'))['a'] or 0
#     per_hour = {r['h']: r for r in recent.annotate(h=TruncHour('created_at')).values('h')
#                 .annotate(n=Count('id'), e=Count('id', filter=Q(status_code__gte=400)))}
#     start = timezone.localtime(since).replace(minute=0, second=0, microsecond=0)
#     hours = [start + timedelta(hours=i) for i in range(25)]
#     top = APIRequestLog.objects.values('endpoint').annotate(c=Count('id')).order_by('-c')[:5]
#     s = lambda label, value, icon, bg, color: dict(label=label, value=value, icon=icon, bg=bg, color=color)
#     return render(request, 'dashboard/api_monitoring.html', {
#         'page_obj': paginate(request, APIRequestLog.objects.select_related('application'), 25),
#         'stats': [s('Requests (24h)', f'{total:,}', 'bi-arrow-left-right', '#eef2ff', '#4f46e5'),
#                   s('Avg response', f'{avg:.0f} ms', 'bi-speedometer2', '#dcfce7', '#16a34a'),
#                   s('Error rate', f'{(100 * errors / total) if total else 0:.1f}%', 'bi-exclamation-triangle', '#fee2e2', '#dc2626'),
#                   s('Active API keys', Application.objects.filter(is_active=True).count(), 'bi-key', '#fef3c7', '#d97706')],
#         'chart_data': {'hours': [h.strftime('%H:00') for h in hours],
#                        'requests': [per_hour.get(h, {}).get('n', 0) for h in hours],
#                        'errors': [per_hour.get(h, {}).get('e', 0) for h in hours],
#                        'endpoints': [t['endpoint'] for t in top], 'endpoint_counts': [t['c'] for t in top]}})


# @role_required(*ADMIN)
# def settings_page(request):
#     return render(request, 'dashboard/settings.html')


"""Custom admin panel views (no Django admin).

Layout of this file:
  1. Imports
  2. Small helper functions
  3. Applications  (list, create, update, delete, regenerate key)
  4. Users         (list, create, update, delete, suspend/activate)
  5. Categories    (list, create, update, delete)
  6. Posts         (list, create, update, delete, publish/unpublish)
  7. Notifications (page, send)
  8. Dashboard, Activity logs, API monitoring, Settings

Every view starts with @role_required(...), which decides who may open it.
Every create / update / delete view also has @require_POST, so it only accepts form submissions.
"""
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.db.models.functions import TruncDate, TruncHour, TruncMinute
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from analytics.models import ActivityLog, APIRequestLog
from applications.models import Application
from content.models import Category, Post
from notifications.models import Notification

from .forms import ApplicationForm, CategoryForm, NotificationForm, PostForm, UserForm
from .permissions import ADMIN, STAFF, role_required

User = get_user_model()


# =====================================================================
# 2. HELPERS
# =====================================================================
def is_scoped(user):
    """True for a content manager who belongs to one application."""
    return user.role == 'content_manager' and user.application_id is not None


def app_scope(queryset, user):
    """A content manager only sees rows of their own application. Admins see everything."""
    if is_scoped(user):
        return queryset.filter(application_id=user.application_id)
    return queryset


def apps_for(user):
    """Applications the user is allowed to choose in dropdowns."""
    if is_scoped(user):
        return Application.objects.filter(pk=user.application_id)
    return Application.objects.all()


def paginate(request, queryset, per_page=20):
    return Paginator(queryset, per_page).get_page(request.GET.get('page'))


def form_errors(request, form):
    """Turn form errors into red messages at the top of the page."""
    print('FORM ERRORS >>>', form.errors.as_json())      # temporary: delete this line once everything works
    for field, errors in form.errors.items():
        for error in errors:
            if field == '__all__':
                messages.error(request, error)
            else:
                messages.error(request, f"{field.replace('_', ' ').title()}: {error}")


def daily(queryset, field, days):
    """Count rows per day for the last `days` days. Days with no rows get 0."""
    start = timezone.localdate() - timedelta(days=days - 1)
    rows = (queryset.filter(**{f'{field}__date__gte': start})
            .annotate(d=TruncDate(field)).values('d').annotate(n=Count('id')))
    found = {row['d']: row['n'] for row in rows}

    dates = [start + timedelta(days=i) for i in range(days)]
    labels = [d.strftime('%d %b') for d in dates]
    counts = [found.get(d, 0) for d in dates]
    return labels, counts


def notification_history(queryset, limit=25):
    """Group notification rows (one per recipient) into one line per send."""
    rows = (queryset.annotate(minute=TruncMinute('created_at'))
            .values('title', 'application__name', 'minute')
            .annotate(total=Count('id'), read=Count('id', filter=Q(is_read=True)))
            .order_by('-minute')[:limit])
    history = []
    for r in rows:
        history.append({
            'title': r['title'],
            'app': r['application__name'],
            'delivered': r['total'],
            'read': round(100 * r['read'] / r['total']),
            'sent': timezone.localtime(r['minute']).strftime('%d %b, %H:%M'),
        })
    return history


# =====================================================================
# 3. APPLICATIONS  (admin only)
# =====================================================================
@role_required(*ADMIN)
def applications(request):
    apps = Application.objects.annotate(
        user_count=Count('users', distinct=True),
        post_count=Count('posts', distinct=True),
        request_count=Count('request_logs', distinct=True),
    ).order_by('name')
    return render(request, 'dashboard/applications.html', {'apps': apps})


@role_required(*ADMIN)
@require_POST
def application_create(request):
    form = ApplicationForm(request.POST, user=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, 'Application created.')
    else:
        form_errors(request, form)
    return redirect('applications')


@role_required(*ADMIN)
@require_POST
def application_update(request, pk):
    app = get_object_or_404(Application, pk=pk)
    form = ApplicationForm(request.POST, instance=app, user=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, 'Application updated.')
    else:
        form_errors(request, form)
    return redirect('applications')


@role_required(*ADMIN)
@require_POST
def application_delete(request, pk):
    app = get_object_or_404(Application, pk=pk)
    app.delete()
    messages.success(request, 'Application deleted.')
    return redirect('applications')


@role_required(*ADMIN)
@require_POST
def application_regen(request, pk):
    app = get_object_or_404(Application, pk=pk)
    app.regenerate_key()
    messages.warning(request, 'New API key generated. Apps using the old key will stop working.')
    return redirect('applications')


# =====================================================================
# 4. USERS  (admin only)
# =====================================================================
@role_required(*ADMIN)
def users(request):
    all_users = User.objects.select_related('application').order_by('-date_joined')
    return render(request, 'dashboard/users.html', {
        'page_obj': paginate(request, all_users),
        'apps': Application.objects.all(),
    })


@role_required(*ADMIN)
@require_POST
def user_create(request):
    form = UserForm(request.POST, user=request.user)
    if form.is_valid():
        form.save()                      # UserForm.save() hashes the password
        messages.success(request, 'User created.')
    else:
        form_errors(request, form)
    return redirect('users')


@role_required(*ADMIN)
@require_POST
def user_update(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = UserForm(request.POST, instance=user, user=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, 'User updated.')
    else:
        form_errors(request, form)
    return redirect('users')


@role_required(*ADMIN)
@require_POST
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user == request.user:             # safety rule: no deleting yourself
        messages.error(request, 'You cannot delete your own account.')
    else:
        user.delete()
        messages.success(request, 'User deleted.')
    return redirect('users')


@role_required(*ADMIN)
@require_POST
def user_toggle(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.error(request, 'You cannot suspend your own account.')
    else:
        if user.status == User.Status.ACTIVE:
            user.status = User.Status.SUSPENDED
        else:
            user.status = User.Status.ACTIVE
        user.save()
        messages.success(request, f'{user.username} is now {user.get_status_display().lower()}.')
    return redirect('users')


# =====================================================================
# 5. CATEGORIES  (admin and content manager)
# =====================================================================
@role_required(*STAFF)
def categories(request):
    rows = Category.objects.select_related('application').annotate(post_count=Count('posts'))
    rows = app_scope(rows, request.user)
    return render(request, 'dashboard/categories.html', {
        'page_obj': paginate(request, rows),
        'apps': apps_for(request.user),
    })


@role_required(*STAFF)
@require_POST
def category_create(request):
    form = CategoryForm(request.POST, user=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, 'Category created.')
    else:
        form_errors(request, form)
    return redirect('categories')


@role_required(*STAFF)
@require_POST
def category_update(request, pk):
    category = get_object_or_404(app_scope(Category.objects.all(), request.user), pk=pk)
    form = CategoryForm(request.POST, instance=category, user=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, 'Category updated.')
    else:
        form_errors(request, form)
    return redirect('categories')


@role_required(*STAFF)
@require_POST
def category_delete(request, pk):
    category = get_object_or_404(app_scope(Category.objects.all(), request.user), pk=pk)
    category.delete()
    messages.success(request, 'Category deleted.')
    return redirect('categories')


# =====================================================================
# 6. POSTS  (admin and content manager)
# =====================================================================
@role_required(*STAFF)
def posts(request):
    rows = Post.objects.select_related('category', 'author', 'application')
    rows = app_scope(rows, request.user)
    categories_for_form = app_scope(Category.objects.select_related('application'), request.user)
    return render(request, 'dashboard/posts.html', {
        'page_obj': paginate(request, rows),
        'apps': apps_for(request.user),
        'cats': categories_for_form,
    })


@role_required(*STAFF)
@require_POST
def post_create(request):
    form = PostForm(request.POST, request.FILES, user=request.user)   # FILES carries the image
    if form.is_valid():
        post = form.save(commit=False)       # build the post but do not save yet
        post.author = request.user           # the logged-in user is the author
        if post.is_published:
            post.published_at = timezone.now()
        post.save()
        messages.success(request, 'Post created.')
    else:
        form_errors(request, form)
    return redirect('posts')


@role_required(*STAFF)
@require_POST
def post_update(request, pk):
    post = get_object_or_404(app_scope(Post.objects.all(), request.user), pk=pk)
    form = PostForm(request.POST, request.FILES, instance=post, user=request.user)
    if form.is_valid():
        post = form.save(commit=False)
        if post.is_published and not post.published_at:
            post.published_at = timezone.now()       # goes live for the first time
        elif not post.is_published:
            post.published_at = None                 # moved back to draft
        post.save()
        messages.success(request, 'Post updated.')
    else:
        form_errors(request, form)
    return redirect('posts')


@role_required(*STAFF)
@require_POST
def post_delete(request, pk):
    post = get_object_or_404(app_scope(Post.objects.all(), request.user), pk=pk)
    post.delete()
    messages.success(request, 'Post deleted.')
    return redirect('posts')


@role_required(*STAFF)
@require_POST
def post_toggle(request, pk):
    post = get_object_or_404(app_scope(Post.objects.all(), request.user), pk=pk)
    post.is_published = not post.is_published
    post.published_at = timezone.now() if post.is_published else None
    post.save()
    messages.success(request, 'Post published.' if post.is_published else 'Post moved to draft.')
    return redirect('posts')


# =====================================================================
# 7. NOTIFICATIONS  (admin and content manager)
# =====================================================================
@role_required(*STAFF)
def notifications(request):
    rows = app_scope(Notification.objects.all(), request.user)
    return render(request, 'dashboard/notifications.html', {
        'history': notification_history(rows),
        'apps': apps_for(request.user),
    })


@role_required(*STAFF)
@require_POST
def notification_send(request):
    form = NotificationForm(request.POST, user=request.user)
    if not form.is_valid():
        form_errors(request, form)
        return redirect('notifications')

    data = form.cleaned_data
    app = data['application']

    # Work out who should receive it
    if data['target'] == 'all':
        recipients = User.objects.filter(application=app, status=User.Status.ACTIVE, role=User.Role.USER)
    else:
        text = data['recipient']
        recipients = User.objects.filter(application=app).filter(Q(email__iexact=text) | Q(username__iexact=text))[:1]

    recipients = list(recipients)
    if not recipients:
        messages.error(request, 'No matching users found in that application.')
        return redirect('notifications')

    # One Notification row per recipient, so each user can mark their own as read
    rows = [Notification(title=data['title'], message=data['message'], application=app,
                         sender=request.user, recipient=person) for person in recipients]
    Notification.objects.bulk_create(rows)
    messages.success(request, f'Notification sent to {len(recipients)} user(s).')
    return redirect('notifications')


# =====================================================================
# 8. DASHBOARD, LOGS, MONITORING, SETTINGS
# =====================================================================
@role_required(*STAFF)
def dashboard(request):
    user = request.user

    # Filters from the URL (?range=30&app=1&role=user)
    days = int(request.GET.get('range') or 30)
    if days not in (7, 30, 90):
        days = 30
    app_id = str(user.application_id) if is_scoped(user) else (request.GET.get('app') or '')
    role = request.GET.get('role') or ''
    since = timezone.now() - timedelta(days=days)

    # Start with everything, then narrow it down
    users_qs = User.objects.all()
    logs = ActivityLog.objects.all()
    api = APIRequestLog.objects.all()
    notes = Notification.objects.all()
    if app_id:
        users_qs = users_qs.filter(application_id=app_id)
        logs = logs.filter(application_id=app_id)
        api = api.filter(application_id=app_id)
        notes = notes.filter(application_id=app_id)
    if role:
        users_qs = users_qs.filter(role=role)

    # KPI numbers
    new_users = users_qs.filter(date_joined__gte=since).count()
    active_users = logs.filter(created_at__gte=since).exclude(user=None).values('user').distinct().count()
    sent = notes.filter(created_at__gte=since).count()
    today_users = users_qs.filter(date_joined__date=timezone.localdate()).count()

    def kpi(label, value, icon, bg, color, note):
        return {'label': label, 'value': f'{value:,}', 'icon': icon, 'bg': bg, 'color': color, 'note': note}

    kpis = [
        kpi('Total users', users_qs.count(), 'bi-people', '#eef2ff', '#4f46e5', f'+{new_users} in {days} days'),
        kpi('Active users', active_users, 'bi-activity', '#dcfce7', '#16a34a', f'Last {days} days'),
        kpi('Registrations today', today_users, 'bi-person-plus', '#fef3c7', '#d97706', 'Since midnight'),
        kpi('Notifications sent', sent, 'bi-bell', '#fee2e2', '#dc2626', f'Last {days} days'),
    ]

    # Chart data
    labels, growth = daily(users_qs, 'date_joined', days)
    _, logins = daily(logs.filter(action='login'), 'created_at', days)
    _, api_counts = daily(api, 'created_at', days)

    # Small tables
    recent_users = []
    for u in users_qs.select_related('application').order_by('-date_joined')[:5]:
        recent_users.append({'name': u.get_full_name() or u.username, 'email': u.email,
                             'role': u.get_role_display(), 'app': u.application or '-',
                             'status': u.get_status_display()})
    api_rows = [{'endpoint': l.endpoint, 'method': l.method, 'status': l.status_code, 'ms': l.response_time_ms}
                for l in api[:5]]

    return render(request, 'dashboard/dashboard.html', {
        'days': days, 'app_sel': app_id, 'role_sel': role,
        'applications': apps_for(user),
        'kpis': kpis,
        'recent_users': recent_users,
        'recent_notifications': notification_history(notes, 3),
        'api_logs': api_rows,
        'chart_data': {'labels': labels, 'growth': growth, 'logins': logins, 'api': api_counts},
    })


@role_required(*ADMIN)
def activity_logs(request):
    rows = ActivityLog.objects.select_related('user', 'application')
    return render(request, 'dashboard/activity_logs.html', {
        'page_obj': paginate(request, rows, 25),
        'apps': Application.objects.all(),
    })


@role_required(*ADMIN)
def api_monitoring(request):
    since = timezone.now() - timedelta(hours=24)
    recent = APIRequestLog.objects.filter(created_at__gte=since)

    total = recent.count()
    errors = recent.filter(status_code__gte=400).count()
    avg_ms = recent.aggregate(a=Avg('response_time_ms'))['a'] or 0
    error_rate = (100 * errors / total) if total else 0

    # Requests and errors for each of the last 24 hours
    per_hour = {}
    for r in (recent.annotate(h=TruncHour('created_at')).values('h')
              .annotate(n=Count('id'), e=Count('id', filter=Q(status_code__gte=400)))):
        per_hour[r['h']] = r
    first_hour = timezone.localtime(since).replace(minute=0, second=0, microsecond=0)
    hours = [first_hour + timedelta(hours=i) for i in range(25)]

    top = APIRequestLog.objects.values('endpoint').annotate(c=Count('id')).order_by('-c')[:5]

    def stat(label, value, icon, bg, color):
        return {'label': label, 'value': value, 'icon': icon, 'bg': bg, 'color': color}

    return render(request, 'dashboard/api_monitoring.html', {
        'page_obj': paginate(request, APIRequestLog.objects.select_related('application'), 25),
        'stats': [
            stat('Requests (24h)', f'{total:,}', 'bi-arrow-left-right', '#eef2ff', '#4f46e5'),
            stat('Avg response', f'{avg_ms:.0f} ms', 'bi-speedometer2', '#dcfce7', '#16a34a'),
            stat('Error rate', f'{error_rate:.1f}%', 'bi-exclamation-triangle', '#fee2e2', '#dc2626'),
            stat('Active API keys', Application.objects.filter(is_active=True).count(), 'bi-key', '#fef3c7', '#d97706'),
        ],
        'chart_data': {
            'hours': [h.strftime('%H:00') for h in hours],
            'requests': [per_hour.get(h, {}).get('n', 0) for h in hours],
            'errors': [per_hour.get(h, {}).get('e', 0) for h in hours],
            'endpoints': [t['endpoint'] for t in top],
            'endpoint_counts': [t['c'] for t in top],
        },
    })


@role_required(*ADMIN)
def settings_page(request):
    return render(request, 'dashboard/settings.html')