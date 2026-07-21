import { motion } from "framer-motion";
import DashboardLayout from "@/components/DashboardLayout";
import { Button } from "@/components/ui/button";
import { Upload, AlertCircle, CheckCircle, Loader2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { documentsApi, contractsApi } from "@/lib/endpoints";
import { timeAgo, humanize, apiErrorMessage } from "@/lib/format";
import { toast } from "sonner";
import AnalysisDetailDialog from "@/components/AnalysisDetailDialog";

interface ContractItem {
  id: string;
  title: string | null;
  contract_type: string | null;
  risk_level: string;
  created_at: string;
}

export default function ContractIntelligence() {
  const [isDragging, setIsDragging] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [contracts, setContracts] = useState<ContractItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const loadContracts = async () => {
    setIsLoading(true);
    try {
      const data = await contractsApi.list(0, 10);
      setContracts(data.items ?? []);
    } catch (err) {
      setError(apiErrorMessage(err, "Could not load your contract analyses."));
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadContracts();
  }, []);

  const handleFile = async (file: File) => {
    setIsAnalyzing(true);
    try {
      // Step 1: register the document with the backend.
      const document = await documentsApi.upload(file, "contract");
      // Step 2: run contract analysis on that document.
      await contractsApi.analyze({ document_id: document.id });
      toast.success("Contract analyzed successfully");
      await loadContracts();
    } catch (err) {
      toast.error(apiErrorMessage(err, "Contract analysis failed."));
    } finally {
      setIsAnalyzing(false);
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
          <h1 className="text-4xl font-bold text-foreground mb-2">Contract Intelligence</h1>
          <p className="text-muted-foreground">Upload and analyze contracts for risks and hidden clauses</p>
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
          onClick={() => !isAnalyzing && fileInputRef.current?.click()}
          className={`p-12 rounded-lg border-2 border-dashed transition-all text-center cursor-pointer ${
            isDragging
              ? "border-primary bg-primary/5"
              : "border-border hover:border-primary hover:bg-secondary/50"
          }`}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.docx,.txt"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) handleFile(file);
              e.target.value = "";
            }}
          />
          {isAnalyzing ? (
            <>
              <Loader2 className="h-12 w-12 text-primary mx-auto mb-4 animate-spin" />
              <h3 className="text-lg font-semibold text-foreground mb-2">Analyzing...</h3>
              <p className="text-muted-foreground">This usually takes a few seconds</p>
            </>
          ) : (
            <>
              <Upload className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-foreground mb-2">Upload Contract</h3>
              <p className="text-muted-foreground mb-4">Drag and drop your PDF, DOCX, or TXT file here</p>
              <Button className="bg-primary hover:bg-primary/90 text-primary-foreground">
                Choose File
              </Button>
            </>
          )}
        </motion.div>

        {/* Recent Analyses */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="bg-white p-8 rounded-lg border border-border"
        >
          <h2 className="text-xl font-bold text-foreground mb-6">Recent Contract Analyses</h2>

          {isLoading ? (
            <div className="flex justify-center py-8">
              <Loader2 className="h-5 w-5 animate-spin text-primary" />
            </div>
          ) : error ? (
            <p className="text-sm text-destructive">{error}</p>
          ) : contracts.length === 0 ? (
            <p className="text-sm text-muted-foreground">No contracts analyzed yet. Upload one above to get started.</p>
          ) : (
            <div className="space-y-4">
              {contracts.map((analysis) => (
                <motion.div
                  key={analysis.id}
                  whileHover={{ x: 4 }}
                  onClick={() => setSelectedId(analysis.id)}
                  className="p-4 rounded-lg border border-border hover:shadow-premium transition-all flex items-center justify-between cursor-pointer"
                >
                  <div>
                    <p className="font-medium text-foreground">
                      {analysis.title || humanize(analysis.contract_type)}
                    </p>
                    <p className="text-sm text-muted-foreground">{timeAgo(analysis.created_at)}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    {analysis.risk_level === "high" && (
                      <>
                        <AlertCircle className="h-5 w-5 text-destructive" />
                        <span className="text-sm font-medium text-destructive">High</span>
                      </>
                    )}
                    {analysis.risk_level === "low" && (
                      <>
                        <CheckCircle className="h-5 w-5 text-primary" />
                        <span className="text-sm font-medium text-primary">Low</span>
                      </>
                    )}
                    {analysis.risk_level === "medium" && (
                      <>
                        <AlertCircle className="h-5 w-5 text-yellow-500" />
                        <span className="text-sm font-medium text-yellow-500">Medium</span>
                      </>
                    )}
                  </div>
                </motion.div>
              ))}
            </div>
          )}
        </motion.div>
      </div>

      <AnalysisDetailDialog
        type="contract"
        id={selectedId}
        onOpenChange={(open) => !open && setSelectedId(null)}
      />
    </DashboardLayout>
  );
}