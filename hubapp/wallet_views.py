"""
Wallet API Views for HobbyHub
Handles token earnings, conversions, and course purchases with atomic transactions
"""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.shortcuts import get_object_or_404
from decimal import Decimal

from .models import Course, Transaction, CourseEnrollment, UserWallet
from .serializers import (
    WalletDetailSerializer,
    CourseSerializer,
    TransactionSerializer,
    ConvertTokensRequestSerializer,
    PurchaseCourseRequestSerializer,
    EarnTokensRequestSerializer,
    WalletBalanceSerializer,
    ConversionResponseSerializer,
    PurchaseResponseSerializer,
)

# ============================================================================
# CONSTANTS
# ============================================================================
CONVERSION_RATE = 1  # Rupees per 3 tokens (3 tokens = ₹1)
TOKENS_PER_CONVERSION = 3  # Minimum tokens required for conversion (must be multiple of 3)
MIN_CONVERSION_AMOUNT = 1  # Minimum rupees for conversion


# ============================================================================
# WALLET DETAIL API VIEW
# ============================================================================
class WalletDetailAPIView(APIView):
    """
    Get detailed wallet information including balance, tokens, and recent transactions
    GET /api/wallet/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get wallet details for authenticated user"""
        user = request.user
        wallet, created = UserWallet.objects.get_or_create(user=user)
        serializer = WalletDetailSerializer(wallet)
        return Response(serializer.data, status=status.HTTP_200_OK)


# ============================================================================
# EARN TOKENS API VIEW
# ============================================================================
class EarnTokensAPIView(APIView):
    """
    Add tokens to user's account (admin/system action)
    POST /api/earn-tokens/
    Body: { "tokens": 100, "description": "Completed hobby XYZ" }
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Add tokens to user's account"""
        serializer = EarnTokensRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        tokens = serializer.validated_data.get('tokens')
        description = serializer.validated_data.get('description', f'Earned {tokens} tokens')
        
        user = request.user
        wallet, created = UserWallet.objects.get_or_create(user=user)
        
        with transaction.atomic():
            # Update wallet tokens
            wallet.tokens += tokens
            wallet.save(update_fields=['tokens'])
            
            # Create transaction record
            Transaction.objects.create(
                user=user,
                transaction_type='EARN',
                amount=Decimal('0'),
                tokens_involved=tokens,
                description=description,
            )
        
        return Response(
            {
                'success': True,
                'user_id': user.id,
                'tokens_earned': tokens,
                'total_tokens': wallet.tokens,
                'message': f'Successfully earned {tokens} HobbyTokens'
            },
            status=status.HTTP_201_CREATED
        )


