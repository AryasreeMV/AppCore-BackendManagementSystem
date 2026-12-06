# from rest_framework import generics
# from .models import Category
# from .serializers import CategorySerializer

# # class CategoryListCreateView(generics.ListCreateAPIView):
# #     queryset = Category.objects.all()
# #     serializer_class = CategorySerializer

# # class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
# #     queryset = Category.objects.all()
# #     serializer_class = CategorySerializer


# from django.shortcuts import render

# def dashboard(request):
#     return render(request, "dashboard.html", {"active_page": "dashboard"})

# def applications(request):
#     return render(request, "applications.html", {"active_page": "applications"})

# def users(request):
#     return render(request, "users.html", {"active_page": "users"})

# def categories(request):
#     return render(request, "categories.html", {"active_page": "categories"})

# def posts(request):
#     return render(request, "posts.html", {"active_page": "posts"})

# def notifications(request):
#     return render(request, "notifications.html", {"active_page": "notifications"})

# def activity_logs(request):
#     return render(request, "activity_logs.html", {"active_page": "activity_logs"})

# def api_monitoring(request):
#     return render(request, "api_monitoring.html", {"active_page": "api_monitoring"})

# def settings_page(request):
#     return render(request, "settings.html", {"active_page": "settings"})

# """UI views with SAMPLE data so every page renders today.
# Replace each sample list with real ORM queries as you build the models,
# and add role checks (e.g. a decorator that allows only admin / content_manager)."""
# from django.contrib.auth.decorators import login_required
# from django.shortcuts import render


# def rows(keys, *data):
#     return [dict(zip(keys.split(), r)) for r in data]


# def page(template, **ctx):
#     @login_required
#     def view(request):
#         return render(request, template, ctx)
#     return view


# APPS = rows('name platform status users requests posts key',
#     ('FitTrack', 'Flutter - Android + iOS', 'Active', '1,204', '48.2k', 32, 'ak_live_9f3a1c7e52b0'),
#     ('ShopEase', 'Flutter - Android', 'Active', '860', '31.7k', 18, 'ak_live_41d8be07a6c3'),
#     ('NewsHub', 'Flutter - iOS', 'Paused', '412', '9.1k', 54, 'ak_live_7c20f5d9e18a'))
# USERS = rows('name email role app status joined',
#     ('Anu Joseph', 'anu@mail.com', 'User', 'FitTrack', 'Active', '12 Nov 2026'),
#     ('Rahul Menon', 'rahul@mail.com', 'Content Manager', 'ShopEase', 'Active', '08 Nov 2026'),
#     ('Sneha Nair', 'sneha@mail.com', 'User', 'NewsHub', 'Suspended', '02 Nov 2026'),
#     ('Admin User', 'admin@appcore.dev', 'Admin', 'All apps', 'Active', '20 Oct 2026'),
#     ('Vishnu Das', 'vishnu@mail.com', 'User', 'FitTrack', 'Active', '18 Oct 2026'))
# CATS = rows('name description app posts created',
#     ('Workouts', 'Exercise plans and tips', 'FitTrack', 14, '01 Nov 2026'),
#     ('Offers', 'Discounts and deals', 'ShopEase', 9, '03 Nov 2026'),
#     ('News', 'Daily headlines', 'NewsHub', 31, '05 Nov 2026'),
#     ('Announcements', 'Product updates', 'FitTrack', 4, '07 Nov 2026'))
# POSTS = rows('title excerpt category type status author date',
#     ('10-minute morning routine', 'A quick routine to start the day', 'Workouts', 'Post', 'Published', 'Rahul Menon', '20 Nov 2026'),
#     ('Black Friday offers', 'Up to 50% off on selected items', 'Offers', 'Banner', 'Published', 'Rahul Menon', '19 Nov 2026'),
#     ('App maintenance notice', 'Short downtime on Sunday night', 'Announcements', 'Announcement', 'Draft', 'Admin User', '18 Nov 2026'),
#     ('Budget highlights', 'What changed this year', 'News', 'Post', 'Published', 'Rahul Menon', '16 Nov 2026'))
# HISTORY = rows('title app target sent delivered read status',
#     ('New workout plan', 'FitTrack', 'All users', '24 Nov, 10:30', '1,204', 68, 'Sent'),
#     ('Weekend sale', 'ShopEase', 'All users', '23 Nov, 18:00', '860', 52, 'Sent'),
#     ('Welcome back!', 'NewsHub', 'Single user', '22 Nov, 09:15', '1', 100, 'Sent'),
#     ('Maintenance alert', 'FitTrack', 'All users', '28 Nov, 22:00', '0', 0, 'Scheduled'))
# LOGS = rows('time user action app ip detail',
#     ('25 Nov, 11:42', 'anu@mail.com', 'Login', 'FitTrack', '103.21.58.4', 'Android 14'),
#     ('25 Nov, 11:40', 'rahul@mail.com', 'Profile update', 'ShopEase', '49.37.12.9', 'Changed phone number'),
#     ('25 Nov, 11:31', 'sneha@mail.com', 'Content view', 'NewsHub', '117.96.2.31', 'Post: Budget highlights'),
#     ('25 Nov, 11:20', 'vishnu@mail.com', 'Register', 'FitTrack', '106.51.7.18', 'New account created'),
#     ('25 Nov, 11:05', 'anu@mail.com', 'Logout', 'FitTrack', '103.21.58.4', 'Session ended'))
# API_LOGS = rows('time endpoint method status ms app',
#     ('11:42:10', '/api/auth/login/', 'POST', 200, 112, 'FitTrack'),
#     ('11:41:55', '/api/posts/', 'GET', 200, 64, 'ShopEase'),
#     ('11:41:20', '/api/notifications/', 'GET', 401, 18, 'NewsHub'),
#     ('11:40:02', '/api/categories/', 'GET', 200, 41, 'FitTrack'),
#     ('11:38:47', '/api/profile/', 'PUT', 500, 230, 'ShopEase'))
# DASH_USERS = [dict(name=u['name'], email=u['email'], role=u['role'], app=u['app'], status=u['status']) for u in USERS[:4]]
# DASH_NOTES = [dict(title=h['title'], app=h['app'], time=h['sent']) for h in HISTORY[:3]]
# DASH_API = [dict(endpoint=l['endpoint'], method=l['method'], status=l['status'], ms=l['ms']) for l in API_LOGS[:4]]


