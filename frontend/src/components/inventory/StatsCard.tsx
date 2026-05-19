import clsx from 'clsx';

interface StatsCardProps {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  color?: 'blue' | 'green' | 'red' | 'yellow';
  subtitle?: string;
}

const colorMap = {
  blue:   { bg: 'bg-primary-50', icon: 'bg-primary-600', text: 'text-primary-600' },
  green:  { bg: 'bg-green-50',   icon: 'bg-green-600',   text: 'text-green-600' },
  red:    { bg: 'bg-danger-50',  icon: 'bg-danger-600',  text: 'text-danger-600' },
  yellow: { bg: 'bg-yellow-50',  icon: 'bg-yellow-500',  text: 'text-yellow-600' },
};

export function StatsCard({ title, value, icon, color = 'blue', subtitle }: StatsCardProps) {
  const c = colorMap[color];
  return (
    <div className={clsx('rounded-xl p-5 border border-gray-100 shadow-card', c.bg)}>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500">{title}</p>
          <p className={clsx('text-3xl font-bold mt-1', c.text)}>{value}</p>
          {subtitle && <p className="text-xs text-gray-400 mt-1">{subtitle}</p>}
        </div>
        <div className={clsx('w-11 h-11 rounded-xl flex items-center justify-center text-white', c.icon)}>
          {icon}
        </div>
      </div>
    </div>
  );
}
