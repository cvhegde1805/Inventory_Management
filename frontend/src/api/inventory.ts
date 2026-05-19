import apiClient from './client';
import type {
  CreateItemRequest,
  InventoryFilters,
  InventoryItem,
  InventoryListResponse,
  UpdateItemRequest,
} from '@/types/inventory';

export async function getInventoryItems(
  filters: InventoryFilters = {}
): Promise<InventoryListResponse> {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      params.append(key, String(value));
    }
  });
  const response = await apiClient.get<InventoryListResponse>(
    `/inventory?${params.toString()}`
  );
  return response.data;
}

export async function getInventoryItem(id: string): Promise<InventoryItem> {
  const response = await apiClient.get<InventoryItem>(`/inventory/${id}`);
  return response.data;
}

export async function createInventoryItem(
  data: CreateItemRequest
): Promise<InventoryItem> {
  const response = await apiClient.post<InventoryItem>('/inventory', data);
  return response.data;
}

export async function updateInventoryItem(
  id: string,
  data: UpdateItemRequest
): Promise<InventoryItem> {
  const response = await apiClient.put<InventoryItem>(`/inventory/${id}`, data);
  return response.data;
}

export async function deleteInventoryItem(id: string): Promise<void> {
  await apiClient.delete(`/inventory/${id}`);
}
