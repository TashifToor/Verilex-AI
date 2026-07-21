import { motion } from "framer-motion";
import { useLocation } from "wouter";
import { useEffect, useState } from "react";
import DashboardLayout from "@/components/DashboardLayout";
import { Button } from "@/components/ui/button";
import { ArrowUpRight, AlertCircle, TrendingUp, FileText, Loader2 } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";
import { reportsApi, usersApi } from "@/lib/endpoints";
import { timeAgo, humanize, apiErrorMessage } from "@/lib/format";
import AnalysisDetailDialog from "@/components/AnalysisDetailDialog";

interface ReportStats {
  total_reports: number;
  average_risk_score: number;
  high_risk_count: number;
  medium_risk_count: number;
  low_risk_count: number;
  quota?: { plan: string; limit: number | null; used: number | null; remaining: number | null };
}

interface ReportItem {
  id: string;
  report_type: string;
  status: string;
  risk_level: string | null;
  overall_risk_score: number | null;
  executive_summary: string | null;
  created_at: string;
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

export default function Dashboard() {
  const [, setLocation] = useLocation();
  const { user } = useAuth();

  const [stats, setStats] = useState<ReportStats | null>(null);
  const [recent, setRecent] = useState<ReportItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedTarget, setSelectedTarget] = useState<{ type: "contract" | "scam" | "business"; id: string } | null>(null);

  useEffect(() => {
    let mounted = true;
    (async () => {
      try {
        const [statsData, recentData, userStatsData] = await Promise.all([
          reportsApi.getStatsOverview(),
          reportsApi.getRecent(),
          usersApi.getStatsOverview().catch(() => null),
        ]);
        if (!mounted) return;
        setStats({ ...statsData, quota: userStatsData?.quota });
        setRecent(recentData?.reports ?? []);
      } catch (err) {
        if (mounted) setError(apiErrorMessage(err, "Could not load your dashboard data."));
      } finally {
        if (mounted) setIsLoading(false);
      }
    })();
    return () => {
      mounted = false;
    };
  }, []);

  const fadeInUp = {
    initial: { opacity: 0, y: 20 },
    animate: { opacity: 1, y: 0 },
    transition: { duration: 0.6 },
  };

  const trustScore =
    stats && stats.total_reports > 0 ? Math.max(0, Math.round(100 - stats.average_risk_score)) : null;

  const riskAlerts = recent.filter((r) => r.risk_level === "high" || r.risk_level === "critical");

