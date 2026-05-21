import { useState, useCallback } from 'react';
import { Upload } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  Search,
  Plus,
  Filter,
  Edit,
  Trash2,
  Eye,
  ChevronUp,
  ChevronDown,
  ChevronsUpDown,
  Package,
} from 'lucide-react';
import toast from 'react-hot-toast';
import { exportInventoryCSV } from '@/utils/exportCSV';
import { Download } from 'lucide-react';
import { getInventoryItems, deleteInventoryItem } from '@/api/inventory';
import apiClient from '@/api/client';
import {
  Button,
  Badge,
  Card,
  Spinner,
  ConfirmDialog,
  EmptyState,
  Input,
  Select,
} from '@/components/ui';
import { useAuth } from '@/contexts/AuthContext';
import type { InventoryItem } from '@/types/inventory';
import { useDebounce } from '@/hooks/useDebounce';

const CATEGORIES = [
  'Electronics','Furniture','Clothing','Food & Beverage',
  'Office Supplies','Tools & Hardware','Automotive',
  'Healthcare','Sports & Outdoors','Books & Media','Other',
];

type SortField = 'name' | 'sku' | 'quantity' | 'price' | 'category' | 'created_at';

function SortIcon({ field, current, order }: { field: SortField; current: SortField; order: string }) {
  if (field !== current) return <ChevronsUpDown className="w-3.5 h-3.5 text-gray-300" />;
  return order === 'asc'
    ? <ChevronUp className="w-3.5 h-3.5 text-primary-600" />
    : <ChevronDown className="w-3.5 h-3.5 text-primary-600" />;
}

