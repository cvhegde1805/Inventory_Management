import apiClient from './client';
import type { DashboardStats, TransactionListResponse } from '@/types/inventory';
import type { UserListResponse } from '@/types/auth';

// ── Dashboard ─────────────────────────────────────────────
export async function getDashboardStats(): Promise<DashboardStats> {
  const res = await apiClient.get<DashboardStats>('/dashboard/stats');
  return res.data;
}

// ── Transactions ──────────────────────────────────────────
export async function getTransactions(page = 1, page_size = 20): Promise<TransactionListResponse> {
  const res = await apiClient.get<TransactionListResponse>(`/transactions?page=${page}&page_size=${page_size}`);
  return res.data;
}

export async function getItemTransactions(itemId: string, page = 1): Promise<TransactionListResponse> {
  const res = await apiClient.get<TransactionListResponse>(`/transactions/item/${itemId}?page=${page}`);
  return res.data;
}

// ── Users (admin) ─────────────────────────────────────────
export async function getUsers(page = 1, page_size = 20): Promise<UserListResponse> {
  const res = await apiClient.get<UserListResponse>(`/users?page=${page}&page_size=${page_size}`);
  return res.data;
}

export async function updateUser(id: string, data: Record<string, unknown>) {
  const res = await apiClient.put(`/users/${id}`, data);
  return res.data;
}

export async function deleteUser(id: string): Promise<void> {
  await apiClient.delete(`/users/${id}`);
}

export async function changePassword(currentPassword: string, newPassword: string): Promise<void> {
  await apiClient.post('/users/me/change-password', {
    current_password: currentPassword,
    new_password: newPassword,
  });
}
