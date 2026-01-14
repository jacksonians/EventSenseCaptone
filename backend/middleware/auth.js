const { auth, db } = require('../config/firebase');
const express = require('express');
const router = express.Router();

// Middleware to verify Firebase token
const authMiddleware = async (req, res, next) => {
  try {
    if (!auth) {
      return res.status(503).json({
        error: { message: 'Firebase authentication is not configured' },
      });
    }

    const token = req.header('Authorization')?.replace('Bearer ', '');

    if (!token) {
      return res.status(401).json({
        error: { message: 'No authentication token, access denied' },
      });
    }

    // Verify Firebase token
    const decodedToken = await auth.verifyIdToken(token);
    req.user = decodedToken;
    next();
  } catch (error) {
    res.status(401).json({
      error: { message: 'Token is not valid' },
    });
  }
};

// Login/Register endpoint
router.post('/login', async (req, res) => {
  try {
    if (!auth || !db) {
      return res.status(503).json({
        error: { message: 'Firebase is not configured. Please set up Firebase credentials.' },
      });
    }

    const { email, username, idToken } = req.body;

    if (!email || !username || !idToken) {
      return res.status(400).json({
        error: { message: 'Email, username and idToken are required' },
      });
    }

    // Verify the Firebase ID token
    const decodedToken = await auth.verifyIdToken(idToken);
    const uid = decodedToken.uid;

    // Add or update user in Firestore
    const userRef = db.collection('users').doc(uid);
    await userRef.set({
      email,
      username,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString()
    }, { merge: true });

    res.status(200).json({
      message: 'User logged in and profile updated successfully',
      user: {
        uid,
        email,
        username
      }
    });
  } catch (error) {
    console.error('Login error:', error);
    res.status(500).json({
      error: { message: 'Error processing login request' }
    });
  }
});

module.exports = { authMiddleware, router };