# from django.http import JsonResponse
# from django.conf import settings

# ALLOWED_FRONTEND_ORIGINS = [
#     "https://divinezon.com",
#     "http://localhost:5173",
# ]

# class RapidAPIAccessMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response

#     def __call__(self, request):
#         origin = request.headers.get('Origin')

#         # Allow ONLY allowed frontend origins
#         if origin and origin.rstrip('/') in ALLOWED_FRONTEND_ORIGINS:
#             return self.get_response(request)

#         # Require RapidAPI secret for everything else
#         rapidapi_secret = request.headers.get("X-RapidAPI-Proxy-Secret")
#         allowed_secret = getattr(settings, "RAPIDAPI_SECRET", None)

#         if rapidapi_secret != allowed_secret:
#             return JsonResponse({
#                 "detail": "Access denied. Use the official RapidAPI endpoint only."
#             }, status=403)

#         return self.get_response(request)

