import { useState } from 'react';
import { Link, useSearchParams, useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import toast from 'react-hot-toast';
import { AuthLayout } from '@/components/layout/AuthLayout';
import { Button, Input } from '@/components/ui';
import apiClient from '@/api/client';

const schema = z.object({
  new_password: z.string().min(8).regex(/[A-Z]/, 'Needs uppercase').regex(/[0-9]/, 'Needs number'),
  confirm_password: z.string(),
}).refine(d => d.new_password === d.confirm_password, {
  message: 'Passwords do not match', path: ['confirm_password'],
});
type FormValues = z.infer<typeof schema>;

export function ResetPasswordPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const token = searchParams.get('token') || '';

  const { register, handleSubmit, formState: { errors } } = useForm<FormValues>({
    resolver: zodResolver(schema),
  });

  const onSubmit = async (data: FormValues) => {
    if (!token) { toast.error('Invalid reset link'); return; }
    setLoading(true);
    try {
      await apiClient.post('/auth/reset-password', {
        token, new_password: data.new_password,
      });
      toast.success('Password reset! Please log in.');
      navigate('/login');
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })
        ?.response?.data?.detail ?? 'Reset failed. Link may have expired.';
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout>
      <h2 className="text-2xl font-bold text-gray-900 mb-1">Reset Password</h2>
      <p className="text-sm text-gray-500 mb-6">Enter your new password below.</p>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <Input label="New Password" type="password"
          placeholder="Min 8 chars, uppercase, number"
          error={errors.new_password?.message} {...register('new_password')} />
        <Input label="Confirm Password" type="password"
          error={errors.confirm_password?.message} {...register('confirm_password')} />
        <Button type="submit" className="w-full" size="lg" loading={loading}>
          Reset Password
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-gray-500">
        <Link to="/login" className="text-primary-600 hover:text-primary-700 font-medium">
          Back to Login
        </Link>
      </p>
    </AuthLayout>
  );
}