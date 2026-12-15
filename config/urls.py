# config/urls.py

from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(pattern_name='dashboard', permanent=False)),
    path('', include('accounts.urls')),
    path('', include('internships.urls')),
    path('api-auth/', include('rest_framework.urls')),  # DRF Browsable API login
]
