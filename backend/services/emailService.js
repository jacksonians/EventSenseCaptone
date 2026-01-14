const nodemailer = require('nodemailer');
require('dotenv').config();

// Create transporter
let transporter = null;

try {
  // Configure email transporter
  // You can use Gmail, SendGrid, AWS SES, or any SMTP service
  if (process.env.EMAIL_SERVICE && process.env.EMAIL_USER && process.env.EMAIL_PASSWORD) {
    transporter = nodemailer.createTransport({
      service: process.env.EMAIL_SERVICE, // e.g., 'gmail', 'outlook', etc.
      auth: {
        user: process.env.EMAIL_USER,
        pass: process.env.EMAIL_PASSWORD,
      },
    });

    // Verify transporter configuration
    transporter.verify((error, success) => {
      if (error) {
        console.error('Email service configuration error:', error);
        console.warn('Email sending will be disabled. Please check your EMAIL_* environment variables.');
        transporter = null;
      } else {
        console.log('Email service configured successfully');
      }
    });
  } else {
    console.warn('Email service not configured. EMAIL_SERVICE, EMAIL_USER, and EMAIL_PASSWORD are required.');
    console.warn('Password reset emails will be logged to console instead.');
  }
} catch (error) {
  console.error('Error initializing email service:', error);
}

/**
 * Send password reset code via email
 * @param {string} email - Recipient email address
 * @param {string} code - 6-digit verification code
 */
async function sendResetCodeEmail(email, code) {
  const mailOptions = {
    from: process.env.EMAIL_USER || 'noreply@eventsense.com',
    to: email,
    subject: 'Password Reset Verification Code - EventSense',
    html: `
      <!DOCTYPE html>
      <html>
      <head>
        <meta charset="utf-8">
        <style>
          body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
          .container { max-width: 600px; margin: 0 auto; padding: 20px; }
          .header { background-color: #1f2937; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }
          .content { background-color: #f9fafb; padding: 30px; border: 1px solid #e5e7eb; }
          .code-box { background-color: white; border: 2px solid #1f2937; padding: 20px; text-align: center; margin: 20px 0; border-radius: 8px; }
          .code { font-size: 32px; font-weight: bold; letter-spacing: 8px; color: #1f2937; }
          .footer { background-color: #f3f4f6; padding: 15px; text-align: center; font-size: 12px; color: #6b7280; border-radius: 0 0 8px 8px; }
          .warning { color: #dc2626; font-weight: bold; margin-top: 20px; }
        </style>
      </head>
      <body>
        <div class="container">
          <div class="header">
            <h1 style="margin: 0;">EventSense</h1>
            <p style="margin: 5px 0 0 0;">Password Reset Request</p>
          </div>
          <div class="content">
            <p>Hello,</p>
            <p>You recently requested to reset your password for your EventSense account. Use the verification code below to complete the process:</p>
            
            <div class="code-box">
              <p style="margin: 0 0 10px 0; font-size: 14px; color: #6b7280;">Your Verification Code</p>
              <div class="code">${code}</div>
            </div>
            
            <p><strong>This code will expire in 30 minutes.</strong></p>
            
            <p>If you didn't request a password reset, please ignore this email or contact support if you have concerns.</p>
            
            <p class="warning">⚠️ Never share this code with anyone. EventSense staff will never ask for your verification code.</p>
          </div>
          <div class="footer">
            <p>This is an automated message from EventSense. Please do not reply to this email.</p>
            <p>&copy; ${new Date().getFullYear()} EventSense. All rights reserved.</p>
          </div>
        </div>
      </body>
      </html>
    `,
    text: `
      EventSense - Password Reset Request
      
      Hello,
      
      You recently requested to reset your password for your EventSense account.
      
      Your verification code is: ${code}
      
      This code will expire in 30 minutes.
      
      If you didn't request a password reset, please ignore this email.
      
      Never share this code with anyone.
      
      © ${new Date().getFullYear()} EventSense. All rights reserved.
    `,
  };

  // If transporter is configured, send email
  if (transporter) {
    try {
      const info = await transporter.sendMail(mailOptions);
      console.log('Reset code email sent:', info.messageId);
      return info;
    } catch (error) {
      console.error('Error sending email:', error);
      throw error;
    }
  } else {
    // Fallback: log to console (for development/testing)
    console.log('====================================');
    console.log('EMAIL SERVICE NOT CONFIGURED');
    console.log('Password Reset Code for:', email);
    console.log('CODE:', code);
    console.log('Expires in: 30 minutes');
    console.log('====================================');
    
    // Return success for development
    return { messageId: 'dev-mode-no-email-sent' };
  }
}

module.exports = {
  sendResetCodeEmail,
};
