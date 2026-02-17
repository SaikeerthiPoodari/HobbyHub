# HobbyHub Wallet System Implementation Guide

## Overview

A complete wallet system has been implemented for HobbyHub, allowing users to earn HobbyTokens, convert them into Indian Rupees (₹), and use wallet balance to purchase courses.

**Key Features:**
- Earn HobbyTokens through hobby activities
- Convert tokens to wallet balance at a fixed rate (100 tokens = ₹10)
- Purchase courses using wallet balance
- Track all transactions with detailed history
- Atomic database transactions for safe financial operations
- RESTful API for wallet operations

---

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    WALLET SYSTEM                             │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│  │ HobbyTokens  │      │ Wallet       │      │ Courses      │
│  │ (User Earn)  │─────>│ Balance (₹)  │─────>│ (Purchase)   │
│  └──────────────┘      └──────────────┘      └──────────────┘
│                              │                      │
│                              └──────────────────────┘
│                        Transaction History
│                   (All financial operations tracked)
│
└─────────────────────────────────────────────────────────────┘
```

---

## Database Models

### 1. **UserWallet** (New Model)
Extends user's financial capabilities with token and balance tracking.

```python
class UserWallet(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="wallet")
    tokens = models.IntegerField(default=0)  # HobbyTokens
    wallet_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # ₹
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

### 2. **Course** (New Model)
Courses available for purchase through wallet.

```python
class Course(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)  # In ₹
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
```

### 3. **Transaction** (New Model)
Comprehensive transaction history for auditing and reporting.

```python
class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('EARN', 'Token Earned'),
        ('CONVERT', 'Tokens Converted to Rupees'),
        ('PURCHASE', 'Course Purchase'),
        ('REFUND', 'Refund'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="transactions")
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)  # In ₹
    tokens_involved = models.IntegerField(default=0)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True)
    description = models.CharField(max_length=255, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
```

### 4. **CourseEnrollment** (New Model)
Track user enrollments in courses.

```python
class CourseEnrollment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default=False)
```

---

## API Endpoints

### Base URL: `/api/`

#### 1. **Get Wallet Details**
```
GET /api/wallet/
```

**Authentication:** Required (IsAuthenticated)

**Response (200 OK):**
```json
{
    "id": 1,
    "username": "john_doe",
    "tokens": 500,
    "wallet_balance": "50.00",
    "recent_transactions": [
        {
            "id": 1,
            "transaction_type": "EARN",
            "amount": "10.00",
            "tokens_involved": 100,
            "description": "Completed hobby XYZ",
            "timestamp": "2026-02-16T18:30:00Z"
        }
    ],
    "conversion_rate": {
        "tokens": 100,
        "rupees": 10,
        "display": "100 HobbyTokens = ₹10"
    }
}
```

---

#### 2. **Earn Tokens**
```
POST /api/earn-tokens/
```

**Authentication:** Required (IsAuthenticated)

**Request Body:**
```json
{
    "tokens": 100,
    "description": "Completed hobby XYZ"  // Optional
}
```

**Response (201 Created):**
```json
{
    "success": true,
    "user_id": 1,
    "tokens_earned": 100,
    "total_tokens": 600,
    "message": "Successfully earned 100 HobbyTokens"
}
```

**Error Response (400 Bad Request):**
```json
{
    "tokens": ["This field is required."]
}
```

---

#### 3. **Convert Tokens to Rupees**
```
POST /api/convert/
```

**Authentication:** Required (IsAuthenticated)

**Request Body:**
```json
{
    "tokens": 100
}
```

**Constraints:**
- Tokens must be in multiples of 100
- Minimum tokens for conversion: 100
- Conversion rate: 100 tokens = ₹10

**Response (200 OK):**
```json
{
    "user_id": 1,
    "tokens_converted": 100,
    "amount_added": "10.00",
    "remaining_tokens": 500,
    "new_wallet_balance": "60.00",
    "message": "Successfully converted 100 tokens to ₹10"
}
```

**Error Response (400 Bad Request - Insufficient Tokens):**
```json
{
    "success": false,
    "error": "Insufficient tokens. You have 50 tokens.",
    "required_tokens": 100,
    "available_tokens": 50
}
```

---

#### 4. **Purchase Course**
```
POST /api/purchase/
```

**Authentication:** Required (IsAuthenticated)

**Request Body:**
```json
{
    "course_id": 1
}
```

**Response (201 Created):**
```json
{
    "success": true,
    "user_id": 1,
    "course_id": 1,
    "amount_deducted": "99.99",
    "new_wallet_balance": "0.01",
    "message": "Successfully enrolled in Advanced Django"
}
```

**Error Response (402 Payment Required - Insufficient Balance):**
```json
{
    "success": false,
    "error": "Insufficient wallet balance. Course costs ₹99.99, you have ₹50.00",
    "required_amount": "99.99",
    "available_balance": "50.00",
    "shortage": "49.99"
}
```

**Error Response (400 Bad Request - Already Enrolled):**
```json
{
    "success": false,
    "error": "You are already enrolled in Advanced Django",
    "course_id": 1
}
```

