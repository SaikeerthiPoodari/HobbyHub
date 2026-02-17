# Wallet Navbar - Visual Guide

## 🎨 What You'll See in the Navbar

### Before (Old Navbar)
```
HobbyHub  [Dashboard] [Profile] [Feed] [Skills] [Hobbies] [Chats] [Notifications] [Logout]
```

### After (New Navbar with Wallet)
```
HobbyHub  [Dashboard] [Profile] [Feed] [Skills] [Hobbies] [Chats] [💰500][₹50.00] [Notifications] [Logout]
```

### Wallet Badges
```
┌────────────────────────┬────────────────────────┐
│  💰 500                │  ₹ 50.00               │
│  (Blue Badge)          │  (Green Badge)         │
│  HobbyTokens           │  Wallet Balance        │
└────────────────────────┴────────────────────────┘
```

---

## 📄 Wallet Dashboard Layout

```
┌──────────────────────────────────────────────────────────────────────────┐
│  WALLET DASHBOARD                                                         │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│  ┌──────────────────────────┐  ┌──────────────────────────┐             │
│  │  💰 HOBBYTOKENS          │  │  ₹ WALLET BALANCE        │             │
│  │  500 tokens              │  │  ₹50.00                  │             │
│  │  100 tokens = ₹10        │  │  Use for purchases       │             │
│  └──────────────────────────┘  └──────────────────────────┘             │
│                                                                            │
│  [Convert Tokens to Rupees] [Browse Courses]                            │
│                                                                            │
├──────────────────────────────────────────────────────────────────────────┤
│  WALLET STATISTICS                                                        │
├──────────────────────────────────────────────────────────────────────────┤
│  Total Earned: 500 tokens  │  Converted: ₹50.00  │  Spent: ₹49.99      │
├──────────────────────────────────────────────────────────────────────────┤
│  MY ENROLLED COURSES                                                      │
├──────────────────────────────────────────────────────────────────────────┤
│  Course Name    │  Price   │  Enrolled     │  Status                    │
│  Python 101     │  ₹99.99  │  Feb 16, 2026 │  In Progress ⏳           │
│  Django Master  │  ₹79.99  │  Feb 15, 2026 │  Completed ✅             │
│                                                                            │
└──────────────────────────────────────────────────────────────────────────┘
                                              RECENT TRANSACTIONS ──────┐
                                              ┌───────────────────────┐ │
                                              │ 🟨 Earn: +500 tokens  │ │
                                              │ ↔️ Convert: -100 → ₹10│ │
                                              │ 🛒 Purchase: -₹99.99  │ │
                                              │ 🟩 Refund: +₹10.00    │ │
                                              │ More...               │ │
                                              └───────────────────────┘ │
                                              └──────────────────────────┘
```

---

## 🔄 User Journey - Visual Flow

### Step 1: User Logs In
```
Login Page
    ↓
Redirects to Dashboard
    ↓
See Navbar with Wallet Badge showing:
┌──────────────┬──────────────┐
│ 💰 500       │ ₹ 50.00      │
└──────────────┴──────────────┘
```

### Step 2: Click Wallet Badge
```
┌──────────────────────────┐
│  Wallet Badge            │
│  💰 500 | ₹ 50.00        │ ← Click
└──────────────────────────┘
    ↓
Navigate to /wallet/
    ↓
View Full Wallet Dashboard
```

### Step 3: Convert Tokens
```
Wallet Dashboard
    ↓
Click "Convert Tokens to Rupees"
    ↓
Modal Opens:
┌─────────────────────────────────┐
│ Convert Tokens to Rupees        │
│ ───────────────────────────────  │
│ Tokens: [100           ]         │
│                                 │
│ ✅ You will receive ₹10.00      │
│                                 │
│ [Cancel] [Convert]              │
└─────────────────────────────────┘
    ↓
Enter 100, Click Convert
    ↓
API Call to /api/convert/
    ↓
Success! Page reloads
    ↓
New Balance: ₹60.00 (₹50 + ₹10)
```

### Step 4: Purchase Course
```
Wallet Dashboard
    ↓
Click "Browse Courses"
    ↓
Course List Page
    ↓
Click Course (e.g., Python 101 - ₹99.99)
    ↓
Click "Enroll" or "Purchase"
    ↓
Check Balance (₹60.00 >= ₹99.99? NO)
    ↓
Need to convert more tokens
    ↓
Back to Wallet → Convert More Tokens
    ↓
Return to Courses
    ↓
Now have enough balance
    ↓
Click "Enroll"
    ↓
API Call to /api/purchase/
    ↓
Success! Course added to "My Enrolled Courses"
    ↓
New Balance: -₹39.99 (if converted enough)
```

---

## 🎨 Color Scheme

### Badges
```
Tokens Badge:
┌─────────────────────┐
│ 💰 500              │     ← Blue Gradient
│ Background: #3b82f6 │        (₹ Spending)
└─────────────────────┘

Balance Badge:
┌─────────────────────┐
│ ₹ 50.00             │     ← Green Gradient
│ Background: #10b981 │        (₹ Available)
└─────────────────────┘
```

