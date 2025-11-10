import type {
  LoginRequest,
  RegisterRequest,
  LoginResponse,
  User,
  SearchParams,
  SearchResponse,
  UploadAssetParams,
  UploadResponse,
  Asset,
  UpdateAssetParams,
  FeedbackParams,
  HealthResponse,
  ApiError
} from "../types/api";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

// Auth token management
let authToken: string | null = null;

export const setAuthToken = (token: string | null) => {
  authToken = token;
  if (token) {
    localStorage.setItem("auth_token", token);
  } else {
    localStorage.removeItem("auth_token");
  }
};

export const getAuthToken = (): string | null => {
  if (!authToken) {
    authToken = localStorage.getItem("auth_token");
  }
  return authToken;
};

export const clearAuthToken = () => {
  authToken = null;
  localStorage.removeItem("auth_token");
};

// Base fetch with auth
const fetchWithAuth = async (url: string, options: RequestInit = {}) => {
  const token = getAuthToken();
  const headers: HeadersInit = {
    ...options.headers,
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (response.status === 401) {
    // Token expired or invalid
    clearAuthToken();
    throw new Error("Authentication required");
  }

  if (!response.ok) {
    const error: ApiError = await response.json().catch(() => ({
      detail: "An error occurred",
      status_code: response.status,
    }));
    throw new Error(error.detail || "Request failed");
  }

  return response;
};

// Authentication API
export const authApi = {
  register: async (data: RegisterRequest): Promise<User> => {
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Registration failed");
    }

    return response.json();
  },

  login: async (credentials: LoginRequest): Promise<LoginResponse> => {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(credentials),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Login failed");
    }

    const data: LoginResponse = await response.json();
    setAuthToken(data.token.access_token);
    return data;
  },

  logout: async (): Promise<void> => {
    try {
      await fetchWithAuth(`${API_BASE_URL}/auth/logout`, { method: "POST" });
    } finally {
      clearAuthToken();
    }
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await fetchWithAuth(`${API_BASE_URL}/auth/me`);
    return response.json();
  },
};

// Assets API
export const assetsApi = {
  upload: async (params: UploadAssetParams): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append("file", params.file);
    formData.append("title", params.title);
    if (params.description) formData.append("description", params.description);
    if (params.tags) formData.append("tags", params.tags);
    if (params.category) formData.append("category", params.category);

    const response = await fetchWithAuth(`${API_BASE_URL}/assets/upload`, {
      method: "POST",
      body: formData,
    });

    return response.json();
  },

  getById: async (assetId: string): Promise<Asset> => {
    const response = await fetchWithAuth(`${API_BASE_URL}/assets/${assetId}`);
    return response.json();
  },

  update: async (
    assetId: string,
    data: UpdateAssetParams
  ): Promise<Asset> => {
    const response = await fetchWithAuth(`${API_BASE_URL}/assets/${assetId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });

    return response.json();
  },

  delete: async (assetId: string): Promise<void> => {
    await fetchWithAuth(`${API_BASE_URL}/assets/${assetId}`, {
      method: "DELETE",
    });
  },

  list: async (params?: {
    skip?: number;
    limit?: number;
    asset_type?: string;
    category?: string;
  }): Promise<Asset[]> => {
    const searchParams = new URLSearchParams();
    if (params?.skip) searchParams.append("skip", params.skip.toString());
    if (params?.limit) searchParams.append("limit", params.limit.toString());
    if (params?.asset_type) searchParams.append("asset_type", params.asset_type);
    if (params?.category) searchParams.append("category", params.category);

    const response = await fetchWithAuth(
      `${API_BASE_URL}/assets/?${searchParams}`
    );
    return response.json();
  },

  getDownloadUrl: (assetId: string): string => {
    const token = getAuthToken();
    return `${API_BASE_URL}/assets/${assetId}/download${token ? `?token=${token}` : ''}`;
  },

  getThumbnailUrl: (assetId: string): string => {
    const token = getAuthToken();
    return `${API_BASE_URL}/assets/${assetId}/thumbnail${token ? `?token=${token}` : ''}`;
  },
};

// Search API
export const searchApi = {
  hybrid: async (params: SearchParams): Promise<SearchResponse> => {
    const searchParams = new URLSearchParams();
    searchParams.append("q", params.q);
    if (params.weight !== undefined)
      searchParams.append("weight", params.weight.toString());
    if (params.size) searchParams.append("size", params.size.toString());
    if (params.page) searchParams.append("page", params.page.toString());
    if (params.asset_type) searchParams.append("asset_type", params.asset_type);
    if (params.category) searchParams.append("category", params.category);
    if (params.tags) searchParams.append("tags", params.tags);
    if (params.date_from) searchParams.append("date_from", params.date_from);
    if (params.date_to) searchParams.append("date_to", params.date_to);
    if (params.sort_by) searchParams.append("sort_by", params.sort_by);
    if (params.sort_order) searchParams.append("sort_order", params.sort_order);

    const response = await fetchWithAuth(
      `${API_BASE_URL}/search?${searchParams}`
    );
    return response.json();
  },

  semantic: async (params: {
    q: string;
    size?: number;
    page?: number;
  }): Promise<SearchResponse> => {
    const searchParams = new URLSearchParams();
    searchParams.append("q", params.q);
    if (params.size) searchParams.append("size", params.size.toString());
    if (params.page) searchParams.append("page", params.page.toString());

    const response = await fetchWithAuth(
      `${API_BASE_URL}/search/semantic?${searchParams}`
    );
    return response.json();
  },

  keyword: async (params: {
    q: string;
    size?: number;
    page?: number;
  }): Promise<SearchResponse> => {
    const searchParams = new URLSearchParams();
    searchParams.append("q", params.q);
    if (params.size) searchParams.append("size", params.size.toString());
    if (params.page) searchParams.append("page", params.page.toString());

    const response = await fetchWithAuth(
      `${API_BASE_URL}/search/keyword?${searchParams}`
    );
    return response.json();
  },
};

// Feedback API
export const feedbackApi = {
  submit: async (params: FeedbackParams): Promise<void> => {
    await fetchWithAuth(`${API_BASE_URL}/feedback`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(params),
    });
  },
};

// System API
export const systemApi = {
  health: async (): Promise<HealthResponse> => {
    const response = await fetch(`${API_BASE_URL}/health`);
    if (!response.ok) throw new Error("Health check failed");
    return response.json();
  },

  createIndex: async (): Promise<any> => {
    const response = await fetchWithAuth(`${API_BASE_URL}/create-index`, {
      method: "POST",
    });
    return response.json();
  },
};

// Legacy exports for backward compatibility
export const searchAssets = searchApi.hybrid;
export const submitFeedback = feedbackApi.submit;
