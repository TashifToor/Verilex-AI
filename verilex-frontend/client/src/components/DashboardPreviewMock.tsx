import { Shield, FileText, AlertTriangle, TrendingUp } from "lucide-react";

/**
 * Lightweight CSS-only mockup of the product dashboard, used on the
 * landing page hero. Swap this out for a real product screenshot
 * (place it under client/public/assets/ and use an <img> tag) once
 * you have one — this keeps the hero functional in the meantime.
 */
export default function DashboardPreviewMock() {
  const stats = [
    { label: "Contracts Verified", value: "1,284", icon: FileText, color: "text-primary" },
    { label: "Scams Flagged", value: "37", icon: AlertTriangle, color: "text-destructive" },
    { label: "Trust Score", value: "94%", icon: Shield, color: "text-emerald-600" },
  ];

  return (
    <div className="bg-card w-full h-full p-4 sm:p-6">
      <div className="flex items-center gap-1.5 mb-4">
        <span className="h-2.5 w-2.5 rounded-full bg-red-400" />
        <span className="h-2.5 w-2.5 rounded-full bg-yellow-400" />
        <span className="h-2.5 w-2.5 rounded-full bg-green-400" />
      </div>

      <div className="grid grid-cols-3 gap-3 mb-4">
        {stats.map((s) => (
          <div key={s.label} className="rounded-lg border border-border bg-background p-3">
            <s.icon className={`h-4 w-4 mb-2 ${s.color}`} />
            <div className="text-lg font-bold text-foreground">{s.value}</div>
            <div className="text-[10px] text-muted-foreground leading-tight">{s.label}</div>
          </div>
        ))}
      </div>

      <div className="rounded-lg border border-border bg-background p-4">
        <div className="flex items-center justify-between mb-3">
          <span className="text-sm font-semibold text-foreground">Recent Analyses</span>
          <TrendingUp className="h-4 w-4 text-primary" />
        </div>
        <div className="space-y-2">
          {["Vendor Agreement.pdf", "NDA - Acme Corp", "Employment Contract"].map((name, i) => (
            <div key={name} className="flex items-center justify-between text-xs">
              <span className="text-muted-foreground truncate">{name}</span>
              <span
                className={`px-2 py-0.5 rounded-full text-[10px] font-medium ${
                  i === 1
                    ? "bg-emerald-100 text-emerald-700"
                    : "bg-blue-100 text-blue-700"
                }`}
              >
                {i === 1 ? "Verified" : "Analyzing"}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
