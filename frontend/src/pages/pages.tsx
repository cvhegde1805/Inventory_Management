// ============================================================
// All Page Components
// ============================================================
import { useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import toast from 'react-hot-toast';
import { ArrowLeft, Edit as EditIcon, ShieldOff, Trash2 } from 'lucide-react';
import { createInventoryItem, deleteInventoryItem as deleteItem, getInventoryItem, updateInventoryItem } from '@/api/inventory';
import { InventoryForm, type InventoryFormValues } from '@/components/inventory/InventoryForm';
import { Badge, Button, Card, ConfirmDialog, Skeleton } from '@/components/ui';
import { useAuth } from '@/contexts/AuthContext';

// ── Add Item ──────────────────────────────────────────────────────────────────

export function AddItemPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: createInventoryItem,
    onSuccess: (item) => {
      toast.success(`"${item.name}" added to inventory!`);
      queryClient.invalidateQueries({ queryKey: ['inventory'] });
      navigate('/inventory');
    },
    onError: (err: unknown) => {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'Failed to create item';
      toast.error(msg);
    },
  });

  const onSubmit = async (data: InventoryFormValues) => {
    await mutation.mutateAsync({
      name: data.name,
      sku: data.sku,
      quantity: data.quantity,
      price: data.price,
      category: data.category,
      description: data.description || undefined,
      supplier: data.supplier || undefined,
    });
  };

  return (
    <div className="max-w-3xl mx-auto space-y-4">
      <div className="flex items-center gap-3">
        <Button variant="ghost" size="sm" onClick={() => navigate(-1)}>
          <ArrowLeft className="w-4 h-4" />
        </Button>
        <div>
          <h2 className="text-xl font-bold text-gray-900">Add Inventory Item</h2>
          <p className="text-sm text-gray-500">Create a new item in the inventory</p>
        </div>
      </div>
      <Card className="p-6">
        <InventoryForm onSubmit={onSubmit} isLoading={mutation.isPending} submitLabel="Create Item" />
      </Card>
    </div>
  );
}

// ── Edit Item ─────────────────────────────────────────────────────────────────

export function EditItemPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: item, isLoading } = useQuery({
    queryKey: ['inventory', id],
    queryFn: () => getInventoryItem(id!),
    enabled: !!id,
  });

  const mutation = useMutation({
    mutationFn: async (data: InventoryFormValues): Promise<void> => {
      await updateInventoryItem(id!, data);
    },
    onSuccess: () => {
      toast.success('Item updated!');
      queryClient.invalidateQueries({ queryKey: ['inventory'] });
      navigate(`/inventory/${id}`);
    },
    onError: (err: unknown) => {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'Failed to update item';
      toast.error(msg);
    },
  });

  if (isLoading) {
    return (
      <div className="max-w-3xl mx-auto space-y-4">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-96 rounded-xl" />
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto space-y-4">
      <div className="flex items-center gap-3">
        <Button variant="ghost" size="sm" onClick={() => navigate(-1)}>
          <ArrowLeft className="w-4 h-4" />
        </Button>
        <div>
          <h2 className="text-xl font-bold text-gray-900">Edit Item</h2>
          <p className="text-sm text-gray-500">{item?.name}</p>
        </div>
      </div>
      <Card className="p-6">
        <InventoryForm
          defaultValues={item}
          onSubmit={async (data) => mutation.mutateAsync(data)}
          isLoading={mutation.isPending}
          submitLabel="Save Changes"
        />
      </Card>
    </div>
  );
}

// ── Inventory Detail ──────────────────────────────────────────────────────────

