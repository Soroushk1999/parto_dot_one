from django.contrib import admin
from django.urls import path ,include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from drf_spectacular.views import (
    SpectacularAPIView, 
    SpectacularSwaggerView, 
    SpectacularRedocView
)


urlpatterns = [
    path('admin/', admin.site.urls),

    # custom apps
    path('api/account/', include('apps.account.urls')),

    # swagger docs
    path('api/docs', SpectacularAPIView.as_view(), name='schema'),

    # Swagger UI
    path('api/swagger', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),

    # Redoc UI
    path('api/redoc', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    
]
