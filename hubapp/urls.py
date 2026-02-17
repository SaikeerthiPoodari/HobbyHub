from django.urls import path

from . import views


urlpatterns = [
    path("", views.home_view, name="home"),
    path("register/", views.register_view, name="register"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("profile/", views.profile_view, name="profile"),
    path("profile/edit/", views.edit_profile_view, name="edit_profile"),
    path("profile/<str:username>/", views.profile_view, name="user_profile"),

    path("hobbies/", views.hobby_list, name="hobby_list"),
    path("hobbies/create/", views.hobby_create, name="hobby_create"),
    path("hobbies/update/<int:pk>/", views.hobby_update, name="hobby_update"),
    path("hobbies/delete/<int:pk>/", views.hobby_delete, name="hobby_delete"),
    path("hobbies/<int:pk>/tracker/", views.hobby_tracker, name="hobby_tracker"),
    path("hobbies/<int:pk>/items/add/", views.hobby_item_add, name="hobby_item_add"),
    path("hobbies/<int:pk>/items/suggestions/", views.hobby_item_suggestions, name="hobby_item_suggestions"),
    path("hobbies/items/<int:item_id>/status/", views.hobby_item_update_status, name="hobby_item_update_status"),
    path("hobbies/items/<int:item_id>/delete/", views.hobby_item_delete, name="hobby_item_delete"),

    path("posts/", views.post_feed, name="post_list"),
    path("posts/create/", views.post_create, name="post_create"),
    path("posts/like/<int:pk>/", views.like_post, name="like_post"),
    path("posts/comment/<int:pk>/", views.add_comment, name="add_comment"),
    path("follow/<int:user_id>/", views.toggle_follow, name="toggle_follow"),

    path("notifications/", views.notification_list, name="notification_list"),
    path("notifications/settings/", views.update_notification_settings, name="notification_settings"),

    path("chat/", views.chat_home, name="chat_home"),
    path("chat/<str:username>/", views.chat_room, name="chat_room"),
    
    # Wallet URL
    path("wallet/", views.wallet_view, name="wallet_detail"),
]