### Transaction Types
```
Earn: 🟨 Yellow  (#f59e0b) → +Tokens
Convert: 🟦 Blue   (#3b82f6) → Token → Rupee
Purchase: 🔴 Red   (#ef4444) → -Balance
Refund: 🟩 Green  (#10b981) → +Balance
```

---

## 📱 Mobile View

### Navbar on Mobile
```
Hamburger Menu
    ↓
┌──────────────┐
│ Dashboard    │
│ Profile      │
│ Feed         │
│ Skills       │
│ Hobbies      │
│ Chats        │
│💰500 ₹50.00  │  ← Wallet Badge
│ Notifications│
│ Logout       │
└──────────────┘
```

### Wallet Page on Mobile
```
Top:
┌─────────────────┐
│ 💰 500 Tokens   │
└─────────────────┘
┌─────────────────┐
│ ₹50.00 Balance  │
└─────────────────┘

[Convert Tokens]
[Browse Courses]

┌─────────────────┐
│ Statistics      │
│ Enrolled        │
│ Transactions    │
└─────────────────┘
```

---

## 🎯 Interaction Examples

### Example 1: User with 0 Tokens
```
Navbar:
┌──────────────┬──────────────┐
│ 💰 0         │ ₹ 0.00       │
│ (Gray Badge) │ (Gray Badge) │
└──────────────┴──────────────┘

Wallet Page:
- "Convert Tokens" button disabled
- Message: "You have no tokens to convert"
- "Browse Courses" button active
```

### Example 2: User with Insufficient Balance
```
Wallet Page Shows:
- Available Balance: ₹25.00
- Course Price: ₹99.99
- Message: "Insufficient balance"

Solution:
1. Go to Wallet
2. Convert more tokens
3. Come back to course
4. Purchase
```

### Example 3: User with Plenty of Tokens
```
Navbar:
┌──────────────┬──────────────┐
│ 💰 5000      │ ₹ 500.00     │
│ (Blue Badge) │ (Green Badge)│
└──────────────┴──────────────┘

Wallet Page:
- "Convert Tokens" button fully enabled
- Can purchase multiple courses
- Can convert more anytime
```

---

## 🔄 Real-time Updates

### What Updates When?

1. **Earning Tokens**
   - Admin gives 500 tokens
   - Next page load → Badge updates
   - Wallet page refreshes

2. **Converting Tokens**
   - User converts 100 tokens to ₹10
   - Dashboard page reloads
   - Badge updates: 💰 shows new count
   - ₹ shows new balance

3. **Purchasing Course**
   - User buys course for ₹99.99
   - "Enrolled Courses" adds new course
   - Balance decreases
   - Transaction history updates
   - Badge updates to new balance

---

## 📊 Wallet Page Sections

### 1. Top Section (Cards)
```
Two side-by-side cards:
Left:  Tokens + Conversion Rate
Right: Balance + Spending Info
```

### 2. Action Section
```
Two buttons:
1. Convert Tokens Modal
2. Browse Courses Link
```

### 3. Statistics Section
```
Three columns:
- Total Earned (yellow)
- Total Converted (blue)
- Total Spent (red)
```

### 4. Courses Section
```
Table with 4 columns:
- Course Name
- Price Paid
- Enrolled Date
- Status (In Progress/Completed)
```

### 5. Sidebar (Sticky)
```
Scrollable transaction history:
- 20 most recent transactions
- Color-coded by type
- Timestamps and amounts
- Link to view all
```

---

## 🚀 Quick Start Visual

```
1. Start Server
   ↓
   python manage.py runserver

2. Open Browser
   ↓
   http://localhost:8000/

3. Log In
   ↓
   Username / Password

4. See Navbar
   ↓
   Look for wallet badge: 💰 ₹

5. Click Badge
   ↓
   View full wallet dashboard

6. Try Actions
   ↓
   Convert tokens, browse courses
```

---

## ✨ Key Features Visual

```
Feature         Visual       Location
─────────────────────────────────────
Tokens          💰 500       Navbar Badge
Balance         ₹ 50.00      Navbar Badge
Conversion      ↔️ 100 → ₹10  Modal Dialog
Transactions    📋 List      Sidebar
Courses         📚 Table     Main Area
Statistics      📊 Cards     Dashboard
```

---

## 🎨 Icon Legend

```
Icon    Meaning                 Color
─────────────────────────────────────
💰      HobbyTokens            Blue
₹       Wallet Balance         Green
↔️      Convert Tokens         Blue
🛒      Purchase Course        Red
📋      Transactions          Gray
📚      Enrolled Courses      Purple
📊      Statistics            Orange
🟨      Earn                   Yellow
🟦      Convert                Blue
🔴      Purchase               Red
🟩      Refund                 Green
```

---

That's it! The wallet is fully integrated into the navigation bar! 🎉
