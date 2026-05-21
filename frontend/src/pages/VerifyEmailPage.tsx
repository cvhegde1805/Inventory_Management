import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { CheckCircle, XCircle } from 'lucide-react';
import { AuthLayout } from '@/components/layout/AuthLayout';
import { Button } from '@/components/ui';
import apiClient from '@/api/client';

export function VerifyEmailPage() {
  const [searchParams] = useSearchParams();
  const [status, setStatus] = useState<'loading' | 'success' | 'error'>('loading');
  const [message, setMessage] = useState('');
  const token = searchParams.get('token') || '';

  useEffect(() => {
    if (!token) { setStatus('error'); setMessage('Invalid verification link.'); return; }
    apiClient.post('/auth/verify-email', { token })
      .then(() => { setStatus('success'); setMessage('Email verified successfully!'); })
      .catch((err) => {
        setStatus('error');
        setMessage(err?.response?.data?.detail ?? 'Verification failed. Link may have expired.');
      });
  }, [token]);

  return (
    <AuthLayout>
      <div className="text-center py-4">
        {status === 'loading' && (
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4" />
        )}
        {status === 'success' && (
          <CheckCircle className="w-12 h-12 text-green-500 mx-auto mb-4" />
        )}
        {status === 'error' && (
          <XCircle className="w-12 h-12 text-danger-500 mx-auto mb-4" />
        )}
        <h2 className="text-xl font-bold text-gray-900 mb-2">
          {status === 'loading' ? 'Verifying...' : status === 'success' ? 'Email Verified!' : 'Verification Failed'}
        </h2>
        {message && <p className="text-gray-500 text-sm mb-6">{message}</p>}
        {status !== 'loading' && (
          <Link to="/login">
            <Button className="w-full">Go to Login</Button>
          </Link>
        )}
      </div>
    </AuthLayout>
  );
}