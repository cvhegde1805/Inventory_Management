import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { ShieldCheck, Mail, User as UserIcon, Calendar, Key } from 'lucide-react';
import toast from 'react-hot-toast';
import { changePassword } from '@/api/extended';
import { Badge, Button, Card, Input } from '@/components/ui';
import { useAuth } from '@/contexts/AuthContext';
import { useTheme } from '@/contexts/ThemeContext';
import { formatDate } from '@/utils/exportCSV';

const pwSchema = z.object({
  current_password: z.string().min(1, 'Required'),
  new_password: z.string().min(8).regex(/[A-Z]/, 'Needs uppercase').regex(/[0-9]/, 'Needs number'),
  confirm_password: z.string(),
}).refine(d => d.new_password === d.confirm_password, {
  message: 'Passwords do not match', path: ['confirm_password'],
});
type PwForm = z.infer<typeof pwSchema>;

export function ProfilePage() {
  const { user } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [showPwForm, setShowPwForm] = useState(false);
  const [isChanging, setIsChanging] = useState(false);

  const { register, handleSubmit, reset, formState: { errors } } = useForm<PwForm>({
    resolver: zodResolver(pwSchema),
  });

  const onChangePassword = async (data: PwForm) => {
    setIsChanging(true);
    try {
      await changePassword(data.current_password, data.new_password);
      toast.success('Password changed successfully');
      setShowPwForm(false);
      reset();
    } catch {
      toast.error('Failed to change password. Check your current password.');
    } finally {
      setIsChanging(false);
    }
  };

  if (!user) return null;

  return (
    <div className="max-w-lg mx-auto space-y-5">
      {/* Profile card */}
      <Card className="p-8">
        <div className="text-center mb-6">
          <div className="w-20 h-20 rounded-full bg-primary-600 flex items-center justify-center mx-auto mb-3">
            <span className="text-white text-2xl font-bold uppercase">{user.username.slice(0,2)}</span>
          </div>
          <h2 className="text-xl font-bold text-gray-900">{user.username}</h2>
          <div className="flex items-center justify-center gap-1 mt-1">
            {user.role === 'admin' && <ShieldCheck className="w-4 h-4 text-primary-600" />}
            <Badge variant={user.role === 'admin' ? 'blue' : 'gray'}>{user.role}</Badge>
          </div>
        </div>

        <div className="space-y-4 border-t border-gray-100 pt-6">
          {[
            { icon: Mail, label: 'Email', value: user.email },
            { icon: UserIcon, label: 'Username', value: user.username },
            { icon: Calendar, label: 'Member Since', value: formatDate(user.created_at) },
          ].map(({ icon: Icon, label, value }) => (
            <div key={label} className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-gray-100 flex items-center justify-center">
                <Icon className="w-4 h-4 text-gray-500" />
              </div>
              <div>
                <p className="text-xs text-gray-500">{label}</p>
                <p className="text-sm font-medium text-gray-900">{value}</p>
              </div>
            </div>
          ))}
        </div>
      </Card>

      {/* Theme toggle */}
      <Card className="p-5">
        <div className="flex items-center justify-between">
          <div>
            <p className="font-medium text-gray-900">Appearance</p>
            <p className="text-sm text-gray-500">Currently: {theme === 'dark' ? '🌙 Dark' : '☀️ Light'} mode</p>
          </div>
          <Button variant="outline" onClick={toggleTheme}>
            {theme === 'dark' ? '☀️ Light Mode' : '🌙 Dark Mode'}
          </Button>
        </div>
      </Card>

      {/* Change password */}
      <Card className="p-5">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <Key className="w-4 h-4 text-gray-500" />
            <p className="font-medium text-gray-900">Change Password</p>
          </div>
          <Button variant="outline" size="sm" onClick={() => setShowPwForm(v => !v)}>
            {showPwForm ? 'Cancel' : 'Change'}
          </Button>
        </div>

        {showPwForm && (
          <form onSubmit={handleSubmit(onChangePassword)} className="space-y-4 pt-2 border-t border-gray-100">
            <Input label="Current Password" type="password" error={errors.current_password?.message}
              {...register('current_password')} />
            <Input label="New Password" type="password" error={errors.new_password?.message}
              placeholder="Min 8 chars, uppercase, number" {...register('new_password')} />
            <Input label="Confirm New Password" type="password" error={errors.confirm_password?.message}
              {...register('confirm_password')} />
            <Button type="submit" loading={isChanging} className="w-full">Update Password</Button>
          </form>
        )}
      </Card>
    </div>
  );
}
