
from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    path("base/", views.base, name="base"),
    path("", views.home, name="HBase"),
    path("reg/", views.register_view, name="Register"),
    path("login/", views.login_view, name="log"),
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
    path(
        "friends/send/",
        views.send_friend_request,
        name="send_friend_request"
    ),
    path(
        "friends/cancel/",
        views.cancel_friend_request,
        name="cancel_friend_request"
    ),
    path(
        "friends/accept/",
        views.accept_friend_request,
        name="accept_friend_request"
    ),
    path(
        "friends/reject/",
        views.reject_friend_request,
        name="reject_friend_request"
    ),
    path(
        "friends/remove/",
        views.remove_friend,
        name="remove_friend"
    ),

    path("friends/", views.friends_view, name="friends"),
]
