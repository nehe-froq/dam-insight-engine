import { FileText, Image as ImageIcon, Video, File } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export interface Asset {
  id: string;
  title: string;
  description: string;
  tags: string[];
  type: "pdf" | "image" | "video" | "other";
  thumbnail?: string;
  score?: number;
  file_path?: string;
  category?: string;
}

interface AssetCardProps {
  asset: Asset;
  onClick: () => void;
  viewMode: "grid" | "list";
}

const getIconForType = (type: Asset["type"]) => {
  switch (type) {
    case "pdf":
      return <FileText className="h-12 w-12 text-primary" />;
    case "image":
      return <ImageIcon className="h-12 w-12 text-accent" />;
    case "video":
      return <Video className="h-12 w-12 text-primary" />;
    default:
      return <File className="h-12 w-12 text-muted-foreground" />;
  }
};

export const AssetCard = ({ asset, onClick, viewMode }: AssetCardProps) => {
  if (viewMode === "list") {
    return (
      <Card
        onClick={onClick}
        className="p-4 hover:shadow-medium transition-all cursor-pointer bg-card border-border"
      >
        <div className="flex gap-4 items-start">
          <div className="flex-shrink-0 w-20 h-20 bg-secondary rounded-lg flex items-center justify-center">
            {asset.thumbnail ? (
              <img
                src={asset.thumbnail}
                alt={asset.title}
                className="w-full h-full object-cover rounded-lg"
              />
            ) : (
              getIconForType(asset.type)
            )}
          </div>
          
          <div className="flex-1 min-w-0">
            <div className="flex items-start justify-between gap-4">
              <div className="flex-1">
                <h3 className="font-semibold text-foreground truncate">
                  {asset.title}
                </h3>
                <p className="text-sm text-muted-foreground line-clamp-2 mt-1">
                  {asset.description}
                </p>
              </div>
              {asset.score && (
                <Badge variant="secondary" className="shrink-0">
                  {(asset.score * 100).toFixed(0)}% match
                </Badge>
              )}
            </div>
            
            <div className="flex flex-wrap gap-2 mt-3">
              {asset.tags.slice(0, 4).map((tag, idx) => (
                <Badge key={idx} variant="outline" className="text-xs">
                  {tag}
                </Badge>
              ))}
              {asset.tags.length > 4 && (
                <Badge variant="outline" className="text-xs">
                  +{asset.tags.length - 4}
                </Badge>
              )}
            </div>
          </div>
        </div>
      </Card>
    );
  }

  return (
    <Card
      onClick={onClick}
      className="group overflow-hidden hover:shadow-medium transition-all cursor-pointer bg-card border-border"
    >
      <div className="aspect-video bg-secondary flex items-center justify-center relative overflow-hidden">
        {asset.thumbnail ? (
          <img
            src={asset.thumbnail}
            alt={asset.title}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
          />
        ) : (
          getIconForType(asset.type)
        )}
        {asset.score && (
          <Badge className="absolute top-2 right-2 bg-card/90 backdrop-blur-sm">
            {(asset.score * 100).toFixed(0)}%
          </Badge>
        )}
      </div>
      
      <div className="p-4">
        <h3 className="font-semibold text-foreground truncate mb-1">
          {asset.title}
        </h3>
        <p className="text-sm text-muted-foreground line-clamp-2 mb-3">
          {asset.description}
        </p>
        
        <div className="flex flex-wrap gap-1.5">
          {asset.tags.slice(0, 3).map((tag, idx) => (
            <Badge key={idx} variant="outline" className="text-xs">
              {tag}
            </Badge>
          ))}
          {asset.tags.length > 3 && (
            <Badge variant="outline" className="text-xs">
              +{asset.tags.length - 3}
            </Badge>
          )}
        </div>
      </div>
    </Card>
  );
};
