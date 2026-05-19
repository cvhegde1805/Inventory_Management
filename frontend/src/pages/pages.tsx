// ============================================================
// Add Item Page
// ============================================================
import { useNavigate } from 'react-router-dom';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import toast from 'react-hot-toast';
import { ArrowLeft } from 'lucide-react';
import { createInventoryItem } from '@/api/inventory';
import { InventoryForm, type InventoryFormValues } from '@/components/inventory/InventoryForm';
import { Card, Button } from '@/components/ui';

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
    mutation.mutate({
      ...data,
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
        <InventoryForm
          onSubmit={onSubmit}
          isLoading={mutation.isPending}
          submitLabel="Create Item"
        />
      </Card>
    </div>
  );
}

// ============================================================
// Edit Item Page
// ============================================================
import { useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getInventoryItem, updateInventoryItem } from '@/api/inventory';
import { Skeleton } from '@/components/ui';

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
    mutationFn: (data: InventoryFormValues) => updateInventoryItem(id!, data),
    onSuccess: (updated) => {
      toast.success(`"${updated.name}" updated!`);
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
          onSubmit={async (data) => { mutation.mutate(data); }}
          isLoading={mutation.isPending}
          submitLabel="Save Changes"
        />
      </Card>
    </div>
  );
}

// ============================================================
// Inventory Detail Page
// ============================================================
import { Edit as EditIcon, Trash2 } from 'lucide-react';
import { deleteInventoryItem as deleteItem } from '@/api/inventory';
import { useAuth } from '@/contexts/AuthContext';
import { Badge, ConfirmDialog } from '@/components/ui';
import { useState } from 'react';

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
    return (
      <div className="text-center py-20 text-gray-500">Item not found.</div>
    );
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
              <dt className="text-xs font-medium text-gray-500 uppercase tracking-wider">{label}</dt>
              <dd className={`mt-1 text-sm font-medium ${label === 'Quantity' && item.is_low_stock ? 'text-danger-600' : 'text-gray-900'}`}>
                {value}
              </dd>
            </div>
          ))}
        </dl>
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

// ============================================================
// Profile Page
// ============================================================
import { ShieldCheck, Mail, User as UserIcon, Calendar } from 'lucide-react';

export function ProfilePage() {
  const { user } = useAuth();

  if (!user) return null;

  return (
    <div className="max-w-lg mx-auto">
      <Card className="p-8">
        <div className="text-center mb-6">
          <div className="w-20 h-20 rounded-full bg-primary-600 flex items-center justify-center mx-auto mb-3">
            <span className="text-white text-2xl font-bold uppercase">
              {user.username.slice(0, 2)}
            </span>
          </div>
          <h2 className="text-xl font-bold text-gray-900">{user.username}</h2>
          <div className="flex items-center justify-center gap-1 mt-1">
            {user.role === 'admin' && <ShieldCheck className="w-4 h-4 text-primary-600" />}
            <Badge variant={user.role === 'admin' ? 'blue' : 'gray'}>
              {user.role}
            </Badge>
          </div>
        </div>

        <div className="space-y-4 border-t border-gray-100 pt-6">
          {[
            { icon: Mail, label: 'Email', value: user.email },
            { icon: UserIcon, label: 'Username', value: user.username },
            {
              icon: Calendar,
              label: 'Member Since',
              value: new Date(user.created_at).toLocaleDateString('en-US', {
                year: 'numeric', month: 'long', day: 'numeric',
              }),
            },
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
    </div>
  );
}

// ============================================================
// Unauthorized Page
// ============================================================
import { ShieldOff } from 'lucide-react';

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
          <Button variant="outline" onClick={() => navigate(-1)}>Go Back</Button>
          <Button onClick={() => navigate('/dashboard')}>Dashboard</Button>
        </div>
      </div>
    </div>
  );
}
