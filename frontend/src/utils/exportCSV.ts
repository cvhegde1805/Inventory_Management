import type { InventoryItem } from '@/types/inventory';

/**
 * Export inventory items as a CSV file download.
 */
export function exportInventoryCSV(items: InventoryItem[], filename = 'inventory.csv'): void {
  const headers = ['Name', 'SKU', 'Category', 'Supplier', 'Quantity', 'Price', 'Low Stock', 'Created At'];

  const rows = items.map(item => [
    `"${item.name.replace(/"/g, '""')}"`,
    `"${item.sku}"`,
    `"${item.category}"`,
    `"${item.supplier ?? ''}"`,
    item.quantity,
    Number(item.price).toFixed(2),
    item.is_low_stock ? 'Yes' : 'No',
    `"${new Date(item.created_at).toLocaleDateString()}"`,
  ]);

  const csvContent = [headers.join(','), ...rows.map(r => r.join(','))].join('\n');
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

/**
 * Format currency
 */
export function formatCurrency(value: number): string {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value);
}

/**
 * Format date
 */
export function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString('en-US', {
    year: 'numeric', month: 'short', day: 'numeric',
  });
}

/**
 * Format relative time (e.g. "2 hours ago")
 */
export function formatRelativeTime(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const minutes = Math.floor(diff / 60000);
  if (minutes < 1) return 'just now';
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days}d ago`;
  return formatDate(dateStr);
}
