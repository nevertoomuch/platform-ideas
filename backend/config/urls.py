from django.contrib import admin
from django.urls import path

from appeals import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", views.health),
    path("api/session/", views.session),
    path("api/register/", views.register),
    path("api/login/", views.sign_in),
    path("api/logout/", views.sign_out),
    path("api/posts/", views.create),
    path("api/posts/<int:pk>/<str:action>/", views.change),
    path("api/read/", views.read_notices),
]