  return (
    <DashboardLayout>
      <div className="space-y-8">
        {/* Welcome Section */}
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.6 }}>
          <h1 className="text-4xl font-bold text-foreground mb-2">
            Hello, {user?.full_name || user?.username || "there"} 👋
          </h1>
          <p className="text-muted-foreground">Welcome back to VeriLex AI</p>
        </motion.div>

        {stats?.quota && stats.quota.plan === "free" && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex items-center justify-between p-4 rounded-lg border border-border bg-secondary/30"
          >
            <p className="text-sm text-foreground">
              <span className="font-medium">{stats.quota.used ?? 0} / {stats.quota.limit ?? 5}</span>{" "}
              free analyses used this month
            </p>
            <Button variant="outline" size="sm" onClick={() => setLocation("/dashboard/settings")}>
              Upgrade
            </Button>
          </motion.div>
        )}

        {isLoading ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="h-6 w-6 animate-spin text-primary" />
          </div>
        ) : error ? (
          <div className="p-6 rounded-lg border border-destructive/20 bg-destructive/5 text-sm text-destructive">
            {error}
          </div>
        ) : (
          <>
            {/* Overall Trust Score */}
            <motion.div
              variants={fadeInUp}
              initial="initial"
              animate="animate"
              className="grid grid-cols-1 md:grid-cols-3 gap-6"
            >
              <div className="p-8 rounded-lg border border-border bg-gradient-to-br from-primary/5 to-transparent hover:shadow-premium transition-all">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide">
                    Overall Trust Score
                  </h3>
                  <TrendingUp className="h-5 w-5 text-primary" />
                </div>
                <p className="text-5xl font-bold text-foreground">
                  {trustScore !== null ? `${trustScore}%` : "—"}
                </p>
                <p className="text-sm text-muted-foreground mt-2">
                  {trustScore !== null ? "Based on your analyzed reports" : "No analyses yet"}
                </p>
              </div>

              <div className="p-8 rounded-lg border border-border hover:shadow-premium transition-all">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide mb-4">
                  Total Analyses
                </h3>
                <p className="text-5xl font-bold text-foreground">{stats?.total_reports ?? 0}</p>
                <p className="text-sm text-muted-foreground mt-2">across all tools</p>
              </div>

              <div className="p-8 rounded-lg border border-border hover:shadow-premium transition-all">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide mb-4">
                  Risks Detected
                </h3>
                <p className="text-5xl font-bold text-destructive">{stats?.high_risk_count ?? 0}</p>
                <p className="text-sm text-muted-foreground mt-2">Requires attention</p>
              </div>
            </motion.div>

            {/* Quick Actions */}
            <motion.div
              variants={fadeInUp}
              initial="initial"
              animate="animate"
              className="bg-secondary/30 p-8 rounded-lg border border-border"
            >
              <h2 className="text-xl font-bold text-foreground mb-6">Quick Actions</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                {[
                  { icon: FileText, label: "Analyze Contract", path: "/dashboard/contracts" },
                  { icon: AlertCircle, label: "Detect Scam", path: "/dashboard/scam-detection" },
                  { icon: TrendingUp, label: "Verify Business", path: "/dashboard/business-verification" },
                  { icon: FileText, label: "Ask Legal AI", path: "/dashboard/legal-assistant" },
                ].map((action, idx) => (
                  <motion.button
                    key={idx}
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={() => setLocation(action.path)}
                    className="p-4 rounded-lg border border-border hover:border-primary/30 hover:shadow-premium transition-all text-left group"
                  >
                    <action.icon className="h-6 w-6 text-primary mb-3 group-hover:scale-110 transition-transform" />
                    <p className="font-medium text-foreground text-sm">{action.label}</p>
                  </motion.button>
                ))}
              </div>
            </motion.div>

            {/* Recent Analyses */}
            <motion.div
              variants={fadeInUp}
              initial="initial"
              animate="animate"
              className="bg-white p-8 rounded-lg border border-border"
            >
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-bold text-foreground">Recent Analyses</h2>
                <Button variant="outline" size="sm" onClick={() => setLocation("/dashboard/reports")}>
                  View All
                  <ArrowUpRight className="ml-2 h-4 w-4" />
                </Button>
              </div>

              {recent.length === 0 ? (
                <p className="text-sm text-muted-foreground">
                  No analyses yet — run a contract, scam, or business check to see results here.
                </p>
              ) : (
                <div className="space-y-4">
                  {recent.slice(0, 5).map((r) => (
                    <motion.div
                      key={r.id}
                      whileHover={{ x: 4 }}
                      onClick={() => {
                        const target = resolveDetailTarget(r);
                        if (target) setSelectedTarget(target);
                      }}
                      className="p-4 rounded-lg border border-border hover:shadow-premium transition-all cursor-pointer"
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="font-medium text-foreground">
                            {r.executive_summary ? r.executive_summary.slice(0, 60) : humanize(r.report_type)}
                          </p>
                          <p className="text-sm text-muted-foreground">{humanize(r.report_type)}</p>
                        </div>
                        <div className="text-right">
                          <p className="text-sm font-medium text-primary">{humanize(r.status)}</p>
                          <p className="text-xs text-muted-foreground">{timeAgo(r.created_at)}</p>
                        </div>
                      </div>
                    </motion.div>
                  ))}
                </div>
              )}
            </motion.div>

            {/* Risk Alerts */}
            {riskAlerts.length > 0 && (
              <motion.div
                variants={fadeInUp}
                initial="initial"
                animate="animate"
                className="bg-destructive/5 p-8 rounded-lg border border-destructive/20"
              >
                <h2 className="text-xl font-bold text-foreground mb-6 flex items-center gap-2">
                  <AlertCircle className="h-5 w-5 text-destructive" />
                  Risk Alerts
                </h2>

                <div className="space-y-3">
                  {riskAlerts.slice(0, 5).map((r) => (
                    <motion.div
                      key={r.id}
                      whileHover={{ x: 4 }}
                      onClick={() => {
                        const target = resolveDetailTarget(r);
                        if (target) setSelectedTarget(target);
                      }}
                      className="p-4 rounded-lg bg-white border border-destructive/20 hover:shadow-premium transition-all cursor-pointer"
                    >
                      <p className="text-sm text-foreground">
                        • {humanize(r.report_type)} — {r.executive_summary || "High risk detected"}
                      </p>
                    </motion.div>
                  ))}
                </div>
              </motion.div>
            )}
          </>
        )}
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