import { motion } from "framer-motion";
import DashboardLayout from "@/components/DashboardLayout";
import { Button } from "@/components/ui/button";
import { Upload, FileText, Eye, Loader2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { documentsApi } from "@/lib/endpoints";
import { timeAgo, humanize, apiErrorMessage } from "@/lib/format";
import { toast } from "sonner";
import AnalysisDetailDialog from "@/components/AnalysisDetailDialog";
import QuickEntityExtract from "@/components/QuickEntityExtract";

interface DocItem {
  id: string;
  filename: string;
  document_type: string | null;
  file_type: string | null;
  created_at: string;
}

export default function DocumentIntelligence() {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [docs, setDocs] = useState<DocItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const loadDocs = async () => {
    setIsLoading(true);
    try {
      const data = await documentsApi.list(0, 10);
      setDocs(data.items ?? []);
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not load your documents."));
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadDocs();
  }, []);

  const handleFile = async (file: File) => {
    setIsUploading(true);
    try {
      await documentsApi.upload(file, "general");
      toast.success("Document uploaded");
      await loadDocs();
    } catch (err) {
      toast.error(apiErrorMessage(err, "Upload failed."));
    } finally {
      setIsUploading(false);
    }
  };

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) handleFile(file);
  };

  return (
    <DashboardLayout>
      <div className="space-y-8">
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.6 }}>
          <h1 className="text-4xl font-bold text-foreground mb-2">Document Intelligence</h1>
          <p className="text-muted-foreground">Extract and analyze content from any document</p>
        </motion.div>

        {/* Upload Area */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.1 }}
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={onDrop}
          onClick={() => !isUploading && fileInputRef.current?.click()}
          className={`p-12 rounded-lg border-2 border-dashed transition-all text-center cursor-pointer ${
            isDragging
              ? "border-primary bg-primary/5"
              : "border-border hover:border-primary hover:bg-secondary/50"
          }`}
        >
          <input
            ref={fileInputRef}
            type="file"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) handleFile(file);
              e.target.value = "";
            }}
          />
          {isUploading ? (
            <>
              <Loader2 className="h-12 w-12 text-primary mx-auto mb-4 animate-spin" />
              <h3 className="text-lg font-semibold text-foreground mb-2">Uploading...</h3>
            </>
          ) : (
            <>
              <FileText className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-foreground mb-2">Upload Document</h3>
              <p className="text-muted-foreground mb-4">Drag and drop any document (PDF, DOCX, images, etc.)</p>
              <Button className="bg-primary hover:bg-primary/90 text-primary-foreground">
                Choose File
              </Button>
            </>
          )}
        </motion.div>

        {/* Instant entity extraction from pasted text */}
        <QuickEntityExtract />

        {/* Recent Documents */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="bg-white p-8 rounded-lg border border-border"
        >
          <h2 className="text-xl font-bold text-foreground mb-6">Recent Documents</h2>
          {isLoading ? (
            <div className="flex justify-center py-8">
              <Loader2 className="h-5 w-5 animate-spin text-primary" />
            </div>
          ) : docs.length === 0 ? (
            <p className="text-sm text-muted-foreground">No documents yet — upload one above to get started.</p>
          ) : (
            <div className="space-y-4">
              {docs.map((doc) => (
                <motion.div
                  key={doc.id}
                  whileHover={{ x: 4 }}
                  className="p-4 rounded-lg border border-border hover:shadow-premium transition-all flex items-center justify-between"
                >
                  <div className="flex items-center gap-4">
                    <FileText className="h-8 w-8 text-primary" />
                    <div>
                      <p className="font-medium text-foreground">{doc.filename}</p>
                      <p className="text-sm text-muted-foreground">
                        {humanize(doc.document_type)} • {(doc.file_type || "").toUpperCase()}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <span className="text-sm text-muted-foreground">{timeAgo(doc.created_at)}</span>
                    <Button variant="outline" size="sm" onClick={() => setSelectedId(doc.id)}>
                      <Eye className="h-4 w-4" />
                    </Button>
                  </div>
                </motion.div>
              ))}
            </div>
          )}
        </motion.div>

        {/* Supported Formats */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="bg-secondary/30 p-8 rounded-lg border border-border"
        >
          <h2 className="text-xl font-bold text-foreground mb-4">Supported Formats</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {["PDF", "DOCX", "TXT", "JPG", "PNG", "GIF", "TIFF", "BMP"].map((format) => (
              <div key={format} className="p-4 rounded-lg bg-white border border-border text-center">
                <p className="font-medium text-foreground">.{format.toLowerCase()}</p>
              </div>
            ))}
          </div>
        </motion.div>
      </div>

      <AnalysisDetailDialog
        type="document"
        id={selectedId}
        onOpenChange={(open) => !open && setSelectedId(null)}
      />
    </DashboardLayout>
  );
}