from django.contrib import admin

from .models import (
    AIInteraction,
    ChatSession,
    Comment,
    Course,
    CourseEnrollment,
    Follow,
    Hobby,
    HobbyItem,
    Message,
    Notification,
    NotificationPreference,
    Post,
    Profile,
    Transaction,
    UserToken,
    UserWallet,
)


admin.site.site_header = "HobbyHub Admin"
admin.site.site_title = "HobbyHub Admin Portal"

admin.site.register(Profile)
admin.site.register(Hobby)
admin.site.register(HobbyItem)
admin.site.register(Post)
admin.site.register(Comment)
admin.site.register(Notification)
admin.site.register(NotificationPreference)
admin.site.register(Follow)
admin.site.register(Message)
admin.site.register(ChatSession)
admin.site.register(AIInteraction)
admin.site.register(UserToken)


# ============================================================================
# WALLET ADMIN REGISTRATION
# ============================================================================
@admin.register(UserWallet)
class UserWalletAdmin(admin.ModelAdmin):
    """Admin interface for UserWallet model"""
    list_display = ('user', 'tokens', 'wallet_balance', 'updated_at')
    list_filter = ('updated_at',)
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Wallet Balance', {
            'fields': ('tokens', 'wallet_balance')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Admin interface for Course model"""
    list_display = ('title', 'price', 'is_active', 'get_enrollment_count', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'description')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Course Information', {
            'fields': ('title', 'description')
        }),
        ('Pricing', {
            'fields': ('price',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_enrollment_count(self, obj):
        """Display enrollment count in list view"""
        return obj.enrollments.count()
    get_enrollment_count.short_description = 'Enrollments'


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    """Admin interface for Transaction model"""
    list_display = ('get_user', 'transaction_type', 'amount', 'tokens_involved', 'timestamp')
    list_filter = ('transaction_type', 'timestamp')
    search_fields = ('user__username', 'user__email', 'description')
    readonly_fields = ('user', 'timestamp')
    
    fieldsets = (
        ('Transaction Information', {
            'fields': ('user', 'transaction_type')
        }),
        ('Financial Details', {
            'fields': ('amount', 'tokens_involved')
        }),
        ('Related Data', {
            'fields': ('course', 'description'),
            'classes': ('collapse',)
        }),
        ('Timestamp', {
            'fields': ('timestamp',),
            'classes': ('collapse',)
        }),
    )
    
    def get_user(self, obj):
        """Display user username"""
        return obj.user.username
    get_user.short_description = 'User'
    
    def has_add_permission(self, request):
        """Prevent manual transaction creation"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Prevent transaction deletion for audit trail"""
        return False
    
    def get_readonly_fields(self, request, obj=None):
        """Make all fields readonly"""
        if obj:
            return self.readonly_fields + ['transaction_type', 'amount', 'tokens_involved', 'course', 'description']
        return self.readonly_fields


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    """Admin interface for CourseEnrollment model"""
    list_display = ('get_user', 'get_course', 'enrolled_at', 'completed')
    list_filter = ('completed', 'enrolled_at')
    search_fields = ('user__username', 'course__title')
    readonly_fields = ('enrolled_at',)
    
    fieldsets = (
        ('Enrollment Information', {
            'fields': ('user', 'course', 'enrolled_at')
        }),
        ('Status', {
            'fields': ('completed',)
        }),
    )
    
    def get_user(self, obj):
        """Display user username"""
        return obj.user.username
    get_user.short_description = 'User'
    
    def get_course(self, obj):
        """Display course title"""
        return obj.course.title
    get_course.short_description = 'Course'