---

#### 5. **List Courses**
```
GET /api/courses/
```

**Authentication:** Required (IsAuthenticated)

**Query Parameters:**
- `page`: Page number for pagination (default: 1)

**Response (200 OK):**
```json
{
    "count": 2,
    "next": null,
    "previous": null,
    "results": [
        {
            "id": 1,
            "title": "Advanced Django",
            "description": "Master Django web framework",
            "price": "99.99",
            "is_active": true,
            "created_at": "2026-02-16T18:00:00Z",
            "updated_at": "2026-02-16T18:00:00Z",
            "enrollment_count": 5
        }
    ]
}
```

---

#### 6. **Get Course Details**
```
GET /api/courses/{id}/
```

**Authentication:** Required (IsAuthenticated)

**Response (200 OK):** Same as course list item

---

#### 7. **Get User's Course Enrollments**
```
GET /api/courses/my_enrollments/
```

**Authentication:** Required (IsAuthenticated)

**Response (200 OK):**
```json
[
    {
        "id": 1,
        "title": "Advanced Django",
        "description": "Master Django web framework",
        "price": "99.99",
        "is_active": true,
        "created_at": "2026-02-16T18:00:00Z",
        "updated_at": "2026-02-16T18:00:00Z",
        "enrollment_count": 5
    }
]
```

---

#### 8. **Get User Transactions**
```
GET /api/transactions/
```

**Authentication:** Required (IsAuthenticated)

**Query Parameters:**
- `page`: Page number for pagination (default: 1)

**Response (200 OK):**
```json
{
    "count": 3,
    "next": null,
    "previous": null,
    "results": [
        {
            "id": 3,
            "user": 1,
            "user_username": "john_doe",
            "transaction_type": "PURCHASE",
            "amount": "99.99",
            "tokens_involved": 0,
            "course": 1,
            "course_title": "Advanced Django",
            "description": "Purchased course: Advanced Django",
            "timestamp": "2026-02-16T18:45:00Z"
        }
    ]
}
```

---

#### 9. **Get Transaction Summary**
```
GET /api/transactions/summary/
```

**Authentication:** Required (IsAuthenticated)

**Response (200 OK):**
```json
{
    "total_earned_tokens": 500,
    "total_converted": "50.00",
    "total_spent": "99.99",
    "total_transactions": 3,
    "current_tokens": 0,
    "current_balance": "50.01"
}
```

---

## Serializers

### UserSerializer
Basic user information (excluding wallet data).

### UserWalletSerializer
Detailed wallet information including user details.

### WalletDetailSerializer
Extended wallet info with transaction history and conversion rate.

### CourseSerializer
Course information with enrollment count.

### TransactionSerializer
Transaction details with related user and course information.

### Request Serializers
- `ConvertTokensRequestSerializer` - Validates token conversion requests
- `PurchaseCourseRequestSerializer` - Validates course purchase requests
- `EarnTokensRequestSerializer` - Validates token earning requests

### Response Serializers
- `ConversionResponseSerializer` - Structured conversion response
- `PurchaseResponseSerializer` - Structured purchase response
- `WalletBalanceSerializer` - Wallet balance information

---

## Business Logic & Constants

### Conversion Rate
```python
CONVERSION_RATE = 10  # Rupees per 100 tokens
TOKENS_PER_CONVERSION = 100  # Minimum tokens for conversion
MIN_CONVERSION_AMOUNT = 1  # Minimum rupees for conversion
```

### Calculation
```
Rupees = (Tokens / 100) * 10
Example: 100 tokens = (100/100) * 10 = ₹10
Example: 250 tokens = (250/100) * 10 = ₹25
```

---

## Atomic Transaction Handling

All financial operations use Django's `@transaction.atomic()` decorator to ensure data consistency:

1. **Token Earning**: Updates wallet tokens and creates transaction record
2. **Token Conversion**: Deducts tokens, adds wallet balance, creates transaction
3. **Course Purchase**: Deducts wallet balance, creates enrollment, creates transaction

Example:
```python
with transaction.atomic():
    # All operations or none
    wallet.tokens -= tokens_to_convert
    wallet.wallet_balance += amount_rupees
    wallet.save()
    Transaction.objects.create(...)
```

---

## Security & Validation

### Input Validation
- Token amounts must be positive integers
- Tokens for conversion must be multiples of 100
- Course IDs must exist and be active
- Wallet balance is always non-negative (DecimalField)

### Permission System
- All endpoints require `IsAuthenticated` permission
- Users can only access their own wallet and transactions
- Transaction filtering by current user automatically applied

### Error Handling
- **400 Bad Request**: Invalid input data
- **402 Payment Required**: Insufficient wallet balance
- **404 Not Found**: Course doesn't exist
- **500 Internal Server Error**: Database or system errors

---

## Usage Examples

### Example 1: Complete User Journey

