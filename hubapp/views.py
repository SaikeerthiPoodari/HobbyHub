from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse


from .forms import HOBBY_SUGGESTIONS, HobbyForm, HobbyItemForm, PostForm, ProfileForm, RegisterForm
from .models import ChatSession, Comment, Follow, Hobby, HobbyItem, Message, Notification, NotificationPreference, Post, Profile
from .skillswap.models import Skill, UserSkill

HOBBY_ITEM_SUGGESTIONS = {
    "gaming": [
        "Elden Ring", "The Witcher 3", "Red Dead Redemption 2", "Cyberpunk 2077",
        "God of War Ragnarok", "Baldur's Gate 3", "Hades", "Hollow Knight",
        "Sekiro", "Dark Souls III", "Bloodborne", "Minecraft",
        "Fortnite", "Valorant", "Counter-Strike 2", "Apex Legends",
        "Overwatch 2", "League of Legends", "Dota 2", "Rocket League",
        "Call of Duty: Warzone", "Grand Theft Auto V",
    ],
    "reading": [
        "Atomic Habits", "The Alchemist", "Sapiens", "1984",
        "The Hobbit", "The Lord of the Rings", "Dune", "To Kill a Mockingbird",
        "The Midnight Library", "Project Hail Mary", "Deep Work",
    ],
    "movies": [
        "Inception", "Interstellar", "The Dark Knight", "The Godfather",
        "Parasite", "Whiplash", "Oppenheimer", "Dune: Part Two",
        "The Shawshank Redemption", "The Matrix",
    ],
    "tv": [
        "Breaking Bad", "Better Call Saul", "Game of Thrones", "House of the Dragon",
        "Stranger Things", "The Last of Us", "The Office", "Friends",
        "The Bear", "Severance",
    ],
    "music": [
        "Learn guitar scales", "Learn piano chords", "Record a cover song",
        "Practice vocal warmups", "Compose a melody", "Create a beat",
        "Mix a track", "Learn music theory basics",
    ],
    "fitness": [
        "5K training plan", "10K training plan", "Push-up challenge",
        "Pull-up progression", "Beginner strength program", "Yoga 30-day challenge",
        "HIIT plan", "Cycling endurance plan",
    ],
    "cooking": [
        "Homemade pizza", "Sourdough bread", "Ramen from scratch",
        "Butter chicken", "Pad Thai", "Classic cheesecake",
        "Meal prep for a week", "Knife skills practice",
    ],
    "travel": [
        "Japan itinerary", "Italy food tour", "Iceland road trip",
        "Thailand backpacking", "Bali workation plan", "Paris museum route",
        "US national parks checklist",
    ],
    "photography": [
        "Golden hour portraits", "Street photography series", "Long exposure shots",
        "Astrophotography session", "Learn Lightroom editing", "Macro challenge",
    ],
    "coding": [
        "Build a to-do app", "Create a portfolio website", "Build a REST API",
        "Learn Django authentication", "Deploy app to cloud", "Open source contribution",
    ],
    "art": [
        "Daily sketch challenge", "Portrait drawing study", "Color theory practice",
        "Watercolor landscape", "Digital painting study", "Character design sheet",
    ],
}


def _remap_register_password_errors(form):
    if "password2" not in form.errors:
        return

    password2_errors = form.errors.as_data().get("password2", [])
    moved = []
    kept = []
    strength_codes = {
        "password_too_short",
        "password_too_common",
        "password_entirely_numeric",
        "password_too_similar",
    }
    for err in password2_errors:
        if err.code in strength_codes:
            moved.append(err)
        else:
            kept.append(err)

    if moved:
        for err in moved:
            form.add_error("password1", err)
        if kept:
            form._errors["password2"] = form.error_class(kept)
        else:
            form._errors.pop("password2", None)


def _item_suggestion_pool(hobby_name):
    name = (hobby_name or "").lower()
    if "game" in name:
        return HOBBY_ITEM_SUGGESTIONS["gaming"]
    if "read" in name or "book" in name:
        return HOBBY_ITEM_SUGGESTIONS["reading"]
    if "movie" in name or "film" in name:
        return HOBBY_ITEM_SUGGESTIONS["movies"]
    if "tv" in name or "show" in name or "series" in name:
        return HOBBY_ITEM_SUGGESTIONS["tv"]
    if "music" in name:
        return HOBBY_ITEM_SUGGESTIONS["music"]
    if "fit" in name or "gym" in name:
        return HOBBY_ITEM_SUGGESTIONS["fitness"]
    if "cook" in name or "bake" in name:
        return HOBBY_ITEM_SUGGESTIONS["cooking"]
    if "travel" in name or "trip" in name:
        return HOBBY_ITEM_SUGGESTIONS["travel"]
    if "photo" in name or "camera" in name:
        return HOBBY_ITEM_SUGGESTIONS["photography"]
    if "code" in name or "program" in name or "develop" in name:
        return HOBBY_ITEM_SUGGESTIONS["coding"]
    if "art" in name or "draw" in name or "paint" in name:
        return HOBBY_ITEM_SUGGESTIONS["art"]

    merged = []
    for values in HOBBY_ITEM_SUGGESTIONS.values():
        merged.extend(values)
    return merged


