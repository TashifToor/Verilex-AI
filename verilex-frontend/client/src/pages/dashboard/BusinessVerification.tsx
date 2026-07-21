import { motion } from "framer-motion";
import DashboardLayout from "@/components/DashboardLayout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { CheckCircle, AlertCircle, Search, Loader2 } from "lucide-react";
import { useEffect, useState } from "react";
import { businessApi } from "@/lib/endpoints";
import { humanize, apiErrorMessage } from "@/lib/format";
import { toast } from "sonner";
import AnalysisDetailDialog from "@/components/AnalysisDetailDialog";

interface VerificationResult {
  business_name: string;
  trust_score: number;
  risk_level: string;
  verification_status: string;
  domain_info: {
    domain?: string;
    registrar?: string;
    registration_date?: string;
    age_days?: number;
    is_valid?: boolean;
  };
  ssl_info: {
    is_valid?: boolean;
    issuer?: string;
    valid_until?: string;
  };
}

interface BusinessItem {
  id: string;
  business_name: string;
  trust_score: number;
  verification_status: string;
}

export default function BusinessVerification() {
  const [businessName, setBusinessName] = useState("");
  const [websiteUrl, setWebsiteUrl] = useState("");
  const [isVerifying, setIsVerifying] = useState(false);
  const [result, setResult] = useState<VerificationResult | null>(null);
  const [history, setHistory] = useState<BusinessItem[]>([]);
  const [isLoadingHistory, setIsLoadingHistory] = useState(true);
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const loadHistory = async () => {
    setIsLoadingHistory(true);
    try {
      const data = await businessApi.list(0, 10);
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

  const handleVerify = async () => {
    if (!businessName) return;
    setIsVerifying(true);
    setResult(null);
    try {
      const data = await businessApi.verify({
        business_name: businessName,
        website_url: websiteUrl || undefined,
      });
      setResult(data);
      toast.success("Verification complete");
      await loadHistory();
    } catch (err) {
      toast.error(apiErrorMessage(err, "Verification failed. Please try again."));
    } finally {
      setIsVerifying(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-8">
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.6 }}>
          <h1 className="text-4xl font-bold text-foreground mb-2">Business Verification</h1>
          <p className="text-muted-foreground">Verify business legitimacy and trust scores</p>
        </motion.div>

        {/* Search Business */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.1 }}
          className="bg-white p-8 rounded-lg border border-border space-y-4"
        >
          <h2 className="text-xl font-bold text-foreground mb-2">Search Business</h2>
          <div className="flex gap-4">
            <Input
              type="text"
              placeholder="Enter business name"
              value={businessName}
              onChange={(e) => setBusinessName(e.target.value)}
              className="flex-1"
            />
            <Input
              type="text"
              placeholder="Website URL (optional)"
              value={websiteUrl}
              onChange={(e) => setWebsiteUrl(e.target.value)}
              className="flex-1"
            />
            <Button
              onClick={handleVerify}
              disabled={isVerifying || !businessName}
              className="bg-primary hover:bg-primary/90 text-primary-foreground"
            >
              {isVerifying ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <>
                  <Search className="h-4 w-4 mr-2" />
                  Verify
                </>
              )}
            </Button>
          </div>
        </motion.div>

        {/* Verification Results */}
        {result && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            className="grid grid-cols-1 md:grid-cols-3 gap-6"
          >
            <div className="p-6 rounded-lg border border-primary/20 bg-primary/5">
              <div className="flex items-center gap-2 mb-4">
                <CheckCircle className="h-6 w-6 text-primary" />
                <h3 className="font-semibold text-foreground">Trust Score</h3>
              </div>
              <p className="text-4xl font-bold text-primary">{Math.round(result.trust_score)}%</p>
              <p className="text-sm text-muted-foreground mt-2">{humanize(result.verification_status)}</p>
            </div>

            <div className="p-6 rounded-lg border border-border">
              <h3 className="font-semibold text-foreground mb-4">Domain Info</h3>
              <p className="text-sm text-muted-foreground">
                Registrar: {result.domain_info?.registrar || "Unknown"}
              </p>
              <p className="text-sm text-muted-foreground">
                Registered: {result.domain_info?.registration_date || "Unknown"}
              </p>
              <p className="text-sm text-muted-foreground">
                Domain age: {result.domain_info?.age_days ?? "?"} days
              </p>
            </div>

            <div className="p-6 rounded-lg border border-border">
              <h3 className="font-semibold text-foreground mb-4">SSL Certificate</h3>
              <p className="text-sm text-muted-foreground">
                Valid: {result.ssl_info?.is_valid ? "Yes" : "No"}
              </p>
              <p className="text-sm text-muted-foreground">Issuer: {result.ssl_info?.issuer || "Unknown"}</p>
              <p className="text-sm text-muted-foreground">
                Expires: {result.ssl_info?.valid_until || "Unknown"}
              </p>
            </div>
          </motion.div>
        )}

        {/* Verification History */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="bg-white p-8 rounded-lg border border-border"
        >
          <h2 className="text-xl font-bold text-foreground mb-6">Recent Verifications</h2>
          {isLoadingHistory ? (
            <div className="flex justify-center py-8">
              <Loader2 className="h-5 w-5 animate-spin text-primary" />
            </div>
          ) : history.length === 0 ? (
            <p className="text-sm text-muted-foreground">
              No verifications yet — search a business above to get started.
            </p>
          ) : (
            <div className="space-y-4">
              {history.map((business) => (
                <motion.div
                  key={business.id}
                  whileHover={{ x: 4 }}
                  onClick={() => setSelectedId(business.id)}
                  className="p-4 rounded-lg border border-border hover:shadow-premium transition-all flex items-center justify-between cursor-pointer"
                >
                  <div>
                    <p className="font-medium text-foreground">{business.business_name}</p>
                    <p className="text-sm text-muted-foreground">
                      Trust Score: {Math.round(business.trust_score)}%
                    </p>
                  </div>
                  <span
                    className={`text-sm font-medium ${
                      business.trust_score >= 80 ? "text-primary" : "text-yellow-500"
                    }`}
                  >
                    {humanize(business.verification_status)}
                  </span>
                </motion.div>
              ))}
            </div>
          )}
        </motion.div>
      </div>

      <AnalysisDetailDialog
        type="business"
        id={selectedId}
        onOpenChange={(open) => !open && setSelectedId(null)}
      />
    </DashboardLayout>
  );
}