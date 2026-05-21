export interface InventoryItem {
  id: string; name: string; sku: string; description: string | null;
  quantity: number; price: number; category: string; supplier: string | null;
  created_at: string; updated_at: string; is_low_stock: boolean;
}
export interface InventoryListResponse {
  items: InventoryItem[]; total: number; page: number; page_size: number; pages: number;
}
export interface CreateItemRequest {
  name: string; sku: string; description?: string; quantity: number;
  price: number; category: string; supplier?: string;
}
export interface UpdateItemRequest {
  name?: string; sku?: string; description?: string; quantity?: number;
  price?: number; category?: string; supplier?: string;
}
export interface InventoryFilters {
  page?: number; page_size?: number; search?: string; category?: string;
  supplier?: string; low_stock?: boolean; sort_by?: string; sort_order?: 'asc' | 'desc';
}
export interface Transaction {
  id: string; item_id: string | null; item_name: string; item_sku: string;
  transaction_type: 'created' | 'updated' | 'deleted' | 'stock_in' | 'stock_out' | 'price_change';
  quantity_before: number | null; quantity_after: number | null; quantity_change: number | null;
  price_before: string | null; price_after: string | null; notes: string | null;
  performed_by_username: string; created_at: string;
}
export interface TransactionListResponse {
  items: Transaction[]; total: number; page: number; page_size: number; pages: number;
}
export interface DashboardStats {
  total_items: number; low_stock_count: number; total_value: number; categories: number;
  category_chart: Array<{ name: string; value: number }>;
  value_chart: Array<{ name: string; value: number }>;
}
