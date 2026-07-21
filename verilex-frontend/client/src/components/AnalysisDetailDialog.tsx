import { useEffect, useState } from "react";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Loader2, AlertCircle, CheckCircle, ShieldCheck, FileText } from "lucide-react";
import { contractsApi, scamsApi, businessApi, documentsApi } from "@/lib/endpoints";
import { humanize, formatDate, apiErrorMessage } from "@/lib/format";

type AnalysisType = "contract" | "scam" | "business" | "document";

interface AnalysisDetailDialogProps {
  type: AnalysisType;
  id: string | null;
  onOpenChange: (open: boolean) => void;
}

const riskColor = (risk?: string | null) => {
  if (risk === "high" || risk === "critical") return "text-destructive";
  if (risk === "medium") return "text-yellow-500";
  if (risk === "low") return "text-primary";
  return "text-muted-foreground";
};

function ListSection({ title, items }: { title: string; items?: string[] | null }) {
  if (!items || items.length === 0) return null;
  return (
    <div>
      <h4 className="text-sm font-semibold text-foreground mb-2">{title}</h4>
      <ul className="space-y-1.5">
        {items.map((item, i) => (
          <li key={i} className="text-sm text-muted-foreground flex gap-2">
            <span className="text-muted-foreground">•</span>
            <span>{item}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

/** Normalize a field that the backend may return as a string, a list, or JSON-in-a-string. */
function toList(value: unknown): string[] {
  if (!value) return [];
  if (Array.isArray(value)) return value.map(String);
  if (typeof value === "string") {
    try {
      const parsed = JSON.parse(value);
      if (Array.isArray(parsed)) return parsed.map(String);
    } catch {
      // not JSON — treat as a single line
    }
    return [value];
  }
  return [];
}

export default function AnalysisDetailDialog({ type, id, onOpenChange }: AnalysisDetailDialogProps) {
  const [data, setData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!id) return;
    setData(null);
    setError("");
    setIsLoading(true);

    const fetcher =
      type === "contract"
        ? contractsApi.getById(id)
        : type === "scam"
        ? scamsApi.getById(id)
        : type === "business"
        ? businessApi.getById(id)
        : documentsApi.getById(id);

    fetcher
      .then((res) => setData(res))
      .catch((err) => setError(apiErrorMessage(err, "Could not load details.")))
      .finally(() => setIsLoading(false));
  }, [type, id]);

  const titles: Record<AnalysisType, string> = {
    contract: "Contract Analysis",
    scam: "Scam Detection Report",
    business: "Business Verification",
    document: "Document Details",
  };

  return (
    <Dialog open={!!id} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-lg max-h-[80vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>{titles[type]}</DialogTitle>
        </DialogHeader>

        {isLoading ? (
          <div className="flex justify-center py-10">
            <Loader2 className="h-6 w-6 animate-spin text-primary" />
          </div>
        ) : error ? (
          <p className="text-sm text-destructive py-4">{error}</p>
        ) : !data ? null : (
          <div className="space-y-5 pt-2">
            {type === "contract" && (
              <>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-foreground">{data.title || humanize(data.contract_type)}</p>
                    <p className="text-xs text-muted-foreground">{formatDate(data.created_at)}</p>
                  </div>
                  <div className="text-right">
                    <p className={`text-2xl font-bold ${riskColor(data.risk_level)}`}>
                      {Math.round(data.risk_score ?? 0)}
                    </p>
                    <p className={`text-xs font-medium ${riskColor(data.risk_level)}`}>
                      {humanize(data.risk_level)} risk
                    </p>
                  </div>
                </div>
                {data.summary && (
                  <div>
                    <h4 className="text-sm font-semibold text-foreground mb-1">Summary</h4>
                    <p className="text-sm text-muted-foreground">{data.summary}</p>
                  </div>
                )}
                <ListSection title="Hidden / Risky Clauses" items={toList(data.hidden_clauses)} />
                <ListSection title="Missing Clauses" items={toList(data.missing_clauses)} />
                <ListSection title="Suggestions" items={toList(data.suggestions)} />
              </>
            )}

            {type === "scam" && (
              <>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-foreground">{humanize(data.report_type)}</p>
                    <p className="text-xs text-muted-foreground">{formatDate(data.created_at)}</p>
                  </div>
                  <div className="text-right">
                    <p className={`text-2xl font-bold ${riskColor(data.risk_level)}`}>
                      {Math.round(data.overall_risk_score ?? 0)}
                    </p>
                    <p className={`text-xs font-medium ${riskColor(data.risk_level)}`}>
                      {humanize(data.risk_level)} risk
                    </p>
                  </div>
                </div>
                {data.executive_summary && (
                  <div>
                    <h4 className="text-sm font-semibold text-foreground mb-1">Summary</h4>
                    <p className="text-sm text-muted-foreground">{data.executive_summary}</p>
                  </div>
                )}
                <ListSection title="Findings" items={toList(data.findings?.phishing_indicators)} />
                <ListSection title="Suspicious URLs" items={toList(data.findings?.suspicious_urls)} />
                <ListSection title="Recommendations" items={toList(data.recommendations)} />
              </>
            )}

            {type === "business" && (
              <>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-foreground">{data.business_name}</p>
                    <p className="text-xs text-muted-foreground">{formatDate(data.created_at)}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-2xl font-bold text-primary">{Math.round(data.trust_score ?? 0)}%</p>
                    <p className="text-xs font-medium text-muted-foreground">
                      {humanize(data.verification_status)}
                    </p>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div className="rounded-lg border border-border p-3">
                    <div className="flex items-center gap-2 mb-2">
                      <ShieldCheck className="h-4 w-4 text-primary" />
                      <h4 className="text-sm font-semibold text-foreground">Domain</h4>
                    </div>
                    <p className="text-xs text-muted-foreground">
                      Registrar: {data.domain_info?.registrar || "Unknown"}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      Age: {data.domain_info?.age_days ?? "?"} days
                    </p>
                  </div>
                  <div className="rounded-lg border border-border p-3">
                    <div className="flex items-center gap-2 mb-2">
                      <CheckCircle className="h-4 w-4 text-primary" />
                      <h4 className="text-sm font-semibold text-foreground">SSL</h4>
                    </div>
                    <p className="text-xs text-muted-foreground">
                      Valid: {data.ssl_info?.is_valid ? "Yes" : "No"}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      Issuer: {data.ssl_info?.issuer || "Unknown"}
                    </p>
                  </div>
                </div>
              </>
            )}

            {type === "document" && (
              <>
                <div className="flex items-center gap-3">
                  <FileText className="h-8 w-8 text-primary flex-shrink-0" />
                  <div>
                    <p className="font-medium text-foreground">{data.filename}</p>
                    <p className="text-xs text-muted-foreground">
                      {humanize(data.document_type)} • {(data.file_type || "").toUpperCase()} •{" "}
                      {formatDate(data.created_at)}
                    </p>
                  </div>
                </div>
                <div>
                  <h4 className="text-sm font-semibold text-foreground mb-1">Extracted content</h4>
                  {data.content ? (
                    <p className="text-sm text-muted-foreground whitespace-pre-wrap max-h-64 overflow-y-auto rounded-lg border border-border p-3">
                      {data.content}
                    </p>
                  ) : (
                    <p className="text-sm text-muted-foreground flex items-center gap-2">
                      <AlertCircle className="h-4 w-4" />
                      No text could be extracted from this file (scanned/image files need OCR, not
                      supported yet).
                    </p>
                  )}
                </div>
              </>
            )}
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}