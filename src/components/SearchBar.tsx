import { Search, SlidersHorizontal } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Slider } from "@/components/ui/slider";
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover";
import { Label } from "@/components/ui/label";

interface SearchBarProps {
  value: string;
  onChange: (value: string) => void;
  semanticWeight: number;
  onSemanticWeightChange: (value: number) => void;
  onSearch: () => void;
}

export const SearchBar = ({
  value,
  onChange,
  semanticWeight,
  onSemanticWeightChange,
  onSearch,
}: SearchBarProps) => {
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") {
      onSearch();
    }
  };

  return (
    <div className="flex gap-3 w-full">
      <div className="relative flex-1">
        <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
        <Input
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Search assets by name, tags, description..."
          className="pl-12 h-12 text-base bg-card border-border shadow-soft"
        />
      </div>
      
      <Popover>
        <PopoverTrigger asChild>
          <Button
            variant="outline"
            size="icon"
            className="h-12 w-12 border-border shadow-soft"
          >
            <SlidersHorizontal className="h-5 w-5" />
          </Button>
        </PopoverTrigger>
        <PopoverContent className="w-80" align="end">
          <div className="space-y-4">
            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <Label>Search Mode</Label>
                <span className="text-sm text-muted-foreground">
                  {semanticWeight === 0 ? "Exact Match" : 
                   semanticWeight === 1 ? "Semantic" : 
                   "Hybrid"}
                </span>
              </div>
              <Slider
                value={[semanticWeight]}
                onValueChange={(val) => onSemanticWeightChange(val[0])}
                min={0}
                max={1}
                step={0.1}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-muted-foreground">
                <span>Exact</span>
                <span>Balanced</span>
                <span>Semantic</span>
              </div>
            </div>
            <p className="text-sm text-muted-foreground">
              Adjust the search mode: Exact match finds precise keywords, while 
              semantic search understands meaning and context.
            </p>
          </div>
        </PopoverContent>
      </Popover>

      <Button
        onClick={onSearch}
        className="h-12 px-6 bg-gradient-primary hover:opacity-90 transition-opacity shadow-soft"
      >
        Search
      </Button>
    </div>
  );
};
