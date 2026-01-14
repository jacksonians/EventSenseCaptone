const { auth } = require('../config/firebase');

class PasswordResetModel {
  // Find user by email (checks Firebase Auth)
  static async findUserByEmail(email) {
    if (!auth) {
      throw new Error('Firebase Auth is not configured');
    }

    try {
      const userRecord = await auth.getUserByEmail(email);
      return {
        uid: userRecord.uid,
        email: userRecord.email,
        displayName: userRecord.displayName
      };
    } catch (error) {
      if (error.code === 'auth/user-not-found') {
        return null;
      }
      throw error;
    }
  }

  // Generate Firebase password reset link
  static async generatePasswordResetLink(email) {
    if (!auth) {
      throw new Error('Firebase Auth is not configured');
    }

    try {
      const resetLink = await auth.generatePasswordResetLink(email);
      return resetLink;
    } catch (error) {
      throw error;
    }
  }
}

module.exports = PasswordResetModel;
