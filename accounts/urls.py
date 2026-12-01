from django.urls import include, path

from .views import SignUpView

urlpatterns = [
    path("signup/", SignUpView.as_view(), name="signup"),
    # login, logout, password change/reset views provided by Django
    path("", include("django.contrib.auth.urls")),
]
