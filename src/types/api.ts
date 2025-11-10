// API Types for DAM Insight Engine

export interface User {
  id: number;
  email: string;
  username: string;
  full_name?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Token {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  username: string;
  full_name?: string;
  password: string;
}

export interface LoginResponse {
  user: User;
  token: Token;
}

export interface Asset {
  id: number;
  asset_id: string;
  title: string;
  description?: string;
  tags: string[];
  asset_type: "pdf" | "image" | "video" | "document" | "other";
  category?: string;
  file_path: string;
  thumbnail_path?: string;
  file_size: number;
  mime_type: string;
  user_id: number;
  created_at: string;
  updated_at: string;
  metadata?: Record<string, any>;
  score?: number;
  personalized_score?: number;
}

export interface SearchHit {
  _id: string;
  _score: number;
  _source: Asset;
}

export interface SearchResponse {
  total: number;
  max_score?: number;
  hits: SearchHit[];
  took: number;
  page: number;
  size: number;
  total_pages: number;
}

export interface SearchParams {
  q: string;
  weight?: number;
  size?: number;
  page?: number;
  asset_type?: string;
  category?: string;
  tags?: string;
  date_from?: string;
  date_to?: string;
  sort_by?: string;
  sort_order?: "asc" | "desc";
}

export interface UploadAssetParams {
  file: File;
  title: string;
  description?: string;
  tags?: string;
  category?: string;
}

export interface UploadResponse {
  asset_id: string;
  file_path: string;
  thumbnail_path?: string;
  file_size: number;
  mime_type: string;
  message: string;
}

export interface UpdateAssetParams {
  title?: string;
  description?: string;
  tags?: string[];
  asset_type?: string;
  category?: string;
}

export interface FeedbackParams {
  asset_id: string;
  relevant: boolean;
  query?: string;
}

export interface HealthResponse {
  status: string;
  version: string;
  opensearch_status: string;
  database_status: string;
}

export interface ApiError {
  detail: string | any;
  status_code: number;
}