export function InventoryListPage() {
  const { isAdmin } = useAuth();
  const queryClient = useQueryClient();

  const [searchInput, setSearchInput] = useState('');
  const [category, setCategory] = useState('');
  const [lowStock, setLowStock] = useState(false);
  const [page, setPage] = useState(1);
  const [sortBy, setSortBy] = useState<SortField>('created_at');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [deleteTarget, setDeleteTarget] = useState<InventoryItem | null>(null);

  const search = useDebounce(searchInput, 350);

  const { data, isLoading, isFetching } = useQuery({
    queryKey: ['inventory', { search, category, lowStock, page, sortBy, sortOrder }],
    queryFn: () =>
      getInventoryItems({
        search: search || undefined,
        category: category || undefined,
        low_stock: lowStock || undefined,
        page,
        page_size: 15,
        sort_by: sortBy,
        sort_order: sortOrder,
      }),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => deleteInventoryItem(id),
    onSuccess: () => {
      toast.success('Item deleted successfully');
      queryClient.invalidateQueries({ queryKey: ['inventory'] });
      setDeleteTarget(null);
    },
    onError: () => toast.error('Failed to delete item'),
  });

  const handleSort = useCallback(
    (field: SortField) => {
      if (sortBy === field) {
        setSortOrder((o) => (o === 'asc' ? 'desc' : 'asc'));
      } else {
        setSortBy(field);
        setSortOrder('asc');
      }
      setPage(1);
    },
    [sortBy]
  );

  const ThButton = ({ field, label }: { field: SortField; label: string }) => (
    <button
      className="flex items-center gap-1 font-semibold text-gray-600 hover:text-gray-900 transition-colors"
      onClick={() => handleSort(field)}
    >
      {label}
      <SortIcon field={field} current={sortBy} order={sortOrder} />
    </button>
  );

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-gray-900">Inventory</h2>
          <p className="text-sm text-gray-500">
            {data ? `${data.total} items total` : 'Loading...'}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" leftIcon={<Download className="w-4 h-4" />}
            onClick={() => data && exportInventoryCSV(data.items, 'inventory.csv')}>
            Export CSV
          </Button>
          {isAdmin && (
            <label className="cursor-pointer">
              <input
                type="file"
                accept=".csv"
                className="hidden"
                onChange={async (e) => {
                  const file = e.target.files?.[0];
                  if (!file) return;
                  const formData = new FormData();
                  formData.append('file', file);
                  try {
                    const res = await apiClient.post('/inventory/bulk-import', formData, {
                      headers: { 'Content-Type': 'multipart/form-data' },
                    });
                    toast.success(`Imported ${res.data.created_count} items. Errors: ${res.data.error_count}`);
                    queryClient.invalidateQueries({ queryKey: ['inventory'] });
                  } catch {
                    toast.error('Import failed');
                  }
                }}
              />
              <Button
                variant="outline"
                size="sm"
                leftIcon={<Upload className="w-4 h-4" />}
                onClick={() => {}}
              >
                Import CSV
              </Button>
            </label>
          )}
          {isAdmin && (
            <Link to="/inventory/add">
              <Button leftIcon={<Plus className="w-4 h-4" />}>Add Item</Button>
            </Link>
          )}
        </div>
      </div>

      {/* Filters row */}
      <Card className="p-4">
        <div className="flex flex-wrap gap-3">
          <div className="flex-1 min-w-48">
            <Input
              placeholder="Search name or SKU..."
              value={searchInput}
              onChange={(e) => { setSearchInput(e.target.value); setPage(1); }}
              leftIcon={<Search className="w-4 h-4" />}
            />
          </div>
          <div className="w-44">
            <Select
              value={category}
              onChange={(e) => { setCategory(e.target.value); setPage(1); }}
            >
              <option value="">All Categories</option>
              {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
            </Select>
          </div>
          <label className="flex items-center gap-2 cursor-pointer select-none">
            <input
              type="checkbox"
              checked={lowStock}
              onChange={(e) => { setLowStock(e.target.checked); setPage(1); }}
              className="w-4 h-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
            />
            <span className="text-sm text-gray-600 flex items-center gap-1">
              <Filter className="w-3.5 h-3.5" /> Low stock only
            </span>
          </label>
        </div>
      </Card>

      {/* Table */}
      <Card>
        {isLoading ? (
          <div className="flex items-center justify-center py-20">
            <Spinner className="w-8 h-8" />
          </div>
        ) : data?.items.length === 0 ? (
          <EmptyState
            icon={<Package className="w-8 h-8" />}
            title="No items found"
            description="Try adjusting your filters or add a new item."
            action={
              isAdmin ? (
                <Link to="/inventory/add">
                  <Button leftIcon={<Plus className="w-4 h-4" />}>Add First Item</Button>
                </Link>
              ) : undefined
            }
          />
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-200 bg-gray-50">
                    <th className="text-left px-4 py-3"><ThButton field="name" label="Name" /></th>
                    <th className="text-left px-4 py-3"><ThButton field="sku" label="SKU" /></th>
                    <th className="text-left px-4 py-3"><ThButton field="category" label="Category" /></th>
                    <th className="text-right px-4 py-3"><ThButton field="quantity" label="Qty" /></th>
                    <th className="text-right px-4 py-3"><ThButton field="price" label="Price" /></th>
                    <th className="text-left px-4 py-3">Supplier</th>
                    <th className="text-right px-4 py-3">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {data?.items.map((item) => (
                    <tr key={item.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3">
                        <Link
                          to={`/inventory/${item.id}`}
                          className="font-medium text-gray-900 hover:text-primary-600 transition-colors"
                        >
                          {item.name}
                        </Link>
                      </td>
                      <td className="px-4 py-3 text-gray-500 font-mono text-xs">{item.sku}</td>
                      <td className="px-4 py-3">
                        <Badge variant="gray">{item.category}</Badge>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <span className={item.is_low_stock ? 'text-danger-600 font-semibold' : 'text-gray-900'}>
                          {item.quantity}
                        </span>
                        {item.is_low_stock && (
                          <span className="ml-1 text-xs text-danger-500">⚠</span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-right font-medium text-gray-900">
                        ${Number(item.price).toFixed(2)}
                      </td>
                      <td className="px-4 py-3 text-gray-500 text-xs">{item.supplier ?? '—'}</td>
                      <td className="px-4 py-3">
                        <div className="flex items-center justify-end gap-1">
                          <Link to={`/inventory/${item.id}`}>
                            <Button variant="ghost" size="sm" className="p-1.5">
                              <Eye className="w-4 h-4" />
                            </Button>
                          </Link>
                          {isAdmin && (
                            <>
                              <Link to={`/inventory/${item.id}/edit`}>
                                <Button variant="ghost" size="sm" className="p-1.5">
                                  <Edit className="w-4 h-4" />
                                </Button>
                              </Link>
                              <Button
                                variant="ghost"
                                size="sm"
                                className="p-1.5 hover:text-danger-600"
                                onClick={() => setDeleteTarget(item)}
                              >
                                <Trash2 className="w-4 h-4" />
                              </Button>
                            </>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            {data && data.pages > 1 && (
              <div className="flex items-center justify-between px-4 py-3 border-t border-gray-200">
                <p className="text-sm text-gray-500">
                  Page {data.page} of {data.pages} · {data.total} items
                </p>
                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={page === 1}
                    onClick={() => setPage((p) => p - 1)}
                  >
                    Previous
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={page === data.pages}
                    onClick={() => setPage((p) => p + 1)}
                  >
                    Next
                  </Button>
                </div>
              </div>
            )}
          </>
        )}

        {isFetching && !isLoading && (
          <div className="absolute top-2 right-2">
            <Spinner className="w-4 h-4" />
          </div>
        )}
      </Card>

      {/* Delete confirmation */}
      <ConfirmDialog
        isOpen={!!deleteTarget}
        onClose={() => setDeleteTarget(null)}
        onConfirm={() => deleteTarget && deleteMutation.mutate(deleteTarget.id)}
        title="Delete Item"
        message={`Are you sure you want to delete "${deleteTarget?.name}"? This action cannot be undone.`}
        confirmLabel="Delete"
        isLoading={deleteMutation.isPending}
      />
    </div>
  );
}