export function InventoryDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { isAdmin } = useAuth();
  const [showDelete, setShowDelete] = useState(false);

  const { data: item, isLoading } = useQuery({
    queryKey: ['inventory', id],
    queryFn: () => getInventoryItem(id!),
    enabled: !!id,
  });

  const deleteMutation = useMutation({
    mutationFn: () => deleteItem(id!),
    onSuccess: () => {
      toast.success('Item deleted');
      queryClient.invalidateQueries({ queryKey: ['inventory'] });
      navigate('/inventory');
    },
  });

  if (isLoading) {
    return (
      <div className="max-w-2xl mx-auto space-y-4">
        <Skeleton className="h-8 w-56" />
        <Skeleton className="h-72 rounded-xl" />
      </div>
    );
  }

  if (!item) {
    return <div className="text-center py-20 text-gray-500">Item not found.</div>;
  }

  const fields = [
    { label: 'SKU', value: item.sku },
    { label: 'Category', value: item.category },
    { label: 'Supplier', value: item.supplier ?? '—' },
    { label: 'Quantity', value: `${item.quantity}${item.is_low_stock ? ' ⚠ Low stock' : ''}` },
    { label: 'Price', value: `$${Number(item.price).toFixed(2)}` },
    {
      label: 'Created',
      value: new Date(item.created_at).toLocaleDateString('en-US', {
        year: 'numeric', month: 'long', day: 'numeric',
      }),
    },
    {
      label: 'Last Updated',
      value: new Date(item.updated_at).toLocaleDateString('en-US', {
        year: 'numeric', month: 'long', day: 'numeric',
      }),
    },
  ];

  return (
    <div className="max-w-2xl mx-auto space-y-4">
      <div className="flex items-center gap-3">
        <Button variant="ghost" size="sm" onClick={() => navigate('/inventory')}>
          <ArrowLeft className="w-4 h-4" />
        </Button>
        <h2 className="text-xl font-bold text-gray-900 flex-1">{item.name}</h2>
        {item.is_low_stock && <Badge variant="red">Low Stock</Badge>}
        {isAdmin && (
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              leftIcon={<EditIcon className="w-4 h-4" />}
              onClick={() => navigate(`/inventory/${id}/edit`)}
            >
              Edit
            </Button>
            <Button
              variant="danger"
              size="sm"
              leftIcon={<Trash2 className="w-4 h-4" />}
              onClick={() => setShowDelete(true)}
            >
              Delete
            </Button>
          </div>
        )}
      </div>

      <Card className="p-6">
        {item.description && (
          <p className="text-gray-600 text-sm mb-6 pb-6 border-b border-gray-100">
            {item.description}
          </p>
        )}
        <dl className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {fields.map(({ label, value }) => (
            <div key={label}>
              <dt className="text-xs font-medium text-gray-500 uppercase tracking-wider">
                {label}
              </dt>
              <dd
                className={`mt-1 text-sm font-medium ${
                  label === 'Quantity' && item.is_low_stock
                    ? 'text-danger-600'
                    : 'text-gray-900'
                }`}
              >
                {value}
              </dd>
            </div>
          ))}
        </dl>
      </Card>

      <Card className="p-6">
        <h3 className="font-semibold text-gray-900 mb-4">QR Code</h3>
        <div className="flex items-center gap-4">
          <img
            src={`${import.meta.env.VITE_API_BASE_URL}/api/v1/inventory/${id}/qrcode`}
            alt="QR Code"
            className="w-32 h-32 border border-gray-200 rounded-lg"
          />
          <div>
            <p className="text-sm text-gray-500 mb-2">Scan to view item details</p>
            
              <a href={String(import.meta.env.VITE_API_BASE_URL) + '/api/v1/inventory/' + String(id) + '/qrcode'}
              download={'qr-' + item.sku + '.png'}
              className="text-sm text-primary-600 hover:text-primary-700 font-medium">
              Download QR Code
            </a>
          </div>
        </div>
      </Card>

      <ConfirmDialog
        isOpen={showDelete}
        onClose={() => setShowDelete(false)}
        onConfirm={() => deleteMutation.mutate()}
        title="Delete Item"
        message={`Delete "${item.name}" permanently?`}
        confirmLabel="Delete"
        isLoading={deleteMutation.isPending}
      />
    </div>
  );
}

// ── Unauthorized Page ─────────────────────────────────────────────────────────

export function UnauthorizedPage() {
  const navigate = useNavigate();
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
      <div className="text-center max-w-md">
        <div className="w-20 h-20 rounded-full bg-danger-100 flex items-center justify-center mx-auto mb-4">
          <ShieldOff className="w-10 h-10 text-danger-600" />
        </div>
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Access Denied</h1>
        <p className="text-gray-500 mb-6">
          You don't have permission to view this page. Admin privileges are required.
        </p>
        <div className="flex gap-3 justify-center">
          <Button variant="outline" onClick={() => navigate(-1)}>
            Go Back
          </Button>
          <Button onClick={() => navigate('/dashboard')}>Dashboard</Button>
        </div>
      </div>
    </div>
  );
}