def home_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "landing.html")


def register_view(request):
    selected_hobbies = []
    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"
    if request.method == "POST":
        form = RegisterForm(request.POST)
        selected_hobbies = request.POST.getlist("hobbies")
        if form.is_valid():
            user = form.save()
            selected_hobbies = form.cleaned_data.get("hobbies", [])
            for hobby_name in selected_hobbies:
                Hobby.objects.create(
                    user=user,
                    name=hobby_name,
                    description=f"I enjoy {hobby_name.lower()}.",
                )
            login(request, user)
            if is_ajax:
                return JsonResponse({"success": True, "redirect_url": reverse("dashboard")})
            return redirect("dashboard")
        _remap_register_password_errors(form)
        if is_ajax:
            return JsonResponse(
                {
                    "success": False,
                    "errors": form.errors.get_json_data(),
                },
                status=400,
            )
    else:
        form = RegisterForm()
    return render(
        request,
        "users_register.html",
        {
            "form": form,
            "hobby_suggestions": HOBBY_SUGGESTIONS,
            "selected_hobbies": selected_hobbies,
        },
    )


@login_required
def dashboard_view(request):
    user = request.user
    total_posts = Post.objects.filter(author=user).count()
    total_hobbies = Hobby.objects.filter(user=user).count()
    user_posts = Post.objects.filter(author=user).order_by("-created_at")
    user_hobbies = Hobby.objects.filter(user=user).order_by("-created_at")
    likes_count = (
        Post.objects.filter(author=user)
        .annotate(like_count=Count("likes"))
        .aggregate(total=Sum("like_count"))
        .get("total")
        or 0
    )
    followers_count = Follow.objects.filter(following=user).count()
    completed_hobbies = HobbyItem.objects.filter(hobby__user=user, status="done").count()
    chat_sessions = user.chat_sessions.prefetch_related('participants') if hasattr(user, 'chat_sessions') else []

    context = {
        "total_posts": total_posts,
        "total_hobbies": total_hobbies,
        "user_posts": user_posts,
        "user_hobbies": user_hobbies,
        "likes_count": likes_count,
        "followers_count": followers_count,
        "completed_hobbies": completed_hobbies,
        "chat_sessions": chat_sessions,
        "post_form": PostForm(),
        "skills_preview": Skill.objects.all().order_by("-created_at")[:6],
    }
    return render(request, "users_dashboard.html", context)


@login_required
def profile_view(request, username=None):
    """Display user profile with all hobbies, posts, likes, comments, and hobby items."""
    if username:
        profile_user = get_object_or_404(User, username=username)
    else:
        profile_user = request.user
    
    is_own_profile = profile_user == request.user
    
    # Get or create profile
    try:
        profile = Profile.objects.get(user=profile_user)
    except Profile.DoesNotExist:
        profile = None
    
    # Get all posts
    user_posts = Post.objects.filter(author=profile_user).order_by("-created_at")
    total_posts = user_posts.count()
    
    # Get all hobbies
    user_hobbies = Hobby.objects.filter(user=profile_user).order_by("-created_at")
    total_hobbies = user_hobbies.count()
    
    # Calculate total likes received
    total_likes = (
        Post.objects.filter(author=profile_user)
        .annotate(like_count=Count("likes"))
        .aggregate(total=Sum("like_count"))
        .get("total")
        or 0
    )
    
    # Get followers and following count
    followers_count = Follow.objects.filter(following=profile_user).count()
    following_count = Follow.objects.filter(follower=profile_user).count()
    
    # Check if current user follows this user
    is_following = False
    if not is_own_profile:
        is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()
    
    # Get all comments made by the user
    user_comments = Comment.objects.filter(author=profile_user).order_by("-created_at")
    total_comments = user_comments.count()
    recent_comments = user_comments[:5]
    
    # Get all hobby items grouped by status
    all_hobby_items = HobbyItem.objects.filter(hobby__user=profile_user)
    completed_hobby_items = all_hobby_items.filter(status=HobbyItem.STATUS_DONE).count()
    in_progress_hobby_items = all_hobby_items.filter(status=HobbyItem.STATUS_IN_PROGRESS).count()
    
    completed_items = all_hobby_items.filter(status=HobbyItem.STATUS_DONE).order_by("-updated_at")
    in_progress_items = all_hobby_items.filter(status=HobbyItem.STATUS_IN_PROGRESS).order_by("-updated_at")
    want_items = all_hobby_items.filter(status=HobbyItem.STATUS_WANT).order_by("-created_at")
    
    hobby_items = all_hobby_items.order_by("-created_at")
    
    context = {
        "profile_user": profile_user,
        "profile": profile,
        "user_posts": user_posts,
        "user_hobbies": user_hobbies,
        "total_posts": total_posts,
        "total_hobbies": total_hobbies,
        "total_likes": total_likes,
        "total_comments": total_comments,
        "recent_comments": recent_comments,
        "followers_count": followers_count,
        "following_count": following_count,
        "is_following": is_following,
        "is_own_profile": is_own_profile,
        "completed_hobby_items": completed_hobby_items,
        "in_progress_hobby_items": in_progress_hobby_items,
        "completed_items": completed_items,
        "in_progress_items": in_progress_items,
        "want_items": want_items,
        "hobby_items": hobby_items,
    }
    
    return render(request, "profile.html", context)


