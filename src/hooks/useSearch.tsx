import { useState } from "react";
import { searchAssets } from "@/lib/api";
import { Asset } from "@/components/AssetCard";
import { useToast } from "@/hooks/use-toast";

export const useSearch = () => {
  const [results, setResults] = useState<Asset[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const { toast } = useToast();

  const performSearch = async (query: string, semanticWeight: number) => {
    if (!query.trim()) {
      setResults([]);
      return;
    }

    setIsLoading(true);
    try {
      const response = await searchAssets({ q: query, weight: semanticWeight, k: 20 });
      
      const assets: Asset[] = response.hits.hits.map((hit: any) => ({
        id: hit._source.asset_id,
        title: hit._source.title,
        description: hit._source.description,
        tags: hit._source.tags.split(" "),
        type: "pdf" as const,
        category: hit._source.category || "Uncategorized",
        score: hit._score / 100,
        file_path: hit._source.file_path,
      }));

      setResults(assets);
    } catch (error) {
      toast({
        title: "Search failed",
        description: "Make sure the backend server is running on http://localhost:8000",
        variant: "destructive",
      });
      setResults([]);
    } finally {
      setIsLoading(false);
    }
  };

  return { results, isLoading, performSearch };
};
