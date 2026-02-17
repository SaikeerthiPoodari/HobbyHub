# Wallet System - Quick Reference Guide

## Quick Setup Checklist

✅ **Completed:**
- [x] DRF installed and configured
- [x] UserWallet model created
- [x] Course, Transaction, CourseEnrollment models created
- [x] Serializers implemented
- [x] API Views with atomic transactions
- [x] URL routing configured
- [x] Database migrations applied
- [x] Admin interface configured

---

## Key Files Created/Modified

### New Files
- `hubapp/serializers.py` - All serializers for wallet system
- `hubapp/wallet_views.py` - API views for wallet operations
- `hubapp/wallet_urls.py` - URL routing for wallet APIs
- `WALLET_IMPLEMENTATION.md` - Comprehensive documentation

### Modified Files
- `hubapp/models.py` - Added UserWallet, Course, Transaction, CourseEnrollment
- `hubapp/admin.py` - Added admin interfaces for new models
- `hobbyhub/settings.py` - Added DRF configuration
- `hobbyhub/urls.py` - Added wallet API routes
- `requirements.txt` - Added djangorestframework

---

## API Quick Reference

### Base URL: `/api/`

| Endpoint | Method | Purpose | Auth |
|----------|--------|---------|------|
| `/wallet/` | GET | Get wallet details | ✓ |
| `/earn-tokens/` | POST | Earn tokens | ✓ |
| `/convert/` | POST | Convert tokens to ₹ | ✓ |
| `/purchase/` | POST | Purchase course | ✓ |
| `/courses/` | GET | List courses | ✓ |
| `/courses/{id}/` | GET | Course details | ✓ |
| `/courses/my_enrollments/` | GET | User's courses | ✓ |
| `/transactions/` | GET | Transaction history | ✓ |
| `/transactions/summary/` | GET | Transaction summary | ✓ |

**All endpoints require authentication (IsAuthenticated)**

---

## Conversion Rates

```
100 HobbyTokens = ₹10
250 HobbyTokens = ₹25
500 HobbyTokens = ₹50
1000 HobbyTokens = ₹100
```

**Formula:** `Rupees = (Tokens / 100) * 10`

---

## Transaction Types

| Type | Description | Effect |
|------|-------------|--------|
| EARN | User earned tokens | Increases tokens |
| CONVERT | Tokens converted to rupees | Decreases tokens, increases balance |
| PURCHASE | Course purchased | Decreases wallet balance, creates enrollment |
| REFUND | Money refunded | Increases wallet balance |

---

## Admin Tasks

### Add Tokens to User
1. Go to Admin Dashboard
2. Navigate to UserWallet
3. Edit user's wallet
4. Update tokens field
5. Save

### Create New Course
1. Go to Admin Dashboard
2. Navigate to Courses
3. Click "Add Course"
4. Fill in: Title, Description, Price
5. Mark as Active
6. Save

### View Transaction History
1. Go to Admin Dashboard
2. Navigate to Transactions
3. Filter by user or transaction type
4. View complete transaction trail

---

## Common API Usage Patterns

### Pattern 1: User Workflow
```
Earn Tokens → Convert to ₹ → Purchase Course → View History
```

### Pattern 2: Admin Workflow
```
Create Course → Grant Tokens → Monitor Transactions
```

### Pattern 3: Verification Flow
```
Check Balance → Validate Purchase → Execute Transaction → Confirm Enrollment
```

---

## Error Codes Reference

| Code | Status | Meaning |
|------|--------|---------|
| 200 | OK | Conversion successful |
| 201 | Created | Token earned or course purchased |
| 400 | Bad Request | Invalid input data |
| 402 | Payment Required | Insufficient wallet balance |
| 404 | Not Found | Course or user not found |
| 401 | Unauthorized | Missing authentication |
| 500 | Server Error | Database or system error |

---

## Database Models Summary

