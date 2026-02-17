from django.conf import settings
from django.db import models
from django.utils import timezone


class Skill(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class UserSkill(models.Model):
    OFFER = "offer"
    WANT = "want"
    SKILL_TYPE_CHOICES = [
        (OFFER, "Offer"),
        (WANT, "Want"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_skills")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="user_skills")
    skill_type = models.CharField(max_length=10, choices=SKILL_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "skill", "skill_type"], name="unique_user_skill")
        ]

    def __str__(self):
        return f"{self.user} - {self.skill} ({self.skill_type})"


class SwapRequest(models.Model):
    STATUS_PENDING = "pending"
    STATUS_ACCEPTED = "accepted"
    STATUS_REJECTED = "rejected"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_ACCEPTED, "Accepted"),
        (STATUS_REJECTED, "Rejected"),
    ]

    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_swap_requests")
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_swap_requests")
    offered_skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="offered_in_requests")
    requested_skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="requested_in_requests")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["sender", "receiver", "status"]),
        ]

    def accept(self):
        self.status = self.STATUS_ACCEPTED
        self.updated_at = timezone.now()
        self.save()

    def reject(self):
        self.status = self.STATUS_REJECTED
        self.updated_at = timezone.now()
        self.save()

    def __str__(self):
        return f"{self.sender} -> {self.receiver}: {self.offered_skill} for {self.requested_skill} ({self.status})"
