
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from .forms import RegisterForm, LoginForm
from django.contrib.auth.decorators import login_required
from .models import Profile, FriendRequest
from django.contrib import messages
from .storage import upload_avatar, get_avatar_url
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.db.models import Q, Exists, OuterRef
from django.db import transaction
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


def base(request):
    return render(request, "base.html")


def home(request):
    return render(request, "HBase.html")


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("profile")
    else:
        form = RegisterForm()

    return render(request, "Register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect("profile")
    else:
        form = LoginForm(request)

    return render(request, "log.html", {"form": form})


@login_required(login_url="log")
def profile_view(request):
    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":
        profile.description = request.POST.get(
            "description", ""
        ).strip()

        profile.other_interests = request.POST.get(
            "other_interests", ""
        ).strip()

        profile.interests = {
            "selected": request.POST.getlist("interests")
        }

        profile.search_goals = request.POST.getlist(
            "search_goals"
        )

        profile.important = request.POST.getlist(
            "important"
        )

        from urllib.parse import urlparse

        social_networks = request.POST.getlist("social_network")
        social_urls = request.POST.getlist("social_url")

        allowed_social_domains = {
            "telegram": ("t.me", "telegram.me"),
            "instagram": ("instagram.com", "www.instagram.com"),
            "vk": ("vk.com", "www.vk.com"),
            "discord": ("discord.com", "www.discord.com"),
        }

        new_social_links = []

        if len(social_networks) != len(social_urls):
            messages.error(
                request,
                "Некорректные данные социальных сетей."
            )
            return redirect("profile")

        for network, link in zip(social_networks, social_urls):
            network = network.strip()
            link = link.strip()

            if not link:
                continue

            if network not in allowed_social_domains:
                messages.error(
                    request,
                    "Выбрана неизвестная социальная сеть."
                )
                return redirect("profile")

            parsed_link = urlparse(link)

            if network == "discord":
                valid_path = (
                    parsed_link.path.startswith("/users/")
                    and bool(
                        parsed_link.path.removeprefix("/users/").strip("/")
                    )
                )
            else:
                valid_path = bool(parsed_link.path.strip("/"))

            if (
                parsed_link.scheme != "https"
                or parsed_link.hostname not in allowed_social_domains[network]
                or parsed_link.port is not None
                or not valid_path
            ):
                messages.error(
                    request,
                    f"Укажите корректную ссылку на {network.capitalize()}."
                )
                return redirect("profile")

            new_social_links.append({
                "network": network,
                "url": link,
            })

        profile.social_links = new_social_links

        avatar_file = request.FILES.get("avatar")

        if avatar_file:
            try:
                profile.avatar = upload_avatar(
                    avatar_file,
                    request.user.id
                )
            except ValueError as error:
                messages.error(request, str(error))
                return redirect("profile")
            except Exception:
                logger.exception(
                    "Avatar upload failed for user_id=%s",
                    request.user.id
                )

                messages.error(
                    request,
                    "Не удалось загрузить изображение. Попробуйте позже."
                )
                return redirect("profile")

        profile.save()

        messages.success(request, "Профиль успешно сохранён!")

        return redirect("profile")

            # Приводим старые и новые контакты к единому формату.
    social_links = profile.social_links or []

    if isinstance(social_links, dict):
        social_links = [
            {"network": network, "url": url}
            for network, url in social_links.items()
            if network in {"telegram", "instagram", "vk", "discord"}
            and isinstance(url, str)
            and url.strip()
        ]

    elif isinstance(social_links, list):
        social_links = [
            social
            for social in social_links
            if isinstance(social, dict)
            and social.get("network") in {"telegram", "instagram", "vk", "discord"}
            and isinstance(social.get("url"), str)
            and social["url"].strip()
        ]

    else:
        social_links = []

    profile.social_links = social_links

    selected_interests = profile.interests.get(
        "selected", []
    )

    avatar_url = None

    if profile.avatar:
        try:
            avatar_url = get_avatar_url(profile.avatar)
        except Exception:
            messages.error(
                request,
                "Не удалось загрузить отображение аватара."
            )

    return render(request, "profile.html", {
        "profile": profile,
        "selected_interests": selected_interests,
        "selected_goals": profile.search_goals,
        "selected_important": profile.important,
        "avatar_url": avatar_url,
    })


@login_required
@require_GET
def search_users(request):
    query = request.GET.get("q", "").strip()
    selected_interests = request.GET.getlist("interests")

    allowed_interests = {
        "game_shooter", "game_strategy", "game_rpg",
        "game_survival", "game_simulator", "game_sandbox",

        "book_fantasy", "book_detective", "book_classic",
        "book_romance", "book_history",

        "film_action", "film_comedy", "film_drama",
        "film_horror", "film_scifi",

        "music_rock", "music_pop", "music_metal",
        "music_classical", "music_electronic",

        "sport_football", "sport_basketball", "sport_swimming",
        "sport_running", "sport_other",

        "creative_drawing", "creative_animation",
        "creative_music", "creative_writing", "creative_video",
    }

    selected_interests = [
        interest for interest in selected_interests
        if interest in allowed_interests
    ]

    if not query and not selected_interests:
        return JsonResponse({"users": []})

    users = User.objects.exclude(pk=request.user.pk)

    if query:
        users = users.filter(username__icontains=query)

    if selected_interests:
        interest_filter = Q()

        for interest in selected_interests:
            interest_filter |= Q(
                interests__selected__contains=[interest]
            )

        matching_profiles = Profile.objects.filter(
            interest_filter,
            user_id=OuterRef("pk")
        )

        users = users.annotate(
            has_matching_interests=Exists(matching_profiles)
        ).filter(has_matching_interests=True)

    users = list(users.order_by("username")[:10])

    profiles = Profile.objects.filter(
        user_id__in=[user.id for user in users]
    )

    profiles_by_user = {
        profile.user_id: profile
        for profile in profiles
    }

    results = []

    for user in users:
        profile = profiles_by_user.get(user.id)

        user_interests = (
            (profile.interests or {}).get("selected", [])
            if profile else []
        )

        common_count = len(
            set(selected_interests) & set(user_interests)
        )

        avatar_url = None

        if profile and profile.avatar:
            try:
                avatar_url = get_avatar_url(profile.avatar)
            except Exception:
                avatar_url = None

        results.append({
            "username": user.username,
            "common_interests_count": common_count,
            "avatar_url": avatar_url,
        })

    return JsonResponse({"users": results})


def search_page(request):
    return render(request, "searching.html")



def anthrprofile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile = Profile.objects.filter(user=profile_user).first()

    avatar_url = None

    if profile and profile.avatar:
        try:
            avatar_url = get_avatar_url(profile.avatar)
        except Exception:
            avatar_url = None

    # Определяем отношения между пользователями.
    friend_status = "none"
    friend_request_id = None

    if request.user.is_authenticated:
        if request.user.pk == profile_user.pk:
            friend_status = "self"
        else:
            friendship = FriendRequest.objects.filter(
                Q(sender=request.user, receiver=profile_user)
                | Q(sender=profile_user, receiver=request.user)
            ).order_by("-created_at").first()

            if friendship:
                friend_request_id = friendship.pk

                if friendship.status == FriendRequest.Status.ACCEPTED:
                    friend_status = "friends"

                elif friendship.status == FriendRequest.Status.PENDING:
                    if friendship.sender_id == request.user.pk:
                        friend_status = "outgoing"
                    else:
                        friend_status = "incoming"

                elif friendship.status == FriendRequest.Status.REJECTED:
                    friend_status = "none"

    # Подсчитываем количество друзей пользователя.
    friends_count = FriendRequest.objects.filter(
        Q(sender=profile_user) | Q(receiver=profile_user),
        status=FriendRequest.Status.ACCEPTED
    ).count()

    social_links = []

    if (
        request.user.is_authenticated
        and friend_status == "friends"
        and profile
    ):
        social_links = profile.social_links or []

        if isinstance(social_links, dict):
            social_links = [
                {"network": network, "url": url}
                for network, url in social_links.items()
                if network in {"telegram", "instagram", "vk", "discord"}
                and isinstance(url, str)
                and url.strip()
            ]

        elif isinstance(social_links, list):
            social_links = [
                social
                for social in social_links
                if isinstance(social, dict)
                and social.get("network") in {"telegram", "instagram", "vk", "discord"}
                and isinstance(social.get("url"), str)
                and social["url"].strip()
            ]

        else:
            social_links = []

    return render(request, "userprofile.html", {
        "profile": profile,
        "profile_user": profile_user,
        "avatar_url": avatar_url,
        "friend_status": friend_status,
        "social_links": social_links,
        "friend_request_id": friend_request_id,
        "friends_count": friends_count,
    })



# ==================================================
# СИСТЕМА ДРУЗЕЙ
# ==================================================


@login_required(login_url="log")
@require_POST
def send_friend_request(request):
    receiver_id = request.POST.get("user_id")

    if not receiver_id:
        return JsonResponse({
            "success": False,
            "message": "Не указан пользователь."
        }, status=400)

    receiver = get_object_or_404(User, pk=receiver_id)

    if receiver.pk == request.user.pk:
        return JsonResponse({
            "success": False,
            "message": "Нельзя добавить самого себя."
        }, status=400)

    with transaction.atomic():
        friendship = FriendRequest.objects.filter(
            Q(sender=request.user, receiver=receiver)
            | Q(sender=receiver, receiver=request.user)
        ).order_by("-created_at").first()

        if friendship:
            if friendship.status == FriendRequest.Status.ACCEPTED:
                return JsonResponse({
                    "success": False,
                    "message": "Вы уже друзья."
                }, status=400)

            if friendship.status == FriendRequest.Status.PENDING:
                if friendship.sender_id == request.user.pk:
                    return JsonResponse({
                        "success": False,
                        "message": "Заявка уже отправлена."
                    }, status=400)

                # Встречная заявка: автоматически принимаем.
                friendship.status = FriendRequest.Status.ACCEPTED
                friendship.save(update_fields=["status"])

                return JsonResponse({
                    "success": True,
                    "status": "friends",
                    "message": "Вы теперь друзья!"
                })

            # Повторная заявка после отклонения.
            friendship.sender = request.user
            friendship.receiver = receiver
            friendship.status = FriendRequest.Status.PENDING
            friendship.created_at = timezone.now()

            friendship.save(update_fields=[
                "sender",
                "receiver",
                "status",
                "created_at"
            ])
        else:
            FriendRequest.objects.create(
                sender=request.user,
                receiver=receiver
            )

    return JsonResponse({
        "success": True,
        "status": "outgoing",
        "message": "Заявка отправлена."
    })



@login_required(login_url="log")
@require_POST
def cancel_friend_request(request):
    request_id = request.POST.get("request_id")

    if not request_id:
        return JsonResponse({
            "success": False,
            "message": "Не указана заявка."
        }, status=400)

    deleted_count, _ = FriendRequest.objects.filter(
        pk=request_id,
        sender=request.user,
        status=FriendRequest.Status.PENDING
    ).delete()

    return JsonResponse({
        "success": True,
        "status": "none",
        "message": (
            "Заявка отменена."
            if deleted_count
            else "Заявка уже была отменена или обработана."
        )
    })



@login_required(login_url="log")
@require_POST
def accept_friend_request(request):
    request_id = request.POST.get("request_id")

    if not request_id:
        return JsonResponse({
            "success": False,
            "message": "Не указана заявка."
        }, status=400)

    with transaction.atomic():
        friend_request = get_object_or_404(
            FriendRequest.objects.select_for_update(),
            pk=request_id,
            receiver=request.user,
            status=FriendRequest.Status.PENDING
        )

        friend_request.status = FriendRequest.Status.ACCEPTED
        friend_request.save(update_fields=["status"])

    return JsonResponse({
        "success": True,
        "status": "friends",
        "message": "Заявка принята. Теперь вы друзья!"
    })


@login_required(login_url="log")
@require_POST
def reject_friend_request(request):
    request_id = request.POST.get("request_id")

    if not request_id:
        return JsonResponse({
            "success": False,
            "message": "Не указана заявка."
        }, status=400)

    friend_request = get_object_or_404(
        FriendRequest,
        pk=request_id,
        receiver=request.user,
        status=FriendRequest.Status.PENDING
    )

    friend_request.status = FriendRequest.Status.REJECTED
    friend_request.save(update_fields=["status"])

    return JsonResponse({
        "success": True,
        "status": "none",
        "message": "Заявка отклонена."
    })



@login_required(login_url="log")
@require_POST
def remove_friend(request):
    friend_id = request.POST.get("user_id")

    if not friend_id:
        return JsonResponse({
            "success": False,
            "message": "Не указан пользователь."
        }, status=400)

    friend = get_object_or_404(User, pk=friend_id)

    if friend.pk == request.user.pk:
        return JsonResponse({
            "success": False,
            "message": "Некорректный пользователь."
        }, status=400)

    updated_count = FriendRequest.objects.filter(
        Q(sender=request.user, receiver=friend)
        | Q(sender=friend, receiver=request.user),
        status=FriendRequest.Status.ACCEPTED
    ).update(
        status=FriendRequest.Status.REJECTED
    )

    return JsonResponse({
        "success": True,
        "status": "none",
        "message": (
            "Пользователь удалён из друзей."
            if updated_count
            else "Пользователь уже не находится в списке друзей."
        )
    })


@login_required(login_url="log")
def friends_view(request):
    # Входящие заявки
    incoming_requests = FriendRequest.objects.filter(
        receiver=request.user,
        status=FriendRequest.Status.PENDING
    ).select_related("sender").order_by("-created_at")

    # Исходящие заявки
    outgoing_requests = FriendRequest.objects.filter(
        sender=request.user,
        status=FriendRequest.Status.PENDING
    ).select_related("receiver").order_by("-created_at")

    # Принятые заявки — наши друзья
    accepted_requests = FriendRequest.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user),
        status=FriendRequest.Status.ACCEPTED
    ).select_related("sender", "receiver").order_by("-created_at")

    def prepare_user(user):
        profile = Profile.objects.filter(user=user).first()

        avatar_url = None

        if profile and profile.avatar:
            try:
                avatar_url = get_avatar_url(profile.avatar)
            except Exception:
                avatar_url = None

        return {
            "user": user,
            "avatar_url": avatar_url,
        }

    incoming = [
        {
            "request": friend_request,
            **prepare_user(friend_request.sender)
        }
        for friend_request in incoming_requests
    ]

    outgoing = [
        {
            "request": friend_request,
            **prepare_user(friend_request.receiver)
        }
        for friend_request in outgoing_requests
    ]

    friends = []

    for friend_request in accepted_requests:
        friend = (
            friend_request.receiver
            if friend_request.sender_id == request.user.pk
            else friend_request.sender
        )

        friends.append(prepare_user(friend))

    return render(request, "friends.html", {
        "incoming_requests": incoming,
        "outgoing_requests": outgoing,
        "friends": friends,
    })