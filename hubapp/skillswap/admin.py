from django.contrib import admin
from .models import Skill, UserSkill, SwapRequest


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "created_at")
    search_fields = ("name",)


@admin.register(UserSkill)
class UserSkillAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "skill", "skill_type", "created_at")
    list_filter = ("skill_type",)
    search_fields = ("user__username", "skill__name")


@admin.register(SwapRequest)
class SwapRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "sender", "receiver", "offered_skill", "requested_skill", "status", "created_at", "updated_at")
    list_filter = ("status",)
    search_fields = ("sender__username", "receiver__username", "offered_skill__name", "requested_skill__name")
