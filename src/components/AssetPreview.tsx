import { X, Download, Edit, Tag as TagIcon } from "lucide-react";
import { Dialog, DialogContent } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Asset } from "./AssetCard";
import { ScrollArea } from "@/components/ui/scroll-area";

interface AssetPreviewProps {
  asset: Asset | null;
  open: boolean;
  onClose: () => void;
}

export const AssetPreview = ({ asset, open, onClose }: AssetPreviewProps) => {
  if (!asset) return null;

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="max-w-5xl max-h-[90vh] p-0 gap-0">
        <div className="flex flex-col h-full">
          {/* Header */}
          <div className="flex items-start justify-between p-6 border-b border-border">
            <div className="flex-1 min-w-0 pr-4">
              <h2 className="text-2xl font-bold text-foreground mb-2 truncate">
                {asset.title}
              </h2>
              <p className="text-muted-foreground">{asset.description}</p>
            </div>
            <div className="flex gap-2">
              <Button variant="outline" size="icon">
                <Edit className="h-4 w-4" />
              </Button>
              <Button variant="outline" size="icon">
                <Download className="h-4 w-4" />
              </Button>
              <Button variant="ghost" size="icon" onClick={onClose}>
                <X className="h-4 w-4" />
              </Button>
            </div>
          </div>

          {/* Preview Area */}
          <div className="flex-1 overflow-hidden">
            <ScrollArea className="h-full">
              <div className="p-6">
                <div className="bg-secondary rounded-lg aspect-video flex items-center justify-center mb-6">
                  {asset.type === "pdf" && (
                    <div className="w-full h-full min-h-[600px] bg-background rounded-lg flex items-center justify-center text-muted-foreground">
                      PDF Preview (Integration with backend required)
                    </div>
                  )}
                  {asset.type === "image" && asset.thumbnail && (
                    <img
                      src={asset.thumbnail}
                      alt={asset.title}
                      className="max-w-full max-h-full object-contain"
                    />
                  )}
                  {asset.type === "video" && (
                    <div className="text-muted-foreground">
                      Video Preview (Integration with backend required)
                    </div>
                  )}
                </div>

                {/* Metadata */}
                <div className="space-y-4">
                  <div>
                    <div className="flex items-center gap-2 mb-3">
                      <TagIcon className="h-4 w-4 text-muted-foreground" />
                      <span className="font-semibold text-sm">Tags</span>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {asset.tags.map((tag, idx) => (
                        <Badge key={idx} variant="secondary">
                          {tag}
                        </Badge>
                      ))}
                    </div>
                  </div>

                  {asset.category && (
                    <div>
                      <span className="font-semibold text-sm block mb-2">
                        Category
                      </span>
                      <Badge>{asset.category}</Badge>
                    </div>
                  )}

                  {asset.score && (
                    <div>
                      <span className="font-semibold text-sm block mb-2">
                        Relevance Score
                      </span>
                      <div className="flex items-center gap-3">
                        <div className="flex-1 h-2 bg-secondary rounded-full overflow-hidden">
                          <div
                            className="h-full bg-gradient-primary transition-all"
                            style={{ width: `${asset.score * 100}%` }}
                          />
                        </div>
                        <span className="text-sm font-medium">
                          {(asset.score * 100).toFixed(0)}%
                        </span>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </ScrollArea>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};
