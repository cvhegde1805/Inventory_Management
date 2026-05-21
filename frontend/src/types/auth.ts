export interface User {
  id: string; email: string; username: string;
  role: 'admin' | 'viewer'; is_active: boolean; created_at: string;
}
export interface TokenResponse {
  access_token: string; refresh_token: string; token_type: string; expires_in: number;
}
export interface LoginRequest { username: string; password: string; }
export interface RegisterRequest { email: string; username: string; password: string; role?: 'admin' | 'viewer'; }
export interface UserListItem {
  id: string; email: string; username: string; role: string;
  is_active: boolean; created_at: string;
}
export interface UserListResponse {
  items: UserListItem[]; total: number; page: number; page_size: number; pages: number;
}
