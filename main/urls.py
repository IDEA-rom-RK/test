from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    path("base/", views.base, name="base"),
    path("", views.home, name="HBase"),
    path("reg/", views.register_view, name="Register"),
    path("login/", views.login_view, name="log"),
        # Восстановление пароля
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="password_reset.html",
            email_template_name="password_reset_email.html",
            subject_template_name="password_reset_subject.txt",
            success_url=reverse_lazy("password_reset_done"),
        ),
        name="password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="password_reset_done.html",
        ),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="password_reset_confirm.html",
            success_url=reverse_lazy("password_reset_complete"),
        ),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),
    path("profile/", views.profile_view, name="profile"),
    path("logout/", LogoutView.as_view(next_page="HBase"), name="logout"),

    # Поиск
    path("search-users/", views.search_users, name="search_users"),
    path("search/", views.search_page, name="search"),

    # Профили
    path(
        "userprofile/<str:username>/",
        views.anthrprofile_view,
        name="userprofile"
    ),

    # Система друзей
    path("friends/send/", views.send_friend_request, name="send_friend_request"),
    path("friends/cancel/", views.cancel_friend_request, name="cancel_friend_request"),
    path("friends/accept/", views.accept_friend_request, name="accept_friend_request"),
    path("friends/reject/", views.reject_friend_request, name="reject_friend_request"),
    path("friends/remove/", views.remove_friend, name="remove_friend"),
    path("friends/", views.friends_view, name="friends"),
]