# Firebase Authentication Setup Guide

## ✅ What's Already Done:

1. ✅ Firebase Admin SDK installed on backend
2. ✅ Firebase Client SDK installed on frontend
3. ✅ Backend auth endpoints created (`/api/auth/login`)
4. ✅ Frontend authentication service created
5. ✅ LoginPage updated to use real Firebase auth
6. ✅ Firebase service account configured on backend

## ⚠️ What You Need to Do:

### Step 1: Get Your Firebase Web App Configuration

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Select your project: **eventsense-50863**
3. Click the **gear icon** ⚙️ → **Project settings**
4. Scroll down to **"Your apps"** section
5. If you don't see a web app:
   - Click the **`</>`** (web) icon to add a web app
   - Give it a nickname like "EventAI Web"
   - Click **Register app**
6. Copy the `firebaseConfig` object (it looks like this):

```javascript
const firebaseConfig = {
  apiKey: "AIza...",
  authDomain: "eventsense-50863.firebaseapp.com",
  projectId: "eventsense-50863",
  storageBucket: "eventsense-50863.appspot.com",
  messagingSenderId: "123456789",
  appId: "1:123456789:web:abc123def456"
};
```

### Step 2: Update Frontend Firebase Config

1. Open: `frontend/mainpage/src/config/firebase.ts`
2. Replace the placeholder values with your actual config:

```typescript
const firebaseConfig = {
  apiKey: "YOUR_ACTUAL_API_KEY",
  authDomain: "eventsense-50863.firebaseapp.com",
  projectId: "eventsense-50863",
  storageBucket: "eventsense-50863.appspot.com",
  messagingSenderId: "YOUR_ACTUAL_SENDER_ID",
  appId: "YOUR_ACTUAL_APP_ID"
};
```

### Step 3: Enable Email/Password Authentication in Firebase

1. In Firebase Console, go to **Authentication** (left sidebar)
2. Click **Get started** (if first time)
3. Go to **Sign-in method** tab
4. Click on **Email/Password**
5. Enable the first option (Email/Password)
6. Click **Save**

### Step 4: Test It Out!

Your authentication should now work! Try:

1. Go to http://localhost:3000
2. Click login/signup
3. Create a new account with email and password
4. The account will be created in Firebase Auth
5. User data (email + username) will be saved to Firestore

## What Happens When You Sign Up/Login:

### Sign Up Flow:
1. User enters email, password, and name
2. Firebase Auth creates the account
3. Frontend gets an ID token from Firebase
4. Frontend sends email, username, and idToken to backend
5. Backend verifies the token and saves user data to Firestore
6. User is redirected to preferences page

### Login Flow:
1. User enters email and password
2. Firebase Auth authenticates the user
3. Frontend gets an ID token from Firebase
4. Frontend syncs with backend (updates Firestore if needed)
5. User is redirected to home page

## Files Created/Modified:

### Backend:
- ✅ `backend/config/firebase.js` - Firebase Admin initialization
- ✅ `backend/middleware/auth.js` - Auth routes and middleware
- ✅ `backend/server.js` - Added auth routes
- ✅ `backend/firebase-service-account.json` - Service account (already configured)

### Frontend:
- ✅ `frontend/mainpage/src/config/firebase.ts` - Firebase client config (needs your config)
- ✅ `frontend/mainpage/src/services/authService.ts` - Authentication functions
- ✅ `frontend/mainpage/src/hooks/useAuth.ts` - React hook for auth state
- ✅ `frontend/mainpage/src/components/LoginPage.tsx` - Updated to use real auth

## Troubleshooting:

### "Firebase is not configured" error:
- Make sure you updated `frontend/mainpage/src/config/firebase.ts` with your actual config

### "auth/invalid-credential" error:
- Check that Email/Password sign-in is enabled in Firebase Console

### Backend can't reach Firestore:
- Verify `backend/firebase-service-account.json` exists and is valid

### CORS errors:
- Backend already has CORS enabled, but check the browser console for specific errors

## Security Notes:

- ✅ Firebase service account (backend) is in `.gitignore`
- ⚠️ Web API key (frontend) is safe to commit - it's meant to be public
- ✅ Backend verifies all tokens before database operations
- ✅ Firestore security rules should be set up in Firebase Console

## Next Steps (Optional):

1. Set up Firestore security rules in Firebase Console
2. Add password reset functionality (already prepared in `authService.ts`)
3. Add email verification
4. Set up social login (Google, Facebook, etc.)
