import { initializeApp } from 'firebase/app';
import { getAuth } from 'firebase/auth';

// Firebase configuration for eventsense-50863
const firebaseConfig = {
  apiKey: "AIzaSyBdgISBfSzaKRFSs7RYel4sJiLjIS7QABg",
  authDomain: "eventsense-50863.firebaseapp.com",
  projectId: "eventsense-50863",
  storageBucket: "eventsense-50863.firebasestorage.app",
  messagingSenderId: "798672585815",
  appId: "1:798672585815:web:cc92a30a7542dfd8d20f12",
  measurementId: "G-02WY5M1G7R"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);

// Initialize Firebase Authentication and get a reference to the service
export const auth = getAuth(app);
export default app;
