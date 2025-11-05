import { Filter, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Label } from "@/components/ui/label";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";

interface FilterSidebarProps {
  open: boolean;
  onClose: () => void;
  filters: {
    types: string[];
    categories: string[];
    tags: string[];
  };
  selectedFilters: {
    types: string[];
    categories: string[];
    tags: string[];
  };
  onFilterChange: (
    filterType: "types" | "categories" | "tags",
    value: string
  ) => void;
  onClearAll: () => void;
}

export const FilterSidebar = ({
  open,
  onClose,
  filters,
  selectedFilters,
  onFilterChange,
  onClearAll,
}: FilterSidebarProps) => {
  if (!open) return null;

  const hasActiveFilters =
    selectedFilters.types.length > 0 ||
    selectedFilters.categories.length > 0 ||
    selectedFilters.tags.length > 0;

  return (
    <div className="w-80 border-r border-border bg-card h-full flex flex-col">
      <div className="p-4 border-b border-border flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Filter className="h-5 w-5 text-primary" />
          <h2 className="font-semibold">Filters</h2>
        </div>
        <div className="flex gap-2">
          {hasActiveFilters && (
            <Button
              variant="ghost"
              size="sm"
              onClick={onClearAll}
              className="text-xs"
            >
              Clear all
            </Button>
          )}
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="h-4 w-4" />
          </Button>
        </div>
      </div>

      <ScrollArea className="flex-1">
        <div className="p-4 space-y-6">
          {/* Asset Types */}
          <div className="space-y-3">
            <h3 className="font-semibold text-sm">Asset Type</h3>
            <div className="space-y-2">
              {filters.types.map((type) => (
                <div key={type} className="flex items-center space-x-2">
                  <Checkbox
                    id={`type-${type}`}
                    checked={selectedFilters.types.includes(type)}
                    onCheckedChange={() => onFilterChange("types", type)}
                  />
                  <Label
                    htmlFor={`type-${type}`}
                    className="text-sm font-normal cursor-pointer capitalize"
                  >
                    {type}
                  </Label>
                </div>
              ))}
            </div>
          </div>

          <Separator />

          {/* Categories */}
          <div className="space-y-3">
            <h3 className="font-semibold text-sm">Category</h3>
            <div className="space-y-2">
              {filters.categories.map((category) => (
                <div key={category} className="flex items-center space-x-2">
                  <Checkbox
                    id={`category-${category}`}
                    checked={selectedFilters.categories.includes(category)}
                    onCheckedChange={() =>
                      onFilterChange("categories", category)
                    }
                  />
                  <Label
                    htmlFor={`category-${category}`}
                    className="text-sm font-normal cursor-pointer"
                  >
                    {category}
                  </Label>
                </div>
              ))}
            </div>
          </div>

          <Separator />

          {/* Popular Tags */}
          <div className="space-y-3">
            <h3 className="font-semibold text-sm">Popular Tags</h3>
            <div className="space-y-2">
              {filters.tags.slice(0, 10).map((tag) => (
                <div key={tag} className="flex items-center space-x-2">
                  <Checkbox
                    id={`tag-${tag}`}
                    checked={selectedFilters.tags.includes(tag)}
                    onCheckedChange={() => onFilterChange("tags", tag)}
                  />
                  <Label
                    htmlFor={`tag-${tag}`}
                    className="text-sm font-normal cursor-pointer"
                  >
                    {tag}
                  </Label>
                </div>
              ))}
            </div>
          </div>
        </div>
      </ScrollArea>
    </div>
  );
};
