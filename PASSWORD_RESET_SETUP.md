# Password Reset Feature Documentation

## Overview

This feature implements a secure 3-step password reset flow with email verification using **Firebase/Firestore** (no SQL database required):
1. **Email Input** - User enters their email address
2. **Code Verification** - User receives a 6-digit code via email and enters it
3. **New Password** - User sets their new password

## Key Features

- ✅ 6-digit verification codes
- ✅ 30-minute code expiration
- ✅ Email verification via nodemailer
- ✅ Uses Firebase Auth for user management
- ✅ Stores reset codes in Firestore (no SQL needed!)
- ✅ One-time use codes (marked as used after password reset)
- ✅ Resend code functionality
- ✅ Beautiful HTML email templates
- ✅ Development mode (logs codes to console when email not configured)

## Architecture

**No SQL Database Required!** This feature uses:
- **Firebase Authentication** - User authentication and password management
- **Firestore** - Stores temporary verification codes
- **Nodemailer** - Sends verification codes via email

### Firestore Collection Structure

**Collection: `password_reset_codes`**
```javascript
{
  email: "user@example.com",
  code: "123456",
  expiresAt: "2025-10-19T10:30:00.000Z",
  used: false,
  createdAt: "2025-10-19T10:00:00.000Z"
}

### API Endpoints

All endpoints are under `/api/password-reset/`

#### 1. Request Password Reset
**POST** `/api/password-reset/request`

Request body:
```json
{
  "email": "user@example.com"
}
```

Response:
```json
{
  "message": "Verification code sent to your email"
}
```

- Checks if user exists in `users` table
- Generates random 6-digit code
- Stores code in database with 30-minute expiration
- Sends email with verification code
- Returns generic success message (for security)

#### 2. Verify Reset Code
**POST** `/api/password-reset/verify`

Request body:
```json
{
  "email": "user@example.com",
  "code": "123456"
}
```

Response:
```json
{
  "message": "Code verified successfully",
  "valid": true
}
```

- Validates code exists, matches email, hasn't expired, and hasn't been used

#### 3. Reset Password
**POST** `/api/password-reset/reset`

Request body:
```json
{
  "email": "user@example.com",
  "code": "123456",
  "newPassword": "newsecurepassword"
}
```

Response:
```json
{
  "message": "Password reset successfully",
  "user": {
    "uid": "firebase-user-id",
    "email": "user@example.com",
    "displayName": "John Doe"
  }
}
```

- Re-validates the code
- Updates password directly in Firebase Auth (Firebase handles hashing automatically)
- Marks code as used in Firestore

#### 4. Resend Verification Code
**POST** `/api/password-reset/resend`

Request body:
```json
{
  "email": "user@example.com"
}
```

Response:
```json
{
  "message": "Verification code resent to your email"
}
```

- Generates and sends a new verification code
- Previous codes remain in database but new one takes precedence

### Backend Files

- **Model**: `backend/models/passwordResetModel.js`
  - Firestore operations for reset codes
  - Firebase Auth operations for user lookup and password updates
  
- **Controller**: `backend/controllers/passwordResetController.js`
  - Business logic for all password reset operations
  - Code generation, validation, and password updating
  
- **Routes**: `backend/routes/passwordReset.js`
  - API endpoint definitions
  
- **Email Service**: `backend/services/emailService.js`
  - Nodemailer configuration
  - HTML email templates
  - Development mode fallback (logs to console)

## Frontend Component

**File**: `frontend/mainpage/src/components/PasswordResetPage.tsx`

### UI Flow

1. **Email Step**
   - Email input with validation
   - Calls `/api/password-reset/request`
   
2. **Verification Step**
   - Six separate input boxes for 6-digit code
   - Auto-focus next input on digit entry
   - Backspace navigation
   - Resend code button
   - Calls `/api/password-reset/verify`
   
3. **New Password Step**
   - Password and confirm password inputs
   - Minimum 6 characters validation
   - Password match validation
   - Calls `/api/password-reset/reset`
   
4. **Success Step**
   - Success message with checkmark icon
   - Button to navigate back to login

## Email Configuration

### Development Mode (Default)

When email is not configured, the system will:
- Log verification codes to the backend console
- Still function fully for testing
- Display codes in terminal output

### Production Setup

1. **Set up Firebase** (if not already done):
   - Follow `FIREBASE_SETUP.md` to configure Firebase
   - Make sure you have `backend/firebase-service-account.json` or `FIREBASE_SERVICE_ACCOUNT` env variable

2. **Configure email service** (optional - works without it):
   ```bash
   cp backend/.env.example backend/.env
   ```

3. **Add email credentials to `backend/.env`**:
   ```env
   EMAIL_SERVICE=gmail
   EMAIL_USER=your-email@gmail.com
   EMAIL_PASSWORD=your-app-specific-password
   ```

4. **For Gmail**: Generate an App Password
   - Go to https://myaccount.google.com/apppasswords
   - Create app password for "Mail"
   - Use that password (not your regular Gmail password)
   - Gmail: `EMAIL_SERVICE=gmail`
   - Outlook: `EMAIL_SERVICE=outlook`
   - Yahoo: `EMAIL_SERVICE=yahoo`
   - SendGrid, AWS SES, custom SMTP also supported

### Email Template

The verification email includes:
- Professional HTML formatting
- Large, centered 6-digit code
- 30-minute expiration notice
- Security warnings
- Plain text fallback
- EventSense branding

5. **Supported Services**:
   - Gmail: `EMAIL_SERVICE=gmail`
   - Outlook: `EMAIL_SERVICE=outlook`
   - Yahoo: `EMAIL_SERVICE=yahoo`
   - SendGrid, AWS SES, custom SMTP also supported

## Setup Requirements

### Firebase (Required)

You need Firebase configured for this feature to work. The system uses:
- **Firebase Authentication** - To verify users exist and update passwords
- **Firestore** - To store temporary verification codes

If Firebase is not configured:
- API will return 503 errors
- See `FIREBASE_SETUP.md` for setup instructions

### PostgreSQL (NOT Required!)

**Good news:** This feature does NOT require PostgreSQL or any SQL database! Everything is stored in Firebase/Firestore.

## Testing the Feature

### Prerequisites

1. **Firebase must be configured** - See `FIREBASE_SETUP.md`
2. **Have a test Firebase user** - Create one through the login/signup page

### Testing Steps

1. **Start servers**:
   ```bash
   npm run dev
   ```

2. **Create a test user** (if you don't have one):
   - Go to http://localhost:3000
   - Sign up with email and password
   - This creates a user in Firebase Auth

3. **Test password reset flow**:
   - Navigate to password reset page
   - Enter the email you used to sign up
   - Check backend console for verification code:
     ```
     ====================================
     EMAIL SERVICE NOT CONFIGURED
     Password Reset Code for: test@example.com
     CODE: 123456
     Expires in: 30 minutes
     ====================================
     ```
   - Enter the 6-digit code
   - Set new password
   - Try logging in with new password!

### Console Output Example (Dev Mode)

When email is not configured, you'll see:
```
====================================
EMAIL SERVICE NOT CONFIGURED
Password Reset Code for: test@example.com
CODE: 123456
Expires in: 30 minutes
====================================
```

## Security Features

1. **Code Expiration**: Codes expire after 30 minutes
2. **One-Time Use**: Codes marked as used after password reset
3. **Password Management**: Firebase Auth handles password hashing automatically
4. **Generic Responses**: Doesn't reveal if email exists (security best practice)
5. **Firestore Security**: Use Firestore rules to secure the password_reset_codes collection
6. **Email Verification**: Only sends codes to registered Firebase Auth users

### Recommended Firestore Security Rules

Add these rules to your Firestore:

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Password reset codes - only backend can write/read
    match /password_reset_codes/{document} {
      allow read, write: if false; // Only backend via Admin SDK
    }
  }
}
```

