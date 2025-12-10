from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Swagger/OpenAPI sozlamalari
schema_view = get_schema_view(
    openapi.Info(
        title="O'quv Markazi Test API",
        default_version='v1.0',
        description="""
        O'quv Markazi haftalik test tizimi uchun REST API
        
        **Asosiy funksiyalar:**
        - Testlarni ko'rish va qidirish
        - Testga ro'yxatdan o'tish
        - Ro'yxatdan o'tganlarni boshqarish
        - Statistika va hisobotlar
        
        **Muallif:** O'quv Markazi Jamoasi
        """,
        terms_of_service="https://www.example.com/terms/",
        contact=openapi.Contact(email="admin@example.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    # Admin panel
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/', include('exams.urls', namespace='exams')),
    
    # API Documentation - Swagger UI (Interactive)
    path('', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='swagger-ui'),
    
    # API Documentation - ReDoc (Beautiful)
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
    # API Schema - JSON
    path('swagger.json/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger.yaml/', schema_view.without_ui(cache_timeout=0), name='schema-yaml'),
]

# Static va Media fayllar (Development uchun)
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)