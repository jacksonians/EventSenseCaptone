const PasswordResetModel = require('../models/passwordResetModel');

class PasswordResetController {
  // Request password reset - generate Firebase password reset link
  async requestReset(req, res, next) {
    try {
      const { email } = req.body;

      if (!email) {
        return res.status(400).json({
          error: { message: 'Email is required' },
        });
      }

      // Check if user exists in Firebase Auth
      const user = await PasswordResetModel.findUserByEmail(email);
      if (!user) {
        // Return error if user doesn't exist
        return res.status(400).json({
          error: { message: 'No account found with this email address.' },
        });
      }

      // Generate Firebase password reset link
      const resetLink = await PasswordResetModel.generatePasswordResetLink(email);

      res.status(200).json({
        message: 'Password reset email sent',
        resetLink: resetLink // Firebase will send the email automatically
      });
    } catch (error) {
      console.error('Request reset error:', error);
      next(error);
    }
  }
}

module.exports = new PasswordResetController();
