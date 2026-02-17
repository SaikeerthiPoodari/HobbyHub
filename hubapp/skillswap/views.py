from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import TemplateView, FormView

from hubapp.models import ChatSession
from .forms import AddSkillForm, SendSwapRequestForm
from .models import Skill, UserSkill, SwapRequest


class SkillListView(LoginRequiredMixin, TemplateView):
    template_name = "skillswap/skill_list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        users_skills = {}
        from django.contrib.auth import get_user_model
        from collections import defaultdict

        User = get_user_model()
        users = User.objects.all().prefetch_related("user_skills__skill")
        
        # Build user skills mapping
        for u in users:
            offers = [us.skill for us in u.user_skills.filter(skill_type=UserSkill.OFFER)]
            wants = [us.skill for us in u.user_skills.filter(skill_type=UserSkill.WANT)]
            users_skills[u] = {"offers": offers, "wants": wants}
        
        # Build skill-to-users mapping for easier browsing
        community_skills = defaultdict(list)
        for user, data in users_skills.items():
            if user != self.request.user:
                for skill in data["offers"]:
                    community_skills[skill].append(user)
        
        # Sort skills alphabetically
        sorted_community_skills = dict(sorted(community_skills.items(), key=lambda x: x[0].name))
        
        ctx["users_skills"] = users_skills
        ctx["community_skills"] = sorted_community_skills
        ctx["my_offers"] = [us.skill for us in self.request.user.user_skills.filter(skill_type=UserSkill.OFFER)]
        ctx["my_wants"] = [us.skill for us in self.request.user.user_skills.filter(skill_type=UserSkill.WANT)]
        return ctx


class MySkillsView(LoginRequiredMixin, TemplateView):
    template_name = "skillswap/my_skills.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["offers"] = [us.skill for us in self.request.user.user_skills.filter(skill_type=UserSkill.OFFER)]
        ctx["wants"] = [us.skill for us in self.request.user.user_skills.filter(skill_type=UserSkill.WANT)]
        return ctx


class AddSkillView(LoginRequiredMixin, FormView):
    template_name = "skillswap/add_skill.html"
    form_class = AddSkillForm
    success_url = reverse_lazy("skills:my_skills")

    def form_valid(self, form):
        name = form.cleaned_data["skill_name"].strip()
        skill_type = form.cleaned_data["skill_type"]
        description = form.cleaned_data.get("description", "").strip()
        
        skill, created = Skill.objects.get_or_create(name__iexact=name, defaults={"name": name, "description": description})
        if not created:
            skill = Skill.objects.get(name__iexact=name)
            # Update description if provided and empty
            if description and not skill.description:
                skill.description = description
                skill.save()

        existing = UserSkill.objects.filter(user=self.request.user, skill=skill, skill_type=skill_type).exists()
        if existing:
            messages.warning(self.request, "You already added that skill.")
            return redirect(self.success_url)

        UserSkill.objects.create(user=self.request.user, skill=skill, skill_type=skill_type)
        messages.success(self.request, "Skill added.")
        return super().form_valid(form)


class SendSwapRequestView(LoginRequiredMixin, View):
    def post(self, request, user_id):
        form = SendSwapRequestForm(request.POST)
        if not form.is_valid():
            messages.error(request, "Invalid swap request submission.")
            return redirect("skills:skill_list")

        from django.contrib.auth import get_user_model

        User = get_user_model()
        receiver = get_object_or_404(User, pk=user_id)
        offered_skill = get_object_or_404(Skill, pk=form.cleaned_data["offered_skill_id"])
        requested_skill = get_object_or_404(Skill, pk=form.cleaned_data["requested_skill_id"])

        if not UserSkill.objects.filter(user=request.user, skill=offered_skill, skill_type=UserSkill.OFFER).exists():
            messages.error(request, "You do not offer the selected skill.")
            return redirect("skills:skill_list")

        if not UserSkill.objects.filter(user=receiver, skill=requested_skill, skill_type=UserSkill.OFFER).exists():
            messages.error(request, "The selected user does not offer the requested skill.")
            return redirect("skills:skill_list")

        exists = SwapRequest.objects.filter(sender=request.user, receiver=receiver, offered_skill=offered_skill, requested_skill=requested_skill, status=SwapRequest.STATUS_PENDING).exists()
        if exists:
            messages.warning(request, "You already have a pending swap request like this.")
            return redirect("skills:skill_list")

        SwapRequest.objects.create(sender=request.user, receiver=receiver, offered_skill=offered_skill, requested_skill=requested_skill)
        messages.success(request, "Swap request sent.")
        return redirect("skills:skill_list")


class SwapRequestsView(LoginRequiredMixin, TemplateView):
    template_name = "skillswap/swap_requests.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["incoming"] = self.request.user.received_swap_requests.select_related("sender", "offered_skill", "requested_skill").all()
        ctx["outgoing"] = self.request.user.sent_swap_requests.select_related("receiver", "offered_skill", "requested_skill").all()
        return ctx


class AcceptSwapRequestView(LoginRequiredMixin, View):
    def post(self, request, pk):
        swap = get_object_or_404(SwapRequest, pk=pk)
        if swap.receiver != request.user:
            messages.error(request, "Only the receiver can accept swap requests.")
            return redirect("skills:swap_requests")

        if swap.status != SwapRequest.STATUS_PENDING:
            messages.info(request, "This request has already been handled.")
            return redirect("skills:swap_requests")

        swap.accept()

        participants = [swap.sender, swap.receiver]
        session_qs = ChatSession.objects.filter(participants=swap.sender).filter(participants=swap.receiver)
        if not session_qs.exists():
            session = ChatSession.objects.create()
            session.participants.set(participants)
            session.save()

        messages.success(request, "Swap accepted — chat enabled.")
        return redirect("skills:swap_requests")


class RejectSwapRequestView(LoginRequiredMixin, View):
    def post(self, request, pk):
        swap = get_object_or_404(SwapRequest, pk=pk)
        if swap.receiver != request.user:
            messages.error(request, "Only the receiver can reject swap requests.")
            return redirect("skills:swap_requests")

        if swap.status != SwapRequest.STATUS_PENDING:
            messages.info(request, "This request has already been handled.")
            return redirect("skills:swap_requests")

        swap.reject()
        messages.success(request, "Swap rejected.")
        return redirect("skills:swap_requests")
