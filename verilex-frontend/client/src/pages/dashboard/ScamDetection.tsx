import { motion } from "framer-motion";
import DashboardLayout from "@/components/DashboardLayout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AlertTriangle, Shield, Search, Loader2 } from "lucide-react";
import { useEffect, useState } from "react";
import { documentsApi, scamsApi } from "@/lib/endpoints";
import { timeAgo, humanize, apiErrorMessage } from "@/lib/format";
import { toast } from "sonner";
import AnalysisDetailDialog from "@/components/AnalysisDetailDialog";
import QuickMessageCheck from "@/components/QuickMessageCheck";
import QuickUrlCheck from "@/components/QuickUrlCheck";

interface ScanResult {
  scam_probability: number;
  risk_level: string;
  phishing_indicators: string[];
  suspicious_urls: string[];
  recommendations: string[];
}

interface ScamHistoryItem {
  id: string;
  executive_summary: string | null;
  risk_level: string | null;
  created_at: string;
}

export default function ScamDetection() {
  const [url, setUrl] = useState("");
  const [isScanning, setIsScanning] = useState(false);
  const [result, setResult] = useState<ScanResult | null>(null);
  const [history, setHistory] = useState<ScamHistoryItem[]>([]);
  const [isLoadingHistory, setIsLoadingHistory] = useState(true);
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const loadHistory = async () => {
    setIsLoadingHistory(true);
    try {
      const data = await scamsApi.list(0, 10);
      setHistory(data.items ?? []);
    } catch {
      // Non-fatal — history panel just stays empty.
    } finally {
      setIsLoadingHistory(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleScan = async () => {
    if (!url) return;
    setIsScanning(true);
    setResult(null);
    try {
      // Register the URL as a document (wrapped as a small text file), then
      // run scam detection on it.
      const urlFile = new File([url], "scan-target.txt", { type: "text/plain" });
      const document = await documentsApi.upload(urlFile, "scam_check");
      const data = await scamsApi.detect(document.id);
      setResult(data);
      toast.success("Scan complete");
      await loadHistory();
    } catch (err) {
      toast.error(apiErrorMessage(err, "Scan failed. Please try again."));
    } finally {
      setIsScanning(false);
    }
  };

  const securityScore = result ? Math.max(0, Math.round(100 - result.scam_probability)) : null;

  return (
    <DashboardLayout>
      <div className="space-y-8">
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.6 }}>
          <h1 className="text-4xl font-bold text-foreground mb-2">Scam Detection</h1>
          <p className="text-muted-foreground">Identify fraudulent websites, emails, and business schemes</p>
        </motion.div>

        {/* Scan URL */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.1 }}
          className="bg-white p-8 rounded-lg border border-border"
        >
          <h2 className="text-xl font-bold text-foreground mb-4">Scan Website</h2>
          <div className="flex gap-4">
            <Input
              type="url"
              placeholder="https://example.com"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              className="flex-1"
            />
            <Button
              onClick={handleScan}
              disabled={isScanning || !url}
              className="bg-primary hover:bg-primary/90 text-primary-foreground"
            >
              {isScanning ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <>
                  <Search className="h-4 w-4 mr-2" />
                  Scan
                </>
              )}
            </Button>
          </div>
        </motion.div>

        {/* Instant scam-message check (deterministic, no upload) */}
        <QuickMessageCheck />

        {/* Instant URL-safety check (deterministic, no upload) */}
        <QuickUrlCheck />

        {/* Risk Indicators */}
        {result && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            className="grid grid-cols-1 md:grid-cols-2 gap-6"
          >
            <div className="p-6 rounded-lg border border-destructive/20 bg-destructive/5">
              <div className="flex items-center gap-3 mb-4">
                <AlertTriangle className="h-6 w-6 text-destructive" />
                <h3 className="font-semibold text-foreground">Phishing Indicators</h3>
              </div>
              {result.phishing_indicators.length === 0 ? (
                <p className="text-sm text-muted-foreground">No phishing indicators found.</p>
              ) : (
                <ul className="space-y-2 text-sm text-muted-foreground">
                  {result.phishing_indicators.map((item, i) => (
                    <li key={i}>• {item}</li>
                  ))}
                </ul>
              )}
            </div>

            <div className="p-6 rounded-lg border border-primary/20 bg-primary/5">
              <div className="flex items-center gap-3 mb-4">
                <Shield className="h-6 w-6 text-primary" />
                <h3 className="font-semibold text-foreground">Security Score</h3>
              </div>
              <p className="text-3xl font-bold text-primary mb-2">{securityScore}/100</p>
              <p className="text-sm text-muted-foreground">
                {securityScore !== null && securityScore >= 70
                  ? "This website appears legitimate"
                  : "This website shows risk signals — proceed with caution"}
              </p>
            </div>
          </motion.div>
        )}

        {/* Detection History */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="bg-white p-8 rounded-lg border border-border"
        >
          <h2 className="text-xl font-bold text-foreground mb-6">Recent Scans</h2>
          {isLoadingHistory ? (
            <div className="flex justify-center py-8">
              <Loader2 className="h-5 w-5 animate-spin text-primary" />
            </div>
          ) : history.length === 0 ? (
            <p className="text-sm text-muted-foreground">No scans yet — try scanning a URL above.</p>
          ) : (
            <div className="space-y-4">
              {history.map((scan) => (
                <motion.div
                  key={scan.id}
                  whileHover={{ x: 4 }}
                  onClick={() => setSelectedId(scan.id)}
                  className="p-4 rounded-lg border border-border hover:shadow-premium transition-all flex items-center justify-between cursor-pointer"
                >
                  <div>
                    <p className="font-medium text-foreground">
                      {scan.executive_summary || "Scam scan"}
                    </p>
                    <p className="text-sm text-muted-foreground">{timeAgo(scan.created_at)}</p>
                  </div>
                  <span
                    className={`text-sm font-medium ${
                      scan.risk_level === "high" ? "text-destructive" : "text-yellow-500"
                    }`}
                  >
                    {humanize(scan.risk_level)} Risk
                  </span>
                </motion.div>
              ))}
            </div>
          )}
        </motion.div>
      </div>

      <AnalysisDetailDialog
        type="scam"
        id={selectedId}
        onOpenChange={(open) => !open && setSelectedId(null)}
      />
    </DashboardLayout>
  );
}