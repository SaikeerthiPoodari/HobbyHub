from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal





class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    # Use FileField to avoid requiring Pillow for ImageField checks in some envs
    profile_pic = models.FileField(upload_to="profiles/", blank=True, null=True)

    def __str__(self):
        return self.user.username


# ============================================================================
# WALLET & USER TOKENS MODEL
# ============================================================================
class UserWallet(models.Model):
    """User wallet with tokens and balance tracking"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="wallet")
    tokens = models.IntegerField(default=0, help_text="HobbyTokens earned by user")
    wallet_balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Wallet balance in Indian Rupees (₹)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "User Wallet"
        verbose_name_plural = "User Wallets"
    
    def __str__(self):
        return f"Wallet of {self.user.username} - ₹{self.wallet_balance}, {self.tokens} tokens"


class Hobby(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="hobbies")
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class HobbyItem(models.Model):
    STATUS_WANT = "want"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_DONE = "done"
    STATUS_CHOICES = [
        (STATUS_WANT, "Want to Start"),
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_DONE, "Completed"),
    ]

    hobby = models.ForeignKey(Hobby, on_delete=models.CASCADE, related_name="items")
    title = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_WANT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.hobby.name})"


class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, related_name="liked_posts", blank=True)

    def total_likes(self):
        return self.likes.count()

    def __str__(self):
        return self.title


class Notification(models.Model):
    TYPE_LIKE = "like"
    TYPE_FOLLOW = "follow"
    TYPE_COMMENT = "comment"
    TYPE_MESSAGE = "message"
    TYPE_SYSTEM = "system"
    TYPE_CHOICES = [
        (TYPE_LIKE, "Like"),
        (TYPE_FOLLOW, "Follow"),
        (TYPE_COMMENT, "Comment"),
        (TYPE_MESSAGE, "Message"),
        (TYPE_SYSTEM, "System"),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, null=True, blank=True)
    message = models.CharField(max_length=255)
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_SYSTEM)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender} -> {self.recipient}"


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_messages")
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name="received_messages")
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender} -> {self.receiver}"


class ChatSession(models.Model):
    participants = models.ManyToManyField(User, related_name="chat_sessions")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        names = ", ".join([p.username for p in self.participants.all()])
        return f"ChatSession {self.id} with {names}"


class AIInteraction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    user_input = models.TextField()
    ai_response = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Interaction at {self.timestamp}"


class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following_relations")
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="follower_relations")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["follower", "following"], name="unique_follow_relation"),
        ]

    def __str__(self):
        return f"{self.follower} follows {self.following}"


class NotificationPreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="notification_preferences")
    likes_enabled = models.BooleanField(default=True)
    comments_enabled = models.BooleanField(default=True)
    follows_enabled = models.BooleanField(default=True)
    messages_enabled = models.BooleanField(default=True)

    def __str__(self):
        return f"Preferences for {self.user.username}"


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comments")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.author} on {self.post}"


class UserToken(models.Model):
    """Track achievement tokens earned by users for completing hobbies"""
    TOKEN_TYPES = [
        ("hobby_10", "Hobby Master - 10 Hobbies Completed"),
        ("hobby_25", "Hobby Expert - 25 Hobbies Completed"),
        ("hobby_50", "Hobby Legend - 50 Hobbies Completed"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_tokens")
    token_type = models.CharField(max_length=20, choices=TOKEN_TYPES)
    earned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ["user", "token_type"]

    def __str__(self):
        return f"{self.user.username} - {self.get_token_type_display()}"


# ============================================================================
# WALLET & COURSE MODELS
# ============================================================================
class Course(models.Model):
    """Course model for users to enroll and purchase"""
    title = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Course price in Indian Rupees (₹)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class Transaction(models.Model):
    """Transaction model to track user's wallet transactions"""
    TRANSACTION_TYPES = [
        ('EARN', 'Token Earned'),
        ('CONVERT', 'Tokens Converted to Rupees'),
        ('PURCHASE', 'Course Purchase'),
        ('REFUND', 'Refund'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="transactions")
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Amount in Rupees (₹)"
    )
    tokens_involved = models.IntegerField(
        default=0,
        help_text="Number of tokens involved in transaction"
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions"
    )
    description = models.CharField(max_length=255, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', '-timestamp']),
            models.Index(fields=['transaction_type']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.transaction_type} - ₹{self.amount}"


class CourseEnrollment(models.Model):
    """Track course enrollments"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['user', 'course']
        ordering = ['-enrolled_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.course.title}"
