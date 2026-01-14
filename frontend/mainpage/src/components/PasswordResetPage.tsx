import { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card } from './ui/card';
import { Input } from './ui/input';
import { Mail, ArrowLeft, AlertCircle, CheckCircle, Lock } from 'lucide-react';
import { sendPasswordResetEmail, confirmPasswordReset, verifyPasswordResetCode } from 'firebase/auth';
import { auth } from '../config/firebase';

interface PasswordResetPageProps {
  onNavigate: (page: string) => void;
}

type ResetMode = 'request' | 'confirm' | 'success';

export function PasswordResetPage({ onNavigate }: PasswordResetPageProps) {
  const [mode, setMode] = useState<ResetMode>('request');
  const [email, setEmail] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [emailSent, setEmailSent] = useState(false);
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [oobCode, setOobCode] = useState<string | null>(null);

  // Check if we're coming from a password reset link
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const code = urlParams.get('oobCode');

    // If we have an oobCode in the URL, this is a password reset link from email
    if (code) {
      setOobCode(code);
      setMode('confirm');
      // Verify the code is valid and get the email address
      verifyPasswordResetCode(auth, code)
        .then((email) => {
          setEmail(email);
        })
        .catch((error) => {
          console.error('Invalid reset code:', error);
          setError('This password reset link is invalid or has expired.');
        });
    }
  }, []);

  // Handle email submission - Send Firebase password reset email
  const handleEmailSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsSubmitting(true);

    // Validate email
    if (!email.trim()) {
      setError('Email is required');
      setIsSubmitting(false);
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      setError('Please enter a valid email address');
      setIsSubmitting(false);
      return;
    }

    try {
      // Send Firebase password reset email
      // Firebase will send email with link to: http://localhost:3000?mode=resetPassword&oobCode=xxx
      await sendPasswordResetEmail(auth, email);
      
      // Success - show confirmation
      // Note: Firebase sends the email even if user doesn't exist (security best practice)
      // This prevents user enumeration attacks
      setEmailSent(true);
    } catch (error: any) {
      console.error('Password reset error:', error);
      
      // Handle Firebase error codes
      let errorMessage = 'Something went wrong. Please try again.';
      if (error.code === 'auth/user-not-found') {
        errorMessage = 'No account found with this email address.';
      } else if (error.code === 'auth/invalid-email') {
        errorMessage = 'Please enter a valid email address.';
      } else if (error.code === 'auth/too-many-requests') {
        errorMessage = 'Too many attempts. Please try again later.';
      } else if (error.code === 'auth/missing-email') {
        errorMessage = 'Please enter an email address.';
      }
      
      setError(errorMessage);
    }
    
    setIsSubmitting(false);
  };

  // Handle new password submission
  const handlePasswordReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsSubmitting(true);

    // Validate passwords
    if (!newPassword.trim()) {
      setError('Password is required');
      setIsSubmitting(false);
      return;
    }
    if (newPassword.length < 6) {
      setError('Password must be at least 6 characters');
      setIsSubmitting(false);
      return;
    }
    if (newPassword !== confirmPassword) {
      setError('Passwords do not match');
      setIsSubmitting(false);
      return;
    }

    if (!oobCode) {
      setError('Invalid reset code');
      setIsSubmitting(false);
      return;
    }

    try {
      // Confirm the password reset with Firebase
      await confirmPasswordReset(auth, oobCode, newPassword);
      setMode('success');
    } catch (error: any) {
      console.error('Password reset error:', error);
      
      let errorMessage = 'Failed to reset password. Please try again.';
      if (error.code === 'auth/expired-action-code') {
        errorMessage = 'This password reset link has expired. Please request a new one.';
      } else if (error.code === 'auth/invalid-action-code') {
        errorMessage = 'This password reset link is invalid. Please request a new one.';
      } else if (error.code === 'auth/weak-password') {
        errorMessage = 'Password is too weak. Please choose a stronger password.';
      }
      
      setError(errorMessage);
    }

    setIsSubmitting(false);
  };

  // Render email input step
  const renderEmailStep = () => (
    <>
      <div className="text-center mb-8">
        <h2 className="text-2xl font-medium mb-2">Reset Your Password</h2>
        <p className="text-gray-600">
          Enter your email address and we'll send you a link to reset your password.
        </p>
      </div>

      <form onSubmit={handleEmailSubmit} className="space-y-6">
        {error && (
          <div className="flex items-center gap-2 p-3 bg-red-50 border border-red-200 rounded-md">
            <AlertCircle size={18} className="text-red-500 flex-shrink-0" />
            <p className="text-red-600 text-sm">{error}</p>
          </div>
        )}

        <div>
          <label className="block mb-2 text-sm font-medium">Email Address</label>
          <div className="relative">
            <Mail size={18} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            <Input
              type="email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => {
                setEmail(e.target.value);
                if (error) setError('');
              }}
              className={`pl-10 border-2 focus:border-gray-800 ${
                error ? 'border-red-500 focus:border-red-500' : 'border-gray-300'
              }`}
              disabled={isSubmitting}
            />
          </div>
        </div>

        <Button 
          type="submit"
          disabled={isSubmitting}
          className="w-full bg-gray-800 hover:bg-gray-700 text-white disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          {isSubmitting ? 'Sending...' : 'Send Reset Link'}
        </Button>
      </form>
    </>
  );

  // Render password reset form (when coming from email link)
  const renderPasswordResetForm = () => (
    <>
      <div className="text-center mb-8">
        <h2 className="text-2xl font-medium mb-2">Create New Password</h2>
        <p className="text-gray-600">
          Enter a new password for <span className="font-medium">{email}</span>
        </p>
      </div>

      <form onSubmit={handlePasswordReset} className="space-y-6">
        {error && (
          <div className="flex items-center gap-2 p-3 bg-red-50 border border-red-200 rounded-md">
            <AlertCircle size={18} className="text-red-500 flex-shrink-0" />
            <p className="text-red-600 text-sm">{error}</p>
          </div>
        )}

        <div>
          <label className="block mb-2 text-sm font-medium">New Password</label>
          <div className="relative">
            <Lock size={18} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            <Input
              type="password"
              placeholder="••••••••"
              value={newPassword}
              onChange={(e) => {
                setNewPassword(e.target.value);
                if (error) setError('');
              }}
              className={`pl-10 border-2 focus:border-gray-800 ${
                error ? 'border-red-500 focus:border-red-500' : 'border-gray-300'
              }`}
              disabled={isSubmitting}
            />
          </div>
          <p className="mt-1 text-xs text-gray-500">Must be at least 6 characters</p>
        </div>

        <div>
          <label className="block mb-2 text-sm font-medium">Confirm New Password</label>
          <div className="relative">
            <Lock size={18} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            <Input
              type="password"
              placeholder="••••••••"
              value={confirmPassword}
              onChange={(e) => {
                setConfirmPassword(e.target.value);
                if (error) setError('');
              }}
              className={`pl-10 border-2 focus:border-gray-800 ${
                error ? 'border-red-500 focus:border-red-500' : 'border-gray-300'
              }`}
              disabled={isSubmitting}
            />
          </div>
        </div>

        <Button 
          type="submit"
          disabled={isSubmitting}
          className="w-full bg-gray-800 hover:bg-gray-700 text-white disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          {isSubmitting ? 'Resetting Password...' : 'Reset Password'}
        </Button>
      </form>
    </>
  );

  // Render success step (email sent confirmation)
  const renderEmailSentConfirmation = () => (
    <>
      <div className="text-center mb-8">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-green-100 rounded-full mb-4">
          <CheckCircle size={32} className="text-green-600" />
        </div>
        <h2 className="text-2xl font-medium mb-2">Check Your Email</h2>
        <p className="text-gray-600 mb-4">
          We've sent a password reset link to <span className="font-medium">{email}</span>
        </p>
        <p className="text-sm text-gray-500">
          Click the link in the email to reset your password. The link will expire in 1 hour.
        </p>
      </div>

      <div className="space-y-3">
        <Button 
          onClick={() => onNavigate('login')}
          className="w-full bg-gray-800 hover:bg-gray-700 text-white"
        >
          Back to Sign In
        </Button>
        
        <button
          onClick={() => {
            setEmailSent(false);
            setEmail('');
            setError('');
          }}
          className="w-full text-sm text-gray-600 hover:text-gray-800 underline"
        >
          Didn't receive the email? Try again
        </button>
      </div>
    </>
  );

  // Render final success message after password reset
  const renderSuccessMessage = () => (
    <>
      <div className="text-center mb-8">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-green-100 rounded-full mb-4">
          <CheckCircle size={32} className="text-green-600" />
        </div>
        <h2 className="text-2xl font-medium mb-2">Password Reset Successful!</h2>
        <p className="text-gray-600">
          Your password has been successfully reset. You can now sign in with your new password.
        </p>
      </div>

      <Button 
        onClick={() => onNavigate('login')}
        className="w-full bg-gray-800 hover:bg-gray-700 text-white"
      >
        Go to Sign In
      </Button>
    </>
  );

  return (
    <div className="min-h-screen bg-amber-50 flex items-center justify-center p-4">
      <Card className="w-full max-w-md p-8 border-2 border-gray-800 bg-white">
        <div className="flex items-center justify-center gap-3 mb-8">
          <div className="w-8 h-8 border-2 border-gray-800 rounded-full"></div>
          <h1 className="text-2xl">event sense</h1>
        </div>

        {mode === 'request' && !emailSent && renderEmailStep()}
        {mode === 'request' && emailSent && renderEmailSentConfirmation()}
        {mode === 'confirm' && renderPasswordResetForm()}
        {mode === 'success' && renderSuccessMessage()}

        {mode === 'request' && !emailSent && (
          <div className="mt-6 text-center">
            <button
              onClick={() => onNavigate('login')}
              className="text-sm text-gray-500 hover:text-gray-700 flex items-center justify-center gap-2 mx-auto"
            >
              <ArrowLeft size={16} />
              Back to Sign In
            </button>
          </div>
        )}
      </Card>
    </div>
  );
}