```bash
# 1. User earns 500 tokens (via admin/system)
curl -X POST http://localhost:8000/api/earn-tokens/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"tokens": 500, "description": "Completed 5 hobbies"}'

# 2. User converts 100 tokens to ₹10
curl -X POST http://localhost:8000/api/convert/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"tokens": 100}'

# 3. User views wallet details
curl -X GET http://localhost:8000/api/wallet/ \
  -H "Authorization: Bearer <token>"

# 4. User purchases a course
curl -X POST http://localhost:8000/api/purchase/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"course_id": 1}'

# 5. User views transaction history
curl -X GET http://localhost:8000/api/transactions/ \
  -H "Authorization: Bearer <token>"
```

---

## Admin Operations

### Django Admin Integration

All models are registered with Django admin for easy management:

```python
# In admin.py
@admin.register(UserWallet)
class UserWalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'tokens', 'wallet_balance', 'updated_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'is_active', 'enrollment_count')
    search_fields = ('title',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'transaction_type', 'amount', 'timestamp')
    list_filter = ('transaction_type', 'timestamp')
    search_fields = ('user__username',)
    readonly_fields = ('timestamp',)
```

---

## File Structure

```
hubapp/
├── models.py                 # UserWallet, Course, Transaction, CourseEnrollment
├── serializers.py            # All serializers
├── wallet_views.py           # API views for wallet operations
├── wallet_urls.py            # URL routing for wallet APIs
├── migrations/
│   └── 0010_...migration.py  # Database migration
└── ...
```

---

## Settings Configuration

Added to `settings.py`:

```python
INSTALLED_APPS = [
    ...
    'rest_framework',
    ...
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 10,
}
```

---

## URL Configuration

Main project `urls.py`:
```python
urlpatterns = [
    path("api/", include("hubapp.wallet_urls")),
    ...
]
```

Wallet `wallet_urls.py`:
```python
urlpatterns = [
    path('wallet/', WalletDetailAPIView.as_view(), name='wallet-detail'),
    path('earn-tokens/', EarnTokensAPIView.as_view(), name='earn-tokens'),
    path('convert/', ConvertTokensAPIView.as_view(), name='convert-tokens'),
    path('purchase/', PurchaseCourseAPIView.as_view(), name='purchase-course'),
    path('', include(router.urls)),
]
```

---

## Testing the System

### Test 1: Create a Test User (Via Django shell)
```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
from hubapp.models import UserWallet, Course

# Create user
user = User.objects.create_user(username='testuser', password='testpass123')

# Create wallet (auto-created via signal)
wallet, created = UserWallet.objects.get_or_create(user=user)

# Create a test course
course = Course.objects.create(
    title="Test Course",
    description="Test course description",
    price=99.99
)
```

### Test 2: Via API (Using HTTPie or curl)
```bash
# Get wallet
http GET http://localhost:8000/api/wallet/ \
  --auth username:password

# Earn tokens
http POST http://localhost:8000/api/earn-tokens/ \
  --auth username:password \
  tokens:=500

# Convert tokens
http POST http://localhost:8000/api/convert/ \
  --auth username:password \
  tokens:=100

# Purchase course
http POST http://localhost:8000/api/purchase/ \
  --auth username:password \
  course_id:=1
```

---

## Performance Optimizations

### Database Indexes
Transaction model includes indexes on:
- `user` and `-timestamp` (for fast transaction history)
- `transaction_type` (for filtering transactions)

### Pagination
- Default page size: 10 items
- Reduces data transfer and improves response time

### Atomic Transactions
- Ensures data consistency even under high concurrency
- SQLite configuration in settings.py optimized for concurrent access

---

## Future Enhancements

1. **Token Refunds**: Implement refund logic for canceled purchases
2. **Promotional Codes**: Add discount codes for wallet top-ups
3. **Leaderboards**: Gamify token earning with leaderboards
4. **Token Expiry**: Set expiration dates for tokens
5. **Subscription Plans**: Monthly/yearly course packages
6. **Payment Gateway Integration**: Real money deposits via Stripe/PayPal
7. **Notification System**: Email/SMS alerts for wallet transactions
8. **Admin Dashboard**: Analytics and reporting on wallet activity

---

## Troubleshooting

### Issue: "No UserWallet for user"
**Solution**: UserWallet should auto-create. If not, create it manually via admin or shell.

### Issue: "Insufficient balance" but balance shows as available
**Solution**: Check for race conditions with concurrent purchases. Atomic transactions prevent this.

### Issue: API returns 401 Unauthorized
**Solution**: Ensure you're including valid authentication headers (session auth or token auth).

### Issue: Migration conflicts
**Solution**: Run `python manage.py migrate` to apply all pending migrations.

---

## Support & Questions

For implementation questions or issues:
1. Check the API endpoint documentation above
2. Review error messages for specific validation failures
3. Check database admin panel for actual data
4. Review transaction history for audit trail

---

**Implementation Date:** February 16, 2026  
**Framework:** Django 6.0.2 with Django REST Framework 3.14.0  
**Database:** SQLite (configured for concurrent access)  
**Currency:** Indian Rupees (₹)
