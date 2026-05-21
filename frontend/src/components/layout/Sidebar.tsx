import { NavLink, useNavigate } from 'react-router-dom';
import { LayoutDashboard, Package, PlusCircle, User, LogOut, ShieldCheck, BarChart3, Activity, Users } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import clsx from 'clsx';

export function Sidebar() {
  const { user, isAdmin, logout } = useAuth();
  const navigate = useNavigate();

  const navLink = (to: string, Icon: React.ElementType, label: string, end?: boolean) => (
    <NavLink key={to} to={to} end={end}
      className={({ isActive }) => clsx(
        'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-150',
        isActive ? 'bg-primary-600 text-white' : 'text-sidebar-text hover:bg-sidebar-hover hover:text-white'
      )}>
      <Icon className="w-4 h-4 flex-shrink-0" />{label}
    </NavLink>
  );

  return (
    <aside className="fixed inset-y-0 left-0 w-64 bg-sidebar-bg flex flex-col z-30 shadow-xl">
      <div className="flex items-center gap-3 px-6 py-5 border-b border-sidebar-border">
        <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
          <BarChart3 className="w-5 h-5 text-white" />
        </div>
        <div>
          <p className="text-white font-semibold text-sm">Inventory</p>
          <p className="text-sidebar-text text-xs">Manager</p>
        </div>
      </div>

      <div className="px-4 py-3 mx-3 mt-4 rounded-lg bg-sidebar-hover">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-full bg-primary-600 flex items-center justify-center">
            <span className="text-white text-xs font-semibold uppercase">{user?.username.slice(0,2)}</span>
          </div>
          <div className="overflow-hidden">
            <p className="text-white text-sm font-medium truncate">{user?.username}</p>
            <div className="flex items-center gap-1">
              {isAdmin && <ShieldCheck className="w-3 h-3 text-primary-400" />}
              <p className="text-sidebar-text text-xs capitalize">{user?.role}</p>
            </div>
          </div>
        </div>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        <p className="text-sidebar-text text-xs font-semibold uppercase tracking-wider px-3 pb-2">Menu</p>
        {navLink('/dashboard', LayoutDashboard, 'Dashboard')}
        {navLink('/inventory', Package, 'Inventory', true)}
        {navLink('/transactions', Activity, 'Transactions')}
        {isAdmin && (
          <>
            <p className="text-sidebar-text text-xs font-semibold uppercase tracking-wider px-3 pt-4 pb-2">Admin</p>
            {navLink('/inventory/add', PlusCircle, 'Add Item')}
            {navLink('/users', Users, 'Users')}
          </>
        )}
      </nav>

      <div className="px-3 pb-4 space-y-1 border-t border-sidebar-border pt-3">
        {navLink('/profile', User, 'Profile')}
        <button onClick={async()=>{await logout();navigate('/login');}}
          className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-sidebar-text hover:bg-danger-600 hover:text-white transition-all duration-150">
          <LogOut className="w-4 h-4" />Logout
        </button>
      </div>
    </aside>
  );
}
