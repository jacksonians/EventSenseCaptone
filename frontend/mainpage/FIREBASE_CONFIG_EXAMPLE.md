# Firebase Web Config Example

Copy your actual values from Firebase Console > Project Settings > Your apps

```typescript
const firebaseConfig = {
  apiKey: "AIza...", // Your actual API key from Firebase Console
  authDomain: "eventsense-50863.firebaseapp.com",
  projectId: "eventsense-50863",
  storageBucket: "eventsense-50863.appspot.com",
  messagingSenderId: "...", // Your actual sender ID
  appId: "..." // Your actual app ID
};
```

Replace the values in: `frontend/mainpage/src/config/firebase.ts`
