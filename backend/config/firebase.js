const { initializeApp, cert } = require('firebase-admin/app');
const { getAuth } = require('firebase-admin/auth');
const { getFirestore } = require('firebase-admin/firestore');
const fs = require('fs');
const path = require('path');

let auth = null;
let db = null;

try {
  // Initialize Firebase Admin
  let serviceAccount;
  
  if (process.env.FIREBASE_SERVICE_ACCOUNT) {
    // Try to parse from environment variable
    serviceAccount = JSON.parse(process.env.FIREBASE_SERVICE_ACCOUNT);
  } else {
    // Try to load from file - check both config/ and backend/ directories
    let serviceAccountPath = path.join(__dirname, 'firebase-service-account.json');
    if (!fs.existsSync(serviceAccountPath)) {
      // Check parent directory (backend/)
      serviceAccountPath = path.join(__dirname, '..', 'firebase-service-account.json');
    }
    
    if (fs.existsSync(serviceAccountPath)) {
      serviceAccount = require(serviceAccountPath);
    } else {
      console.warn('Firebase service account not found. Firebase features will be disabled.');
      console.warn('To enable Firebase, add firebase-service-account.json to config/ or backend/ directory, or set FIREBASE_SERVICE_ACCOUNT env variable.');
    }
  }

  if (serviceAccount) {
    const app = initializeApp({
      credential: cert(serviceAccount)
    });

    auth = getAuth(app);
    db = getFirestore(app);
    console.log('Firebase initialized successfully');
  }
} catch (error) {
  console.error('Error initializing Firebase:', error.message);
  console.warn('Firebase features will be disabled.');
}

module.exports = { auth, db };