# @login_required
# def dashboard(request):
#     k = lambda label, value, icon, bg, color, trend, delta: dict(label=label, value=value, icon=icon, bg=bg, color=color, trend=trend, delta=delta)
#     return render(request, 'dashboard/dashboard.html', {
#         'applications': [dict(id=i, name=a['name']) for i, a in enumerate(APPS, 1)],
#         'kpis': [k('Total users', '2,476', 'bi-people', '#eef2ff', '#4f46e5', 'up', '12%'),
#                  k('Active users', '1,842', 'bi-activity', '#dcfce7', '#16a34a', 'up', '8%'),
#                  k('Registrations today', '36', 'bi-person-plus', '#fef3c7', '#d97706', 'down', '3%'),
#                  k('Notifications sent', '5,420', 'bi-bell', '#fee2e2', '#dc2626', 'up', '15%')],
#         'recent_users': DASH_USERS, 'recent_notifications': DASH_NOTES, 'api_logs': DASH_API,
#         'chart_data': {'labels': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
#                        'growth': [12, 19, 14, 25, 32, 28, 36], 'logins': [120, 150, 135, 180, 210, 170, 190],
#                        'api': [800, 950, 900, 1200, 1500, 1100, 1300]}})


# applications = page('dashboard/applications.html', apps=APPS)
# users = page('dashboard/users.html', users=USERS)
# categories = page('dashboard/categories.html', categories=CATS)
# posts = page('dashboard/posts.html', posts=POSTS)
# notifications = page('dashboard/notifications.html', history=HISTORY)
# activity_logs = page('dashboard/activity_logs.html', logs=LOGS)
# settings_page = page('dashboard/settings.html')
# api_monitoring = page('dashboard/api_monitoring.html', api_logs=API_LOGS,
#     stats=[dict(label='Requests (24h)', value='9,820', icon='bi-arrow-left-right', bg='#eef2ff', color='#4f46e5'),
#            dict(label='Avg response', value='96 ms', icon='bi-speedometer2', bg='#dcfce7', color='#16a34a'),
#            dict(label='Error rate', value='1.8%', icon='bi-exclamation-triangle', bg='#fee2e2', color='#dc2626'),
#            dict(label='Active API keys', value='3', icon='bi-key', bg='#fef3c7', color='#d97706')],
#     chart_data={'hours': ['00', '04', '08', '12', '16', '20'], 'requests': [220, 140, 760, 1450, 1210, 880],
#                 'errors': [4, 2, 12, 31, 22, 15],
#                 'endpoints': ['/api/posts/', '/api/auth/login/', '/api/notifications/', '/api/categories/'],
#                 'endpoint_counts': [3200, 2100, 1800, 940]})