```python
UserWallet
├── user (1:1 with User)
├── tokens (Integer)
├── wallet_balance (Decimal)
└── Timestamps

Course
├── title (CharField)
├── description (TextField)
├── price (DecimalField)
├── is_active (Boolean)
└── Timestamps

Transaction
├── user (FK to User)
├── transaction_type (Choice)
├── amount (Decimal)
├── tokens_involved (Integer)
├── course (FK to Course, nullable)
├── description (CharField)
└── timestamp (DateTime)

CourseEnrollment
├── user (FK to User)
├── course (FK to Course)
├── enrolled_at (DateTime)
└── completed (Boolean)
```

---

## Testing with cURL

```bash
# Set up
AUTH="--auth username:password"

# Get wallet
curl -X GET http://localhost:8000/api/wallet/ $AUTH

# Earn tokens
curl -X POST http://localhost:8000/api/earn-tokens/ $AUTH \
  -H "Content-Type: application/json" \
  -d '{"tokens": 500}'

# Convert tokens
curl -X POST http://localhost:8000/api/convert/ $AUTH \
  -H "Content-Type: application/json" \
  -d '{"tokens": 100}'

# List courses
curl -X GET http://localhost:8000/api/courses/ $AUTH

# Purchase course
curl -X POST http://localhost:8000/api/purchase/ $AUTH \
  -H "Content-Type: application/json" \
  -d '{"course_id": 1}'

# View transactions
curl -X GET http://localhost:8000/api/transactions/ $AUTH
```

---

## Django Shell Commands

```python
from django.contrib.auth.models import User
from hubapp.models import UserWallet, Course, Transaction, CourseEnrollment

# Get user
user = User.objects.get(username='testuser')

# Get or create wallet
wallet, created = UserWallet.objects.get_or_create(user=user)

# Add tokens
wallet.tokens += 100
wallet.save()

# Create course
course = Course.objects.create(
    title="Test Course",
    description="Description",
    price=99.99
)

# Get transactions
transactions = Transaction.objects.filter(user=user)

# Get enrollments
enrollments = CourseEnrollment.objects.filter(user=user)
```

---

## Validation Rules

### Token Conversion
- ✓ Tokens must be positive integer
- ✓ Tokens must be multiple of 100
- ✓ User must have sufficient tokens
- ✓ Minimum: 100 tokens

### Course Purchase
- ✓ Course must exist and be active
- ✓ User cannot be already enrolled
- ✓ Wallet balance must be sufficient
- ✓ Price must be positive decimal

### Token Earning
- ✓ Amount must be positive
- ✓ Description is optional
- ✓ System-controlled operation

---

## Performance Tips

1. **Use Pagination**: Limit results to 10 items per page
2. **Filter Transactions**: Use query params to reduce data
3. **Cache Frequently Accessed Data**: UserWallet, active courses
4. **Monitor Concurrent Requests**: Atomic transactions prevent race conditions
5. **Index Database**: Search by username/email is optimized

---

## Security Best Practices

1. ✓ Always use HTTPS in production
2. ✓ Require authentication for all endpoints
3. ✓ Use atomic transactions for financial ops
4. ✓ Log all transactions for audit trail
5. ✓ Validate all input data
6. ✓ Never expose sensitive user data in logs
7. ✓ Use read-only fields for amounts in serializers

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| 401 Unauthorized | Check authentication headers |
| 402 Payment Required | Check wallet balance |
| 400 Bad Request | Validate request JSON |
| UserWallet doesn't exist | Create via admin or shell |
| Tokens not updating | Check transaction.atomic() |
| Course not appearing | Verify is_active = True |

---

## Future Enhancements

- [ ] Token expiry dates
- [ ] Promotional discount codes
- [ ] Real payment gateway integration (Stripe)
- [ ] Email notifications
- [ ] Leaderboards
- [ ] Batch token operations
- [ ] Refund processing system
- [ ] Analytics dashboard

---

## Contact & Support

For issues or questions:
1. Check WALLET_IMPLEMENTATION.md for detailed docs
2. Review admin panel for actual data
3. Check transaction history for audit trail
4. Use Django shell for manual troubleshooting

---

**Last Updated:** February 16, 2026
**Status:** ✓ Production Ready
**Test Coverage:** Ready for API testing
