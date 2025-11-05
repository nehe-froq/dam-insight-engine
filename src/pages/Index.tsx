import { useState } from "react";
import { SearchBar } from "@/components/SearchBar";
import { AssetCard, Asset } from "@/components/AssetCard";
import { AssetPreview } from "@/components/AssetPreview";
import { UploadZone } from "@/components/UploadZone";
import { FilterSidebar } from "@/components/FilterSidebar";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  LayoutGrid,
  List,
  Filter,
  Upload,
  FolderOpen,
} from "lucide-react";

// Mock data for demonstration
const mockAssets: Asset[] = [
  {
    id: "1",
    title: "Fresh Mango Juice Packaging Design",
    description: "Cold-pressed mango juice made from organic fruit with modern packaging design featuring vibrant colors",
    tags: ["fruit", "beverage", "packaging", "organic"],
    type: "pdf",
    category: "Marketing Materials",
    score: 0.95,
  },
  {
    id: "2",
    title: "Tropical Mix Smoothie Recipe",
    description: "A tropical blend with mango, pineapple, and coconut creating a refreshing summer drink",
    tags: ["fruit", "smoothie", "tropical", "recipe"],
    type: "image",
    category: "Recipes",
    score: 0.87,
  },
  {
    id: "3",
    title: "Product Photography - Citrus Collection",
    description: "High-resolution product shots of our citrus beverage line including oranges and lemons",
    tags: ["photography", "product", "citrus", "beverage"],
    type: "image",
    category: "Photography",
    score: 0.72,
  },
  {
    id: "4",
    title: "Brand Guidelines 2024",
    description: "Complete brand identity guidelines including logo usage, color palette, and typography standards",
    tags: ["branding", "guidelines", "corporate", "design"],
    type: "pdf",
    category: "Brand Assets",
    score: 0.65,
  },
];

const Index = () => {
  const [searchQuery, setSearchQuery] = useState("");
  const [semanticWeight, setSemanticWeight] = useState(0.3);
  const [viewMode, setViewMode] = useState<"grid" | "list">("grid");
  const [selectedAsset, setSelectedAsset] = useState<Asset | null>(null);
  const [showUpload, setShowUpload] = useState(false);
  const [showFilters, setShowFilters] = useState(false);
  const [results, setResults] = useState<Asset[]>(mockAssets);
  const [selectedFilters, setSelectedFilters] = useState({
    types: [] as string[],
    categories: [] as string[],
    tags: [] as string[],
  });

  const availableFilters = {
    types: ["pdf", "image", "video"],
    categories: ["Marketing Materials", "Recipes", "Photography", "Brand Assets"],
    tags: ["fruit", "beverage", "packaging", "organic", "smoothie", "tropical"],
  };

  const handleSearch = () => {
    // Mock search - in production, this would call your backend API
    setResults(mockAssets);
  };

  const handleFilterChange = (
    filterType: "types" | "categories" | "tags",
    value: string
  ) => {
    setSelectedFilters((prev) => ({
      ...prev,
      [filterType]: prev[filterType].includes(value)
        ? prev[filterType].filter((v) => v !== value)
        : [...prev[filterType], value],
    }));
  };

  return (
    <div className="flex h-screen bg-background">
      {/* Filter Sidebar */}
      <FilterSidebar
        open={showFilters}
        onClose={() => setShowFilters(false)}
        filters={availableFilters}
        selectedFilters={selectedFilters}
        onFilterChange={handleFilterChange}
        onClearAll={() =>
          setSelectedFilters({ types: [], categories: [], tags: [] })
        }
      />

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="border-b border-border bg-card">
          <div className="p-6">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-lg bg-gradient-primary flex items-center justify-center">
                  <FolderOpen className="h-6 w-6 text-primary-foreground" />
                </div>
                <div>
                  <h1 className="text-2xl font-bold text-foreground">
                    Digital Asset Manager
                  </h1>
                  <p className="text-sm text-muted-foreground">
                    AI-powered hybrid search across all your assets
                  </p>
                </div>
              </div>
              <Button
                onClick={() => setShowUpload(!showUpload)}
                className="bg-gradient-primary hover:opacity-90"
              >
                <Upload className="mr-2 h-4 w-4" />
                Upload Assets
              </Button>
            </div>

            <SearchBar
              value={searchQuery}
              onChange={setSearchQuery}
              semanticWeight={semanticWeight}
              onSemanticWeightChange={setSemanticWeight}
              onSearch={handleSearch}
            />
          </div>
        </header>

        {/* Content Area */}
        <div className="flex-1 overflow-hidden">
          <Tabs defaultValue="browse" className="h-full flex flex-col">
            <div className="border-b border-border bg-card px-6">
              <TabsList>
                <TabsTrigger value="browse">Browse</TabsTrigger>
                <TabsTrigger value="upload">Upload</TabsTrigger>
              </TabsList>
            </div>

            <TabsContent value="browse" className="flex-1 overflow-auto m-0">
              <div className="p-6">
                <div className="flex items-center justify-between mb-6">
                  <div className="text-sm text-muted-foreground">
                    {results.length > 0 ? (
                      <span>
                        Found <strong>{results.length}</strong> results
                      </span>
                    ) : (
                      <span>Enter a search query to find assets</span>
                    )}
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="icon"
                      onClick={() => setShowFilters(!showFilters)}
                    >
                      <Filter className="h-4 w-4" />
                    </Button>
                    <div className="flex border border-border rounded-lg">
                      <Button
                        variant={viewMode === "grid" ? "secondary" : "ghost"}
                        size="icon"
                        onClick={() => setViewMode("grid")}
                        className="rounded-r-none"
                      >
                        <LayoutGrid className="h-4 w-4" />
                      </Button>
                      <Button
                        variant={viewMode === "list" ? "secondary" : "ghost"}
                        size="icon"
                        onClick={() => setViewMode("list")}
                        className="rounded-l-none"
                      >
                        <List className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </div>

                {results.length > 0 ? (
                  <div
                    className={
                      viewMode === "grid"
                        ? "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4"
                        : "space-y-3"
                    }
                  >
                    {results.map((asset) => (
                      <AssetCard
                        key={asset.id}
                        asset={asset}
                        onClick={() => setSelectedAsset(asset)}
                        viewMode={viewMode}
                      />
                    ))}
                  </div>
                ) : (
                  <div className="flex flex-col items-center justify-center h-96 text-center">
                    <FolderOpen className="h-16 w-16 text-muted-foreground mb-4" />
                    <h3 className="text-lg font-semibold mb-2">
                      No results yet
                    </h3>
                    <p className="text-muted-foreground max-w-md">
                      Use the search bar above to find assets using keywords or
                      semantic search. Try searching for "mango juice" or "product
                      photography"
                    </p>
                  </div>
                )}
              </div>
            </TabsContent>

            <TabsContent value="upload" className="flex-1 overflow-auto m-0">
              <div className="p-6 max-w-4xl mx-auto">
                <UploadZone
                  onUploadComplete={(files) => {
                    console.log("Uploaded files:", files);
                    setShowUpload(false);
                  }}
                />
              </div>
            </TabsContent>
          </Tabs>
        </div>
      </div>

      {/* Asset Preview Modal */}
      <AssetPreview
        asset={selectedAsset}
        open={!!selectedAsset}
        onClose={() => setSelectedAsset(null)}
      />
    </div>
  );
};

export default Index;
