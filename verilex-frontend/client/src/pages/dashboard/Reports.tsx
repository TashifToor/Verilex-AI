import { motion } from "framer-motion";
import DashboardLayout from "@/components/DashboardLayout";
import { Button } from "@/components/ui/button";
import { Download, Filter, BarChart3, Loader2 } from "lucide-react";
import { useEffect, useState } from "react";
import { reportsApi } from "@/lib/endpoints";
import { humanize, apiErrorMessage, formatDate } from "@/lib/format";
import { toast } from "sonner";
import AnalysisDetailDialog from "@/components/AnalysisDetailDialog";

interface ReportItem {
  id: string;
  report_type: string;
  risk_level: string | null;
  created_at: string;
  executive_summary: string | null;
  report_data?: { contract_id?: string; business_id?: string } | null;
}

/** Reports link to a specific contract/business/scam record — figure out
 * which detail-dialog type and underlying id a report row should open. */
function resolveDetailTarget(report: ReportItem): { type: "contract" | "scam" | "business"; id: string } | null {
  if (report.report_type === "contract_analysis" && report.report_data?.contract_id) {
    return { type: "contract", id: report.report_data.contract_id };
  }
  if (report.report_type === "business_verification" && report.report_data?.business_id) {
    return { type: "business", id: report.report_data.business_id };
  }
  if (report.report_type === "scam_detection") {
    return { type: "scam", id: report.id };
  }
  return null;
}

interface ReportStats {
  total_reports: number;
  high_risk_count: number;
  medium_risk_count: number;
  low_risk_count: number;
}

const FILTERS = [
  { label: "All Types", value: undefined },
  { label: "Contracts", value: "contract_analysis" },
  { label: "Scam Detection", value: "scam_detection" },
  { label: "Business", value: "business_verification" },
];

const riskBadgeClass = (risk: string | null) => {
  if (risk === "high" || risk === "critical") return "bg-destructive/10 text-destructive";
  if (risk === "medium") return "bg-yellow-100 text-yellow-700";
  if (risk === "low") return "bg-primary/10 text-primary";
  return "bg-secondary text-muted-foreground";
};

export default function Reports() {
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [stats, setStats] = useState<ReportStats | null>(null);
  const [activeFilter, setActiveFilter] = useState<string | undefined>(undefined);
  const [isLoading, setIsLoading] = useState(true);
  const [downloadingId, setDownloadingId] = useState<string | null>(null);
  const [selectedTarget, setSelectedTarget] = useState<{ type: "contract" | "scam" | "business"; id: string } | null>(null);

  const loadReports = async (reportType?: string) => {
    setIsLoading(true);
    try {
      const [reportsData, statsData] = await Promise.all([
        reportsApi.list(0, 50, reportType),
        reportsApi.getStatsOverview(),
      ]);
      setReports(reportsData.items ?? []);
      setStats(statsData);
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not load reports."));
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadReports(activeFilter);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeFilter]);

  const handleDownload = async (id: string) => {
    setDownloadingId(id);
    try {
      const data = await reportsApi.export(id, "json");
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `report-${id}.json`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      toast.error(apiErrorMessage(err, "Download failed."));
    } finally {
      setDownloadingId(null);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-8">
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.6 }}>
          <h1 className="text-4xl font-bold text-foreground mb-2">Reports</h1>
          <p className="text-muted-foreground">View and download all your analysis reports</p>
        </motion.div>

        {/* Filters */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.1 }}
          className="flex gap-4 flex-wrap"
        >
          <div className="flex items-center gap-2 text-muted-foreground text-sm mr-2">
            <Filter className="h-4 w-4" />
          </div>
          {FILTERS.map((f) => (
            <Button
              key={f.label}
              variant={activeFilter === f.value ? "default" : "outline"}
              onClick={() => setActiveFilter(f.value)}
            >
              {f.label}
            </Button>
          ))}
        </motion.div>

        {/* Reports List */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="bg-white rounded-lg border border-border overflow-hidden"
        >
          {isLoading ? (
            <div className="flex justify-center py-16">
              <Loader2 className="h-6 w-6 animate-spin text-primary" />
            </div>
          ) : reports.length === 0 ? (
            <p className="text-sm text-muted-foreground text-center py-16">
              No reports yet — run an analysis from any tool to see it here.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="border-b border-border bg-secondary/30">
                  <tr>
                    <th className="px-6 py-4 text-left text-sm font-semibold text-foreground">Summary</th>
                    <th className="px-6 py-4 text-left text-sm font-semibold text-foreground">Type</th>
                    <th className="px-6 py-4 text-left text-sm font-semibold text-foreground">Risk Level</th>
                    <th className="px-6 py-4 text-left text-sm font-semibold text-foreground">Date</th>
                    <th className="px-6 py-4 text-left text-sm font-semibold text-foreground">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {reports.map((report) => (
                    <motion.tr
                      key={report.id}
                      whileHover={{ backgroundColor: "rgba(0,0,0,0.02)" }}
                      onClick={() => {
                        const target = resolveDetailTarget(report);
                        if (target) setSelectedTarget(target);
                      }}
                      className="hover:bg-secondary/20 transition-colors cursor-pointer"
                    >
                      <td className="px-6 py-4 text-sm text-foreground font-medium">
                        {report.executive_summary ? report.executive_summary.slice(0, 50) : "—"}
                      </td>
                      <td className="px-6 py-4 text-sm text-muted-foreground">
                        {humanize(report.report_type)}
                      </td>
                      <td className="px-6 py-4 text-sm">
                        <span
                          className={`px-3 py-1 rounded-full text-xs font-medium ${riskBadgeClass(
                            report.risk_level
                          )}`}
                        >
                          {humanize(report.risk_level) || "None"}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-sm text-muted-foreground">
                        {formatDate(report.created_at)}
                      </td>
                      <td className="px-6 py-4 text-sm">
                        <Button
                          variant="outline"
                          size="sm"
                          className="gap-2"
                          disabled={downloadingId === report.id}
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDownload(report.id);
                          }}
                        >
                          {downloadingId === report.id ? (
                            <Loader2 className="h-4 w-4 animate-spin" />
                          ) : (
                            <Download className="h-4 w-4" />
                          )}
                          Download
                        </Button>
                      </td>
                    </motion.tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </motion.div>

        {/* Statistics */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="grid grid-cols-1 md:grid-cols-4 gap-6"
        >
          {[
            { label: "Total Reports", value: stats?.total_reports ?? 0, icon: BarChart3 },
            { label: "High Risk", value: stats?.high_risk_count ?? 0, color: "text-destructive" },
            { label: "Medium Risk", value: stats?.medium_risk_count ?? 0, color: "text-yellow-500" },
            { label: "Low Risk", value: stats?.low_risk_count ?? 0, color: "text-primary" },
          ].map((stat, idx) => (
            <motion.div
              key={idx}
              initial={{ opacity: 0, scale: 0.9 }}
              whileInView={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.3, delay: idx * 0.1 }}
              className="p-6 rounded-lg border border-border bg-white hover:shadow-premium transition-all"
            >
              <p className="text-sm text-muted-foreground mb-2">{stat.label}</p>
              <p className={`text-3xl font-bold ${stat.color || "text-foreground"}`}>{stat.value}</p>
            </motion.div>
          ))}
        </motion.div>
      </div>

      {selectedTarget && (
        <AnalysisDetailDialog
          type={selectedTarget.type}
          id={selectedTarget.id}
          onOpenChange={(open) => !open && setSelectedTarget(null)}
        />
      )}
    </DashboardLayout>
  );
}