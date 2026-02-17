from .models import ChatSession, Message, Notification, NotificationPreference


def unread_notifications(request):
    if not request.user.is_authenticated:
        return {"unread_notifications_count": 0}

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

    count = Notification.objects.filter(
        recipient=request.user,
        is_read=False,
        notification_type__in=allowed_types,
    ).count()
    return {"unread_notifications_count": count}


def chats_for_nav(request):
    """Provide recent chat sessions for the navbar dropdown."""
    if not request.user.is_authenticated:
        return {"nav_chats": [], "nav_chats_count": 0}

    sessions = ChatSession.objects.filter(participants=request.user).prefetch_related("participants")

    entries = []
    for s in sessions:
        other = None
        for p in s.participants.all():
            if p != request.user:
                other = p
                break
        if not other:
            continue

        last_msg = (
            Message.objects.filter(sender__in=[request.user, other], receiver__in=[request.user, other])
            .order_by("-timestamp")
            .first()
        )

        incoming_count = Message.objects.filter(
            sender=other,
            receiver=request.user,
            is_read=False,
        ).count()

        entries.append(
            {
                "session_id": s.id,
                "username": other.username,
                "last_message": last_msg.message if last_msg else "",
                "last_ts": last_msg.timestamp if last_msg else None,
                "incoming_count": incoming_count,
            }
        )

    entries.sort(key=lambda e: e["last_ts"] or 0, reverse=True)
    return {"nav_chats": entries[:8], "nav_chats_count": sum(e["incoming_count"] for e in entries)}
