
from django.db import models
from django.contrib.auth.models import User
from django.db.models import Q


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    avatar = models.CharField(max_length=500, blank=True, null=True)

    description = models.TextField(blank=True)
    other_interests = models.TextField(blank=True)
    interests = models.JSONField(default=dict, blank=True)
    search_goals = models.JSONField(default=list, blank=True)
    important = models.JSONField(default=list, blank=True)
    class SocialNetwork(models.TextChoices):
        TELEGRAM = "telegram", "Telegram"
        INSTAGRAM = "instagram", "Instagram"
        VK = "vk", "ВКонтакте"

    social_network = models.CharField(
        max_length=20,
        choices=SocialNetwork.choices,
        blank=True
    )

    social_link = models.URLField(
        max_length=500,
        blank=True
    )

    social_links = models.JSONField(
        default=dict,
        blank=True
    )

    def __str__(self):
        return self.user.username


class FriendRequest(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Ожидает ответа"
        ACCEPTED = "accepted", "Принята"
        REJECTED = "rejected", "Отклонена"

    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_friend_requests"
    )

    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_friend_requests"
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~Q(sender=models.F("receiver")),
                name="no_self_friend_request"
            )
        ]

        indexes = [
            models.Index(fields=["sender", "status"]),
            models.Index(fields=["receiver", "status"]),
        ]

    def __str__(self):
        return (
            f"{self.sender.username} -> "
            f"{self.receiver.username}: {self.status}"
        )
