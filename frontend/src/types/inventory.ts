// ============================================================
// Inventory Types
// ============================================================

export interface InventoryItem {
  id: string;
  name: string;
  sku: string;
  description: string | null;
  quantity: number;
  price: number;
  category: string;
  supplier: string | null;
  created_at: string;
  updated_at: string;
  is_low_stock: boolean;
}

export interface InventoryListResponse {
  items: InventoryItem[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface CreateItemRequest {
  name: string;
  sku: string;
  description?: string;
  quantity: number;
  price: number;
  category: string;
  supplier?: string;
}

export interface UpdateItemRequest {
  name?: string;
  sku?: string;
  description?: string;
  quantity?: number;
  price?: number;
  category?: string;
  supplier?: string;
}

export interface InventoryFilters {
  page?: number;
  page_size?: number;
  search?: string;
  category?: string;
  supplier?: string;
  low_stock?: boolean;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}
