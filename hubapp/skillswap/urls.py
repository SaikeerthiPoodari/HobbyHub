from django.urls import path
from . import views

app_name = "skills"

urlpatterns = [
    path("", views.SkillListView.as_view(), name="skill_list"),
    path("my/", views.MySkillsView.as_view(), name="my_skills"),
    path("add/", views.AddSkillView.as_view(), name="add_skill"),
    path("request/<int:user_id>/", views.SendSwapRequestView.as_view(), name="send_request"),
    path("requests/", views.SwapRequestsView.as_view(), name="swap_requests"),
    path("request/<int:pk>/accept/", views.AcceptSwapRequestView.as_view(), name="accept_request"),
    path("request/<int:pk>/reject/", views.RejectSwapRequestView.as_view(), name="reject_request"),
]
