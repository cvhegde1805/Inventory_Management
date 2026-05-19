import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Button, Input, Select, Textarea } from '@/components/ui';
import type { InventoryItem } from '@/types/inventory';

const schema = z.object({
  name: z.string().min(1, 'Name is required').max(255),
  sku: z.string().min(1, 'SKU is required').max(100),
  description: z.string().max(5000).optional().or(z.literal('')),
  quantity: z.coerce.number().int().min(0, 'Quantity must be ≥ 0'),
  price: z.coerce.number().min(0, 'Price must be ≥ 0'),
  category: z.string().min(1, 'Category is required').max(100),
  supplier: z.string().max(255).optional().or(z.literal('')),
});

export type InventoryFormValues = z.infer<typeof schema>;

const CATEGORIES = [
  'Electronics',
  'Furniture',
  'Clothing',
  'Food & Beverage',
  'Office Supplies',
  'Tools & Hardware',
  'Automotive',
  'Healthcare',
  'Sports & Outdoors',
  'Books & Media',
  'Other',
];

interface InventoryFormProps {
  defaultValues?: Partial<InventoryItem>;
  onSubmit: (data: InventoryFormValues) => Promise<void>;
  isLoading?: boolean;
  submitLabel?: string;
}

export function InventoryForm({
  defaultValues,
  onSubmit,
  isLoading = false,
  submitLabel = 'Save Item',
}: InventoryFormProps) {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<InventoryFormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: defaultValues?.name ?? '',
      sku: defaultValues?.sku ?? '',
      description: defaultValues?.description ?? '',
      quantity: defaultValues?.quantity ?? 0,
      price: defaultValues?.price ?? 0,
      category: defaultValues?.category ?? '',
      supplier: defaultValues?.supplier ?? '',
    },
  });

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
        <Input
          label="Item Name *"
          placeholder="e.g. Ergonomic Office Chair"
          error={errors.name?.message}
          {...register('name')}
        />
        <Input
          label="SKU *"
          placeholder="e.g. CHAIR-ERG-001"
          error={errors.sku?.message}
          {...register('sku')}
        />
      </div>

      <Textarea
        label="Description"
        placeholder="Optional description..."
        rows={3}
        error={errors.description?.message}
        {...register('description')}
      />

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
        <Input
          label="Quantity *"
          type="number"
          min={0}
          step={1}
          error={errors.quantity?.message}
          {...register('quantity')}
        />
        <Input
          label="Price ($) *"
          type="number"
          min={0}
          step={0.01}
          placeholder="0.00"
          error={errors.price?.message}
          {...register('price')}
        />
        <Select
          label="Category *"
          error={errors.category?.message}
          {...register('category')}
        >
          <option value="">Select category...</option>
          {CATEGORIES.map((cat) => (
            <option key={cat} value={cat}>
              {cat}
            </option>
          ))}
        </Select>
      </div>

      <Input
        label="Supplier"
        placeholder="e.g. ACME Corporation"
        error={errors.supplier?.message}
        {...register('supplier')}
      />

      <div className="pt-2 flex justify-end">
        <Button type="submit" loading={isLoading} size="lg">
          {submitLabel}
        </Button>
      </div>
    </form>
  );
}
