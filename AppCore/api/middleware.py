import time

from django.http import JsonResponse

from analytics.models import APIRequestLog
from applications.models import Application

OPEN_PATHS = ('/api/docs/', '/api/schema/')      # Swagger pages do not need a key


class APIKeyLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Only touch API URLs. The web panel is left alone.
        if not request.path.startswith('/api/'):
            return self.get_response(request)

        # 1. Find the application from the X-API-Key header
        request.application = None
        if not request.path.startswith(OPEN_PATHS):
            key = request.headers.get('X-API-Key', '')
            if key:
                request.application = Application.objects.filter(api_key=key, is_active=True).first()
            if request.application is None:
                response = JsonResponse({'detail': 'A valid X-API-Key header is required.'}, status=401)
                self.save_log(request, response, 0)
                return response

        # 2. Run the view and time it
        started = time.monotonic()
        response = self.get_response(request)
        milliseconds = int((time.monotonic() - started) * 1000)

        # 3. Save the request log
        self.save_log(request, response, milliseconds)
        return response

    def save_log(self, request, response, milliseconds):
        user = request.user if request.user.is_authenticated else None
        try:
            APIRequestLog.objects.create(
                application=request.application, user=user,
                endpoint=request.path, method=request.method,
                status_code=response.status_code, response_time_ms=milliseconds)
        except Exception as error:          # a logging problem must never break the API
            print('API LOG ERROR >>>', error)