## Maintenance

### Cleanup Old Codes

Firestore storage is limited in the free tier. You can periodically clean up expired/used codes:

```javascript
// Manual cleanup (can be called from an endpoint)
const PasswordResetModel = require('./models/passwordResetModel');
await PasswordResetModel.deleteExpiredCodes();
```

**Tip:** Consider adding a Firebase Cloud Function that runs daily to clean up old codes automatically.

## Troubleshooting

### "Firestore is not configured" error
- Firebase must be set up first
- Check `FIREBASE_SETUP.md` for instructions
- Make sure `firebase-service-account.json` exists or `FIREBASE_SERVICE_ACCOUNT` env var is set

### "Email service not configured" warning
- Expected in development
- Codes will be logged to console
- Add EMAIL_* env vars for production

### "Failed to send verification code"
- Check EMAIL_SERVICE, EMAIL_USER, EMAIL_PASSWORD in .env
- For Gmail, use App Password, not regular password
- Check internet connection

### "Invalid or expired verification code"
- Code may have expired (30 minutes)
- Code may have been already used
- Use resend button to get new code

### "User not found" errors
- User must exist in Firebase Auth
- Create user via signup page first
- Check Firebase Console to verify user exists

### TypeScript errors in frontend
- Pre-existing React type issues in PasswordResetPage.tsx
- Does not affect functionality
- Can be fixed by properly importing React types

## Future Enhancements

Potential improvements:
- Rate limiting on code requests (prevent spam)
- Firebase Cloud Function for automated code cleanup
- SMS verification as alternative to email
- Password strength meter
- Social login password reset flow
- Email templates customization
- Multi-language support
- Toast notifications instead of alerts
- Firestore query optimization with composite indexes

## Files Modified/Created

### Created:
- `backend/models/passwordResetModel.js` (Firestore-based)
- `backend/controllers/passwordResetController.js`
- `backend/routes/passwordReset.js`
- `backend/services/emailService.js`
- `PASSWORD_RESET_SETUP.md` (this file)

### Modified:
- `backend/server.js` - Added password reset routes
- `backend/.env.example` - Added email configuration
- `frontend/mainpage/src/components/PasswordResetPage.tsx` - Connected to real APIs

### Removed/Not Needed:
- ~~`database/migrations/002_create_password_reset_codes.sql`~~ - No SQL needed!
- ~~PostgreSQL database~~ - Using Firestore instead
- ~~bcrypt dependency~~ - Firebase handles password hashing

## Quick Start Commands

```bash
# Install nodemailer (if not already installed)
cd backend
npm install nodemailer

# Make sure Firebase is configured (see FIREBASE_SETUP.md)

# Start both servers
cd ..
npm run dev

# Access the app
# Frontend: http://localhost:3000
# Backend: http://localhost:5000
```

---

**Note**: This feature requires Firebase/Firestore but does NOT require PostgreSQL or any SQL database. Verification codes will be logged to the backend console in development mode, making it easy to test the full flow locally.
