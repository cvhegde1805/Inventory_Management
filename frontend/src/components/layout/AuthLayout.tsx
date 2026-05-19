import { BarChart3 } from 'lucide-react';

export function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-900 via-primary-800 to-primary-600 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-14 h-14 bg-white rounded-2xl shadow-lg mb-4">
            <BarChart3 className="w-8 h-8 text-primary-600" />
          </div>
          <h1 className="text-2xl font-bold text-white">Inventory Manager</h1>
          <p className="text-primary-200 text-sm mt-1">
            Production-ready stock management
          </p>
        </div>

        {/* Card */}
        <div className="bg-white rounded-2xl shadow-modal p-8">{children}</div>
      </div>
    </div>
  );
}
