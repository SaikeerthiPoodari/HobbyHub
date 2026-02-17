"""
URL routing for wallet APIs
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .wallet_views import (
    WalletDetailAPIView,
    EarnTokensAPIView,
    ConvertTokensAPIView,
    PurchaseCourseAPIView,
    CourseViewSet,
    TransactionViewSet,
)

# Create router for viewsets
router = DefaultRouter()
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'transactions', TransactionViewSet, basename='transaction')

urlpatterns = [
    # Wallet endpoints
    path('wallet/', WalletDetailAPIView.as_view(), name='wallet-detail'),
    path('earn-tokens/', EarnTokensAPIView.as_view(), name='earn-tokens'),
    path('convert/', ConvertTokensAPIView.as_view(), name='convert-tokens'),
    path('purchase/', PurchaseCourseAPIView.as_view(), name='purchase-course'),
    
    # ViewSet routes (courses and transactions)
    path('', include(router.urls)),
]