@login_required
def edit_profile_view(request):
    """Edit user profile information."""
    user = request.user
    try:
        profile = Profile.objects.get(user=user)
    except Profile.DoesNotExist:
        profile = None
    
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile, user=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("profile")
    else:
        initial_data = {
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
        }
        form = ProfileForm(instance=profile, user=user, initial=initial_data)
    
    context = {
        "form": form,
        "profile_user": user,
    }
    return render(request, "edit_profile.html", context)


@login_required
def hobby_list(request):
    hobbies = Hobby.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "hobbies_list.html", {"hobbies": hobbies})


@login_required
def hobby_create(request):
    if request.method == "POST":
        form = HobbyForm(request.POST)
        if form.is_valid():
            hobby = form.save(commit=False)
            hobby.user = request.user
            hobby.save()
            return redirect("hobby_list")
    else:
        form = HobbyForm()
    return render(request, "hobbies_form.html", {"form": form, "hobby_suggestions": HOBBY_SUGGESTIONS})


@login_required
def hobby_update(request, pk):
    hobby = get_object_or_404(Hobby, pk=pk, user=request.user)

    if request.method == "POST":
        form = HobbyForm(request.POST, instance=hobby)
        if form.is_valid():
            form.save()
            return redirect("hobby_list")
    else:
        form = HobbyForm(instance=hobby)

    return render(request, "hobbies_form.html", {"form": form, "hobby_suggestions": HOBBY_SUGGESTIONS})


@login_required
def hobby_delete(request, pk):
    hobby = get_object_or_404(Hobby, pk=pk, user=request.user)
    hobby.delete()
    return redirect("hobby_list")


@login_required
def hobby_tracker(request, pk):
    hobby = get_object_or_404(Hobby, pk=pk, user=request.user)
    items = hobby.items.all().order_by("-updated_at")
    form = HobbyItemForm()

    context = {
        "hobby": hobby,
        "form": form,
        "want_items": items.filter(status=HobbyItem.STATUS_WANT),
        "in_progress_items": items.filter(status=HobbyItem.STATUS_IN_PROGRESS),
        "done_items": items.filter(status=HobbyItem.STATUS_DONE),
    }
    return render(request, "hobby_tracker.html", context)


@login_required
def hobby_item_add(request, pk):
    hobby = get_object_or_404(Hobby, pk=pk, user=request.user)
    if request.method == "POST":
        form = HobbyItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.hobby = hobby
            item.save()
    return redirect("hobby_tracker", pk=hobby.pk)


@login_required
def hobby_item_suggestions(request, pk):
    hobby = get_object_or_404(Hobby, pk=pk, user=request.user)
    query = (request.GET.get("q") or "").strip().lower()
    pool = _item_suggestion_pool(hobby.name)

    if not query:
        suggestions = pool[:10]
    else:
        starts = [item for item in pool if item.lower().startswith(query)]
        contains = [item for item in pool if query in item.lower() and item not in starts]
        suggestions = (starts + contains)[:10]

    return JsonResponse({"suggestions": suggestions})