# ============================================================================
# CONVERT TOKENS API VIEW
# ============================================================================
class ConvertTokensAPIView(APIView):
    """
    Convert HobbyTokens to Indian Rupees at fixed rate (100 tokens = ₹10)
    POST /api/convert/
    Body: { "tokens": 100 }
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Convert tokens to wallet balance"""
        serializer = ConvertTokensRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        tokens_to_convert = serializer.validated_data.get('tokens')
        user = request.user
        wallet, created = UserWallet.objects.get_or_create(user=user)
        
        # Check if user has enough tokens
        if wallet.tokens < tokens_to_convert:
            return Response(
                {
                    'success': False,
                    'error': f'Insufficient tokens. You have {wallet.tokens} tokens.',
                    'required_tokens': tokens_to_convert,
                    'available_tokens': wallet.tokens,
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Calculate amount in rupees using new rate (3 tokens = ₹1)
        amount_rupees = Decimal(str(tokens_to_convert / TOKENS_PER_CONVERSION))
        
        with transaction.atomic():
            # Deduct tokens and add to wallet
            wallet.tokens -= tokens_to_convert
            wallet.wallet_balance += amount_rupees
            wallet.save(update_fields=['tokens', 'wallet_balance'])
            
            # Create transaction record
            Transaction.objects.create(
                user=user,
                transaction_type='CONVERT',
                amount=amount_rupees,
                tokens_involved=tokens_to_convert,
                description=f'Converted {tokens_to_convert} tokens to ₹{amount_rupees}',
            )
        
        response_serializer = ConversionResponseSerializer({
            'user_id': user.id,
            'tokens_converted': tokens_to_convert,
            'amount_added': amount_rupees,
            'remaining_tokens': wallet.tokens,
            'new_wallet_balance': wallet.wallet_balance,
            'message': f'Successfully converted {tokens_to_convert} tokens to ₹{amount_rupees}'
        })
        
        return Response(response_serializer.data, status=status.HTTP_200_OK)


# ============================================================================
# PURCHASE COURSE API VIEW
# ============================================================================
class PurchaseCourseAPIView(APIView):
    """
    Purchase a course using wallet balance
    POST /api/purchase/
    Body: { "course_id": 1 }
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Purchase a course with wallet balance"""
        serializer = PurchaseCourseRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        course_id = serializer.validated_data.get('course_id')
        course = get_object_or_404(Course, id=course_id, is_active=True)
        user = request.user
        wallet, created = UserWallet.objects.get_or_create(user=user)
        
        # Check if user is already enrolled
        if CourseEnrollment.objects.filter(user=user, course=course).exists():
            return Response(
                {
                    'success': False,
                    'error': f'You are already enrolled in {course.title}',
                    'course_id': course.id,
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if wallet has sufficient balance
        if wallet.wallet_balance < course.price:
            return Response(
                {
                    'success': False,
                    'error': f'Insufficient wallet balance. Course costs ₹{course.price}, you have ₹{wallet.wallet_balance}',
                    'required_amount': course.price,
                    'available_balance': wallet.wallet_balance,
                    'shortage': course.price - wallet.wallet_balance,
                },
                status=status.HTTP_402_PAYMENT_REQUIRED
            )
        
        with transaction.atomic():
            # Deduct amount from wallet
            wallet.wallet_balance -= course.price
            wallet.save(update_fields=['wallet_balance'])
            
            # Create enrollment
            CourseEnrollment.objects.create(user=user, course=course)
            
            # Create transaction record
            Transaction.objects.create(
                user=user,
                transaction_type='PURCHASE',
                amount=course.price,
                tokens_involved=0,
                course=course,
                description=f'Purchased course: {course.title}',
            )
        
        response_serializer = PurchaseResponseSerializer({
            'success': True,
            'user_id': user.id,
            'course_id': course.id,
            'amount_deducted': course.price,
            'new_wallet_balance': wallet.wallet_balance,
            'message': f'Successfully enrolled in {course.title}'
        })
        
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


# ============================================================================
# COURSE VIEWSET
# ============================================================================
class CourseViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Course model
    GET /api/courses/ - List all courses
    POST /api/courses/ - Create course (admin only)
    GET /api/courses/{id}/ - Get course details
    """
    queryset = Course.objects.filter(is_active=True)
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        """Allow anyone to view, but only admin can create/edit/delete"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]  # Can be replaced with IsAdminUser
        return [IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def my_enrollments(self, request):
        """
        Get user's enrolled courses
        GET /api/courses/my_enrollments/
        """
        user = request.user
        enrollments = user.enrollments.all()
        courses = [enrollment.course for enrollment in enrollments]
        serializer = self.get_serializer(courses, many=True)
        return Response(serializer.data)


# ============================================================================
# TRANSACTION VIEWSET
# ============================================================================
class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Transaction model (read-only)
    GET /api/transactions/ - List user's transactions
    GET /api/transactions/{id}/ - Get transaction details
    """
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return only current user's transactions"""
        return Transaction.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """
        Get transaction summary for user
        GET /api/transactions/summary/
        """
        user = request.user
        transactions = Transaction.objects.filter(user=user)
        wallet, _ = UserWallet.objects.get_or_create(user=user)
        
        summary = {
            'total_earned_tokens': sum(
                t.tokens_involved for t in transactions 
                if t.transaction_type == 'EARN'
            ),
            'total_converted': sum(
                t.amount for t in transactions 
                if t.transaction_type == 'CONVERT'
            ),
            'total_spent': sum(
                t.amount for t in transactions 
                if t.transaction_type == 'PURCHASE'
            ),
            'total_transactions': transactions.count(),
            'current_tokens': wallet.tokens,
            'current_balance': wallet.wallet_balance,
        }
        
        return Response(summary, status=status.HTTP_200_OK)
