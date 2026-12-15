# internships/urls.py

from django.urls import path

from . import views_apiview, web_views

urlpatterns = [
    # ---- Web pages (HTML) ----
    path('internships/', web_views.request_list, name='request_list'),
    path('internships/new/', web_views.request_create, name='request_create'),
    path('internships/<int:pk>/review/', web_views.request_review, name='request_review'),

    # ---- API, Part 3: explicit APIView version (kept for comparison) ----
    path('api/v1/apiview/internships/', views_apiview.InternshipRequestListAPIView.as_view(),
         name='internship-apiview-list'),
]
