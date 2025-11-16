"""
URL configuration for BooksAPI project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include, re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from treasures.views import CustomSchemaGenerator

from django.conf import settings
from django.conf.urls.static import static

schema_view = get_schema_view(
    openapi.Info(
        title="Divinezon API: 📚Book Hub Database API",
        default_version='v1',
        description="""
**Divinezon Books** is your digital vault of literary gems.  
It offers access to an expansive collection of books, authors, genres, and formats — all neatly categorized and easy to explore. Whether you’re building a reading app, a book recommendation engine, or a library dashboard, BookTreasure helps you fetch structured, ready-to-use data in seconds. Discover books like hidden treasures — filter them by genre, format, or author, and build your own literary world powered by clean, well-documented REST APIs.

📚 **Books:** Retrieve the full list of books, or filter by genres, formats, or authors.  
🏷 **Genres:** Explore diverse literary categories from fantasy to nonfiction.  
📘 **Formats:** Get available formats like eBook, paperback, or audiobook.  
✍️ **Authors:** Browse author profiles and their associated works.  
🔎 **Search:** Instantly find books or authors by name or title with flexible query parameters.
""",
        # terms_of_service="https://yourdomain.com/terms/",
        contact=openapi.Contact(email="buildwithsumanayak@gmail.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    generator_class=CustomSchemaGenerator,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/',include('api.urls')),
    path('api/treasure/', include('treasures.urls')),
    path('api/v2/',include('BooksAPI.routers')),
    path('api/search/', include('search.urls')),
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]


if settings.DEBUG:  # serve media files only in development
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)