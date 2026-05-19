import { useQuery } from '@tanstack/react-query';
import { Package, AlertTriangle, TrendingUp, DollarSign } from 'lucide-react';
import { Link } from 'react-router-dom';
import { getInventoryItems } from '@/api/inventory';
import { StatsCard } from '@/components/inventory/StatsCard';
import { Badge, Card, Skeleton } from '@/components/ui';
import { useAuth } from '@/contexts/AuthContext';

export function DashboardPage() {
  const { user } = useAuth();

  const { data: allItems, isLoading } = useQuery({
    queryKey: ['inventory', 'dashboard'],
    queryFn: () => getInventoryItems({ page_size: 100 }),
  });

  const { data: lowStockItems } = useQuery({
    queryKey: ['inventory', 'low-stock'],
    queryFn: () => getInventoryItems({ low_stock: true, page_size: 5 }),
  });

  const totalItems = allItems?.total ?? 0;
  const totalValue = allItems?.items.reduce(
    (sum, item) => sum + item.price * item.quantity,
    0
  ) ?? 0;
  const lowStockCount = lowStockItems?.total ?? 0;
  const categories = new Set(allItems?.items.map((i) => i.category)).size;

  return (
    <div className="space-y-6">
      {/* Welcome */}
      <div>
        <h2 className="text-2xl font-bold text-gray-900">
          Welcome back, {user?.username} 👋
        </h2>
        <p className="text-gray-500 text-sm mt-1">
          Here's an overview of your inventory.
        </p>
      </div>

      {/* Stats */}
      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => (
            <Skeleton key={i} className="h-28 rounded-xl" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatsCard
            title="Total Items"
            value={totalItems}
            icon={<Package className="w-5 h-5" />}
            color="blue"
            subtitle="In inventory"
          />
          <StatsCard
            title="Low Stock"
            value={lowStockCount}
            icon={<AlertTriangle className="w-5 h-5" />}
            color={lowStockCount > 0 ? 'red' : 'green'}
            subtitle="Items below threshold"
          />
          <StatsCard
            title="Categories"
            value={categories}
            icon={<TrendingUp className="w-5 h-5" />}
            color="yellow"
            subtitle="Unique categories"
          />
          <StatsCard
            title="Total Value"
            value={`$${totalValue.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
            icon={<DollarSign className="w-5 h-5" />}
            color="green"
            subtitle="Inventory worth"
          />
        </div>
      )}

      {/* Low Stock Alert */}
      {lowStockCount > 0 && (
        <Card className="p-5">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-danger-600" />
              <h3 className="font-semibold text-gray-900">Low Stock Alerts</h3>
              <Badge variant="red">{lowStockCount} items</Badge>
            </div>
            <Link
              to="/inventory?low_stock=true"
              className="text-sm text-primary-600 hover:text-primary-700 font-medium"
            >
              View all
            </Link>
          </div>
          <div className="space-y-2">
            {lowStockItems?.items.map((item) => (
              <Link
                key={item.id}
                to={`/inventory/${item.id}`}
                className="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 transition-colors"
              >
                <div>
                  <p className="text-sm font-medium text-gray-900">{item.name}</p>
                  <p className="text-xs text-gray-500">SKU: {item.sku}</p>
                </div>
                <Badge variant="red">{item.quantity} left</Badge>
              </Link>
            ))}
          </div>
        </Card>
      )}

      {/* Recent Items */}
      <Card className="p-5">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-gray-900">Recent Items</h3>
          <Link
            to="/inventory"
            className="text-sm text-primary-600 hover:text-primary-700 font-medium"
          >
            View all
          </Link>
        </div>
        {isLoading ? (
          <div className="space-y-3">
            {[...Array(5)].map((_, i) => (
              <Skeleton key={i} className="h-12 rounded-lg" />
            ))}
          </div>
        ) : (
          <div className="divide-y divide-gray-100">
            {allItems?.items.slice(0, 5).map((item) => (
              <Link
                key={item.id}
                to={`/inventory/${item.id}`}
                className="flex items-center justify-between py-3 hover:bg-gray-50 px-2 rounded-lg transition-colors"
              >
                <div>
                  <p className="text-sm font-medium text-gray-900">{item.name}</p>
                  <p className="text-xs text-gray-500">
                    {item.category} · SKU: {item.sku}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-semibold text-gray-900">
                    ${Number(item.price).toFixed(2)}
                  </p>
                  <p
                    className={`text-xs ${item.is_low_stock ? 'text-danger-600 font-medium' : 'text-gray-500'}`}
                  >
                    {item.quantity} in stock
                  </p>
                </div>
              </Link>
            ))}
            {allItems?.items.length === 0 && (
              <p className="text-sm text-gray-400 py-6 text-center">
                No items yet. Add your first inventory item!
              </p>
            )}
          </div>
        )}
      </Card>
    </div>
  );
}
