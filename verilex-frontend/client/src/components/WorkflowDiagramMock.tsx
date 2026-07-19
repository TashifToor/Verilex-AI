import { Upload, Brain, FileCheck, ArrowRight } from "lucide-react";

/**
 * Lightweight CSS-only 3-step workflow diagram used on the landing page.
 * Swap for a real illustration under client/public/assets/ if you have one.
 */
export default function WorkflowDiagramMock() {
  const steps = [
    { icon: Upload, title: "Upload", desc: "Submit a contract, document, or business to verify" },
    { icon: Brain, title: "AI Analysis", desc: "Autonomous agents cross-check clauses, records & risk signals" },
    { icon: FileCheck, title: "Get Report", desc: "Receive a clear trust score with flagged issues explained" },
  ];

  return (
    <div className="flex flex-col md:flex-row items-stretch gap-4 md:gap-2">
      {steps.map((step, i) => (
        <div key={step.title} className="flex items-center gap-2 flex-1">
          <div className="flex-1 rounded-xl border border-border bg-card p-6 text-center">
            <div className="mx-auto mb-3 h-12 w-12 rounded-full bg-primary/10 flex items-center justify-center">
              <step.icon className="h-6 w-6 text-primary" />
            </div>
            <div className="font-semibold text-foreground mb-1">{step.title}</div>
            <p className="text-sm text-muted-foreground">{step.desc}</p>
          </div>
          {i < steps.length - 1 && (
            <ArrowRight className="hidden md:block h-5 w-5 text-muted-foreground shrink-0" />
          )}
        </div>
      ))}
    </div>
  );
}
