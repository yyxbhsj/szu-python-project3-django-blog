from django.urls import path

from . import views

app_name = "blogs"

urlpatterns = [
    path("", views.home, name="home"),
    path("posts/new/", views.post_new, name="post_new"),
    path("posts/<int:post_id>/", views.post_detail, name="post_detail"),
    path("posts/<int:post_id>/edit/", views.post_edit, name="post_edit"),
    path("accounts/login/", views.OrbitLoginView.as_view(), name="login"),
    path("accounts/logout/", views.OrbitLogoutView.as_view(), name="logout"),
    path("accounts/signup/", views.signup, name="signup"),
]
