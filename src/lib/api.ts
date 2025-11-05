const API_BASE_URL = "http://localhost:8000/api";

export interface SearchParams {
  q: string;
  weight?: number;
  k?: number;
}

export interface IndexAssetParams {
  asset_id: string;
  title: string;
  tags: string;
  description: string;
}

export interface FeedbackParams {
  asset_id: string;
  score: number;
}

export const searchAssets = async ({ q, weight = 0.3, k = 20 }: SearchParams) => {
  const params = new URLSearchParams({
    q,
    weight: weight.toString(),
    k: k.toString(),
  });
  
  const response = await fetch(`${API_BASE_URL}/search?${params}`);
  if (!response.ok) throw new Error("Search failed");
  return response.json();
};

export const indexAsset = async (params: IndexAssetParams) => {
  const response = await fetch(`${API_BASE_URL}/index`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!response.ok) throw new Error("Indexing failed");
  return response.json();
};

export const submitFeedback = async (params: FeedbackParams) => {
  const response = await fetch(`${API_BASE_URL}/feedback`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!response.ok) throw new Error("Feedback submission failed");
  return response.json();
};