@login_required
def hobby_item_update_status(request, item_id):
    item = get_object_or_404(HobbyItem, pk=item_id, hobby__user=request.user)
    if request.method == "POST":
        next_status = request.POST.get("status")
        valid_statuses = {
            HobbyItem.STATUS_WANT,
            HobbyItem.STATUS_IN_PROGRESS,
            HobbyItem.STATUS_DONE,
        }
        if next_status in valid_statuses:
            item.status = next_status
            item.save(update_fields=["status", "updated_at"])
    return redirect("hobby_tracker", pk=item.hobby.pk)


@login_required
def hobby_item_delete(request, item_id):
    item = get_object_or_404(HobbyItem, pk=item_id, hobby__user=request.user)
    hobby_pk = item.hobby.pk
    if request.method == "POST":
        item.delete()
    return redirect("hobby_tracker", pk=hobby_pk)


@login_required
def post_feed(request):
    posts = Post.objects.all().order_by("-created_at").prefetch_related("comments__author", "likes")

    my_hobbies = set(
        h.strip().lower()
        for h in Hobby.objects.filter(user=request.user).values_list("name", flat=True)
        if h and h.strip()
    )
    suggested_users = []
    if my_hobbies:
        candidates = User.objects.exclude(id=request.user.id).prefetch_related("hobbies")
        ranked = []
        for candidate in candidates:
            candidate_hobbies = set(
                h.name.strip().lower()
                for h in candidate.hobbies.all()
                if h.name and h.name.strip()
            )
            shared = len(my_hobbies.intersection(candidate_hobbies))
            if shared > 0:
                ranked.append((shared, candidate))
        ranked.sort(key=lambda item: (-item[0], item[1].username.lower()))
        for shared_count, user_obj in ranked[:6]:
            user_obj.shared_hobbies = shared_count
            suggested_users.append(user_obj)

    following_ids = set(Follow.objects.filter(follower=request.user).values_list("following_id", flat=True))
    for profile_user in suggested_users:
        profile_user.is_following = profile_user.id in following_ids

    for post in posts:
        post.like_count = post.likes.count()
        post.recent_comments = list(post.comments.all()[:3])

    return render(
        request,
        "posts_feed.html",
        {
            "posts": posts,
            "suggested_users": suggested_users,
        },
    )


