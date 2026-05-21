import { useQuery } from '@tanstack/react-query';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { Package, AlertTriangle, DollarSign, Tag, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';
import { getDashboardStats, getTransactions } from '@/api/extended';
import apiClient from '@/api/client';
import { getInventoryItems } from '@/api/inventory';
import { StatsCard } from '@/components/inventory/StatsCard';
import { Badge, Card, Skeleton } from '@/components/ui';
import { useAuth } from '@/contexts/AuthContext';
import { LineChart, Line } from 'recharts';
import { formatCurrency, formatRelativeTime } from '@/utils/exportCSV';

const PIE_COLORS = ['#2563eb','#3b82f6','#60a5fa','#93c5fd','#dc2626','#ef4444','#f59e0b','#10b981'];
const TX_LABELS: Record<string,{label:string;color:string}> = {
  created:{label:'Created',color:'blue'}, updated:{label:'Updated',color:'gray'},
  deleted:{label:'Deleted',color:'red'}, stock_in:{label:'Stock In',color:'green'},
  stock_out:{label:'Stock Out',color:'yellow'}, price_change:{label:'Price Change',color:'gray'},
};

export function DashboardPage() {
  const { user } = useAuth();
  const { data: stats, isLoading } = useQuery({ queryKey:['dashboard-stats'], queryFn: getDashboardStats });
  const { data: lowStock } = useQuery({ queryKey:['inv','low-stock-dash'], queryFn:()=>getInventoryItems({low_stock:true,page_size:5}) });
  const { data: recentTx } = useQuery({ queryKey:['tx','recent'], queryFn:()=>getTransactions(1,8) });
  const { data: topStocked } = useQuery({
    queryKey: ['inventory', 'top-stocked'],
    queryFn: async () => {
      const res = await apiClient.get('/inventory/stats/top-stocked');
      return res.data as Array<{ name: string; sku: string; quantity: number }>;
    },
  });

  const { data: stockTimeline } = useQuery({
    queryKey: ['inventory', 'stock-timeline'],
    queryFn: async () => {
      const res = await apiClient.get('/inventory/stats/stock-timeline?days=30');
      return res.data as Array<{ date: string; change: number }>;
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Welcome back, {user?.username} 👋</h2>
        <p className="text-sm text-gray-500 mt-1">Here's your inventory at a glance.</p>
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[...Array(4)].map((_,i)=><Skeleton key={i} className="h-28 rounded-xl"/>)}
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatsCard title="Total Items" value={stats?.total_items??0} icon={<Package className="w-5 h-5"/>} color="blue" subtitle="In inventory"/>
          <StatsCard title="Low Stock" value={stats?.low_stock_count??0} icon={<AlertTriangle className="w-5 h-5"/>} color={(stats?.low_stock_count??0)>0?'red':'green'} subtitle="Below threshold"/>
          <StatsCard title="Categories" value={stats?.categories??0} icon={<Tag className="w-5 h-5"/>} color="yellow" subtitle="Unique categories"/>
          <StatsCard title="Total Value" value={formatCurrency(stats?.total_value??0)} icon={<DollarSign className="w-5 h-5"/>} color="green" subtitle="Inventory worth"/>
        </div>
      )}

      {stats && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card className="p-5">
            <h3 className="font-semibold text-gray-900 mb-4">Items by Category</h3>
            {stats.category_chart.length===0 ? <p className="text-sm text-gray-400 text-center py-8">No data yet</p> : (
              <ResponsiveContainer width="100%" height={220}>
                <PieChart>
                  <Pie data={stats.category_chart} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80}>
                    {stats.category_chart.map((_,i)=><Cell key={i} fill={PIE_COLORS[i%PIE_COLORS.length]}/>)}
                  </Pie>
                  <Tooltip formatter={(v:number)=>[v,'Items']}/>
                </PieChart>
              </ResponsiveContainer>
            )}
          </Card>
          <Card className="p-5">
            <h3 className="font-semibold text-gray-900 mb-4">Value by Category ($)</h3>
            {stats.value_chart.length===0 ? <p className="text-sm text-gray-400 text-center py-8">No data yet</p> : (
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={stats.value_chart} margin={{bottom:40}}>
                  <XAxis dataKey="name" tick={{fontSize:11}} angle={-35} textAnchor="end"/>
                  <YAxis tick={{fontSize:11}} tickFormatter={v=>`$${(v/1000).toFixed(0)}k`}/>
                  <Tooltip formatter={(v:number)=>[formatCurrency(v),'Value']}/>
                  <Bar dataKey="value" fill="#2563eb" radius={[4,4,0,0]}/>
                </BarChart>
              </ResponsiveContainer>
            )}
          </Card>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {(stats?.low_stock_count??0)>0 && (
          <Card className="p-5">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-danger-600"/>
                <h3 className="font-semibold text-gray-900">Low Stock</h3>
                <Badge variant="red">{stats?.low_stock_count}</Badge>
              </div>
              <Link to="/inventory?low_stock=true" className="text-sm text-primary-600 flex items-center gap-1">View all <ArrowRight className="w-3 h-3"/></Link>
            </div>
            <div className="space-y-1">
              {lowStock?.items.map(item=>(
                <Link key={item.id} to={`/inventory/${item.id}`} className="flex items-center justify-between p-2.5 rounded-lg hover:bg-gray-50 transition-colors">
                  <div><p className="text-sm font-medium text-gray-900">{item.name}</p><p className="text-xs text-gray-500">{item.sku}</p></div>
                  <Badge variant="red">{item.quantity} left</Badge>
                </Link>
              ))}
            </div>
          </Card>
        )}
        <Card className="p-5">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold text-gray-900">Recent Activity</h3>
            <Link to="/transactions" className="text-sm text-primary-600 flex items-center gap-1">View all <ArrowRight className="w-3 h-3"/></Link>
          </div>
          <div className="divide-y divide-gray-100">
            {!recentTx?.items.length && <p className="text-sm text-gray-400 py-6 text-center">No activity yet</p>}
            {recentTx?.items.map(tx=>{
              const meta=TX_LABELS[tx.transaction_type]??{label:tx.transaction_type,color:'gray'};
              return (
                <div key={tx.id} className="py-2.5 flex items-start justify-between gap-2">
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900 truncate">{tx.item_name}</p>
                    <p className="text-xs text-gray-500">{tx.performed_by_username} · {tx.item_sku}</p>
                  </div>
                  <div className="text-right flex-shrink-0">
                    <Badge variant={meta.color as 'blue'|'red'|'green'|'yellow'|'gray'}>{meta.label}</Badge>
                    <p className="text-xs text-gray-400 mt-1">{formatRelativeTime(tx.created_at)}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </Card>
      </div>
      {stockTimeline && stockTimeline.length > 0 && (
        <Card className="p-5">
          <h3 className="font-semibold text-gray-900 mb-4">Stock Changes (Last 30 Days)</h3>
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={stockTimeline}>
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Line type="monotone" dataKey="change" stroke="#2563eb" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </Card>
      )}

      {topStocked && topStocked.length > 0 && (
        <Card className="p-5">
          <h3 className="font-semibold text-gray-900 mb-4">Top 10 Most Stocked</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={topStocked} layout="vertical" margin={{ left: 80, right: 10 }}>
              <XAxis type="number" tick={{ fontSize: 11 }} />
              <YAxis dataKey="name" type="category" tick={{ fontSize: 10 }} width={80} />
              <Tooltip />
              <Bar dataKey="quantity" fill="#2563eb" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>
      )}
    </div>
  );
}
