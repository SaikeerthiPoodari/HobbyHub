from rest_framework import serializers
from .models import User, Course, Transaction, CourseEnrollment, UserWallet


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'date_joined',
        ]
        read_only_fields = ['id', 'date_joined']


class UserWalletSerializer(serializers.ModelSerializer):
    """Serializer for UserWallet model - includes wallet information"""
    user_details = UserSerializer(source='user', read_only=True)
    
    class Meta:
        model = UserWallet
        fields = [
            'id',
            'user',
            'user_details',
            'tokens',
            'wallet_balance',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at', 'tokens', 'wallet_balance']


class WalletDetailSerializer(serializers.ModelSerializer):
    """Detailed wallet serializer with transaction history"""
    recent_transactions = serializers.SerializerMethodField()
    conversion_rate = serializers.SerializerMethodField()
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = UserWallet
        fields = [
            'id',
            'username',
            'tokens',
            'wallet_balance',
            'recent_transactions',
            'conversion_rate',
        ]
        read_only_fields = ['id', 'username', 'tokens', 'wallet_balance']
    
    def get_recent_transactions(self, obj):
        """Get last 10 transactions for the user"""
        transactions = Transaction.objects.filter(user=obj.user)[:10]
        return TransactionSerializer(transactions, many=True).data
    
    def get_conversion_rate(self, obj):
        """Return the conversion rate info (3 tokens = ₹1)"""
        return {
            'tokens': 3,
            'rupees': 1,
            'display': '3 HobbyTokens = ₹1'
        }


class CourseSerializer(serializers.ModelSerializer):
    """Serializer for Course model"""
    enrollment_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = [
            'id',
            'title',
            'description',
            'price',
            'is_active',
            'created_at',
            'updated_at',
            'enrollment_count',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_enrollment_count(self, obj):
        """Get number of users enrolled in the course"""
        return obj.enrollments.count()


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for Transaction model"""
    user_username = serializers.CharField(source='user.username', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True, allow_null=True)
    
    class Meta:
        model = Transaction
        fields = [
            'id',
            'user',
            'user_username',
            'transaction_type',
            'amount',
            'tokens_involved',
            'course',
            'course_title',
            'description',
            'timestamp',
        ]
        read_only_fields = ['id', 'user', 'timestamp']


class CourseEnrollmentSerializer(serializers.ModelSerializer):
    """Serializer for CourseEnrollment"""
    course_details = CourseSerializer(source='course', read_only=True)
    
    class Meta:
        model = CourseEnrollment
        fields = [
            'id',
            'course',
            'course_details',
            'enrolled_at',
            'completed',
        ]
        read_only_fields = ['id', 'enrolled_at']


class ConvertTokensRequestSerializer(serializers.Serializer):
    """Serializer for token conversion requests"""
    tokens = serializers.IntegerField(min_value=3, required=True)
    
    def validate_tokens(self, value):
        """Validate that tokens are in multiples of 3 (3 tokens = ₹1)"""
        if value % 3 != 0:
            raise serializers.ValidationError("Tokens must be in multiples of 3")
        return value


class PurchaseCourseRequestSerializer(serializers.Serializer):
    """Serializer for course purchase requests"""
    course_id = serializers.IntegerField(required=True)
    
    def validate_course_id(self, value):
        """Validate that course exists"""
        try:
            Course.objects.get(id=value)
        except Course.DoesNotExist:
            raise serializers.ValidationError("Course does not exist")
        return value


class EarnTokensRequestSerializer(serializers.Serializer):
    """Serializer for earning tokens"""
    tokens = serializers.IntegerField(min_value=1, required=True)
    description = serializers.CharField(max_length=255, required=False, allow_blank=True)


class WalletBalanceSerializer(serializers.Serializer):
    """Serializer for wallet balance response"""
    user_id = serializers.IntegerField()
    username = serializers.CharField()
    tokens = serializers.IntegerField()
    wallet_balance = serializers.DecimalField(max_digits=10, decimal_places=2)
    message = serializers.CharField()


class ConversionResponseSerializer(serializers.Serializer):
    """Serializer for conversion response"""
    user_id = serializers.IntegerField()
    tokens_converted = serializers.IntegerField()
    amount_added = serializers.DecimalField(max_digits=10, decimal_places=2)
    remaining_tokens = serializers.IntegerField()
    new_wallet_balance = serializers.DecimalField(max_digits=10, decimal_places=2)
    message = serializers.CharField()


class PurchaseResponseSerializer(serializers.Serializer):
    """Serializer for purchase response"""
    success = serializers.BooleanField()
    user_id = serializers.IntegerField()
    course_id = serializers.IntegerField()
    amount_deducted = serializers.DecimalField(max_digits=10, decimal_places=2)
    new_wallet_balance = serializers.DecimalField(max_digits=10, decimal_places=2)
    message = serializers.CharField()