@login_required
def post_create(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect(request.POST.get("next") or "post_list")
    else:
        form = PostForm()

    return render(request, "post_create.html", {"form": form})


@login_required
def like_post(request, pk):
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    post = get_object_or_404(Post, pk=pk)

    if request.user in post.likes.all():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
        if post.author != request.user:
            preferences, _ = NotificationPreference.objects.get_or_create(user=post.author)
            if preferences.likes_enabled:
                Notification.objects.create(
                    recipient=post.author,
                    sender=request.user,
                    post=post,
                    message=f"{request.user.username} liked your post.",
                    notification_type=Notification.TYPE_LIKE,
                )

    return JsonResponse({"liked": liked, "total_likes": post.total_likes()})


@login_required
def add_comment(request, pk):
    if request.method != "POST":
        return redirect("post_list")

    post = get_object_or_404(Post, pk=pk)
    content = (request.POST.get("content") or "").strip()
    if not content:
        return redirect("post_list")

    Comment.objects.create(
        post=post,
        author=request.user,
        content=content,
    )

    if post.author != request.user:
        preferences, _ = NotificationPreference.objects.get_or_create(user=post.author)
        if preferences.comments_enabled:
            Notification.objects.create(
                recipient=post.author,
                sender=request.user,
                post=post,
                message=f"{request.user.username} commented on your post.",
                notification_type=Notification.TYPE_COMMENT,
            )

    return redirect("post_list")


@login_required
def notification_list(request):
    preferences, _ = NotificationPreference.objects.get_or_create(user=request.user)
    allowed_types = [Notification.TYPE_SYSTEM]
    if preferences.likes_enabled:
        allowed_types.append(Notification.TYPE_LIKE)
    if preferences.comments_enabled:
        allowed_types.append(Notification.TYPE_COMMENT)
    if preferences.follows_enabled:
        allowed_types.append(Notification.TYPE_FOLLOW)
    if preferences.messages_enabled:
        allowed_types.append(Notification.TYPE_MESSAGE)

    notifications = Notification.objects.filter(
        recipient=request.user,
        notification_type__in=allowed_types,
    ).order_by("-created_at")
    following_ids = set(Follow.objects.filter(follower=request.user).values_list("following_id", flat=True))

    type_meta = {
        Notification.TYPE_LIKE: ("Like", "bi-heart-fill", "notif-like"),
        Notification.TYPE_COMMENT: ("Comment", "bi-chat-left-text-fill", "notif-comment"),
        Notification.TYPE_FOLLOW: ("Follow", "bi-person-plus-fill", "notif-follow"),
        Notification.TYPE_MESSAGE: ("Message", "bi-envelope-fill", "notif-message"),
        Notification.TYPE_SYSTEM: ("System", "bi-info-circle-fill", "notif-system"),
    }
    for n in notifications:
        label, icon, css = type_meta.get(
            n.notification_type,
            ("Update", "bi-bell-fill", "notif-system"),
        )
        n.type_label = label
        n.type_icon = icon
        n.type_css = css
        n.can_follow_back = (
            n.notification_type == Notification.TYPE_FOLLOW
            and n.sender_id != request.user.id
            and n.sender_id not in following_ids
        )

    notifications.update(is_read=True)

    return render(request, "notifications_list.html", {"notifications": notifications, "preferences": preferences})


@login_required
def update_notification_settings(request):
    if request.method != "POST":
        return redirect("notification_list")

    preferences, _ = NotificationPreference.objects.get_or_create(user=request.user)
    preferences.likes_enabled = bool(request.POST.get("likes_enabled"))
    preferences.comments_enabled = bool(request.POST.get("comments_enabled"))
    preferences.follows_enabled = bool(request.POST.get("follows_enabled"))
    preferences.messages_enabled = bool(request.POST.get("messages_enabled"))
    preferences.save()
    messages.success(request, "Notification settings updated.")
    return redirect("notification_list")


@login_required
def toggle_follow(request, user_id):
    redirect_to = request.POST.get("next") or request.GET.get("next") or "post_list"

    if request.method != "POST":
        return redirect(redirect_to)

    target_user = get_object_or_404(User, id=user_id)
    if target_user == request.user:
        return redirect(redirect_to)

    relation = Follow.objects.filter(follower=request.user, following=target_user)
    if relation.exists():
        relation.delete()
    else:
        Follow.objects.create(follower=request.user, following=target_user)
        preferences, _ = NotificationPreference.objects.get_or_create(user=target_user)
        if preferences.follows_enabled:
            Notification.objects.create(
                recipient=target_user,
                sender=request.user,
                message=f"{request.user.username} started following you.",
                notification_type=Notification.TYPE_FOLLOW,
            )

    return redirect(redirect_to)


@login_required
def chat_home(request):
    users = User.objects.exclude(id=request.user.id)
    return render(request, "chat_home.html", {"users": users})


@login_required
def chat_room(request, username):
    receiver = get_object_or_404(User, username=username)
    # Ensure a ChatSession exists between these two users so WebSocket connect is allowed
    session_qs = ChatSession.objects.filter(participants=request.user).filter(participants=receiver)
    if not session_qs.exists():
        session = ChatSession.objects.create()
        session.participants.set([request.user, receiver])
        session.save()

    chat_messages = Message.objects.filter(
        Q(sender=request.user, receiver=receiver) | Q(sender=receiver, receiver=request.user)
    ).order_by("timestamp")

    # Mark unread messages (sent to the current user) in this conversation as read
    Message.objects.filter(sender=receiver, receiver=request.user, is_read=False).update(is_read=True)
    return render(
        request,
        "chat_room.html",
        {
            "receiver": receiver,
            "chat_messages": chat_messages,
        },
    )



# ============================================================================
# WALLET VIEW
# ============================================================================
@login_required
def wallet_view(request):
    """Display user wallet with tokens and balance"""
    from .models import UserWallet, Transaction, CourseEnrollment
    
    user = request.user
    wallet, created = UserWallet.objects.get_or_create(user=user)
    
    # Get recent transactions
    transactions = Transaction.objects.filter(user=user).order_by('-timestamp')[:20]
    
    # Get enrolled courses
    enrollments = CourseEnrollment.objects.filter(user=user).select_related('course').order_by('-enrolled_at')
    
    # Calculate summary
    total_earned = Transaction.objects.filter(
        user=user, 
        transaction_type='EARN'
    ).aggregate(Sum('tokens_involved'))['tokens_involved__sum'] or 0
    
    total_converted = Transaction.objects.filter(
        user=user,
        transaction_type='CONVERT'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    total_spent = Transaction.objects.filter(
        user=user,
        transaction_type='PURCHASE'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    context = {
        'wallet': wallet,
        'transactions': transactions,
        'enrollments': enrollments,
        'total_earned': total_earned,
        'total_converted': float(total_converted or 0),
        'total_spent': float(total_spent or 0),
    }
    
    return render(request, 'wallet.html', context)
