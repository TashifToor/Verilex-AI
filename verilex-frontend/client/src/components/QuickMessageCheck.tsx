import { useState } from "react";
import { motion } from "framer-motion";
import { Loader2, MessageSquareWarning, ShieldCheck } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { apiErrorMessage } from "@/lib/format";
import {
  MAX_TEXT_LENGTH,
  clampScore,
  highlightSegments,
  quickChecksApi,
  riskPresentation,
  type MessageCheckResult,
  type RiskTone,
} from "@/lib/quickChecks";

/**
 * Instant scam-message check panel.
 *
 * Pastes a suspicious SMS / WhatsApp / email text and runs the
 * deterministic POST /quick-checks/message endpoint — no LLM call,
 * no document upload, no quota spend. Findings come back with
 * character spans, so the evidence is highlighted in place in the
 * original message instead of being described abstractly.
 */

const TONE_CLASSES: Record<RiskTone, string> = {
  safe: "border-emerald-500/30 bg-emerald-500/5 text-emerald-600",
  caution: "border-yellow-500/30 bg-yellow-500/5 text-yellow-600",
  danger: "border-destructive/30 bg-destructive/5 text-destructive",
  neutral: "border-border bg-muted/40 text-muted-foreground",
};

const SEVERITY_CLASSES: Record<string, string> = {
  high: "text-destructive",
  medium: "text-yellow-600",
  low: "text-muted-foreground",
};

export default function QuickMessageCheck() {
  const [text, setText] = useState("");
  const [checkedText, setCheckedText] = useState("");
  const [isChecking, setIsChecking] = useState(false);
  const [result, setResult] = useState<MessageCheckResult | null>(null);

  const trimmed = text.trim();
  const presentation = result ? riskPresentation(result.level) : null;
  const segments =
    result && checkedText
      ? highlightSegments(checkedText, result.findings)
      : [];

  const handleCheck = async () => {
    if (!trimmed || isChecking) return;
    setIsChecking(true);
    setResult(null);
    try {
      const data = await quickChecksApi.checkMessage(trimmed);
      setCheckedText(trimmed);
      setResult(data);
      toast.success("Message check complete");
    } catch (err) {
      toast.error(
        apiErrorMessage(err, "Message check failed. Please try again."),
      );
    } finally {
      setIsChecking(false);
    }
  };

  const handleClear = () => {
    setText("");
    setCheckedText("");
    setResult(null);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, delay: 0.15 }}
      className="bg-white p-8 rounded-lg border border-border"
    >
      <div className="flex items-center gap-3 mb-2">
        <MessageSquareWarning className="h-6 w-6 text-primary" />
        <h2 className="text-xl font-bold text-foreground">
          Check a Suspicious Message
        </h2>
      </div>
      <p className="text-sm text-muted-foreground mb-4">
        Paste an SMS, WhatsApp or email message for an instant check. This
        runs locally against known scam patterns — no AI analysis, no
        document upload.
      </p>

      <Textarea
        placeholder="Paste the suspicious message here…"
        value={text}
        maxLength={MAX_TEXT_LENGTH}
        onChange={(e) => setText(e.target.value)}
        className="min-h-28"
        aria-label="Suspicious message text"
      />
      <div className="flex items-center justify-between mt-3">
        <span className="text-xs text-muted-foreground">
          {text.length.toLocaleString()} / {MAX_TEXT_LENGTH.toLocaleString()}{" "}
          characters
        </span>
        <div className="flex gap-2">
          {(text || result) && (
            <Button variant="outline" onClick={handleClear} disabled={isChecking}>
              Clear
            </Button>
          )}
          <Button
            onClick={handleCheck}
            disabled={isChecking || !trimmed}
            className="bg-primary hover:bg-primary/90 text-primary-foreground"
          >
            {isChecking ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <>
                <ShieldCheck className="h-4 w-4 mr-2" />
                Check Message
              </>
            )}
          </Button>
        </div>
      </div>

      {result && presentation && (
        <div className="mt-6 space-y-4">
          <div
            className={`p-4 rounded-lg border ${TONE_CLASSES[presentation.tone]}`}
          >
            <p className="font-semibold">
              {presentation.label} — risk score {clampScore(result.score)}/100
            </p>
            <p className="text-sm mt-1">{presentation.description}</p>
          </div>

          {segments.length > 0 && (
            <div className="p-4 rounded-lg border border-border bg-muted/30">
              <p className="text-xs font-medium text-muted-foreground mb-2">
                Evidence highlighted in your message
              </p>
              <p className="text-sm text-foreground whitespace-pre-wrap break-words">
                {segments.map((segment, i) =>
                  segment.highlighted ? (
                    <mark
                      key={i}
                      className="bg-yellow-200 text-foreground rounded-sm px-0.5"
                    >
                      {segment.text}
                    </mark>
                  ) : (
                    <span key={i}>{segment.text}</span>
                  ),
                )}
              </p>
            </div>
          )}

          {result.findings.length === 0 ? (
            <p className="text-sm text-muted-foreground">
              No known scam patterns were found in this message. That is not a
              guarantee it is safe — verify the sender through an official
              channel before sharing anything sensitive.
            </p>
          ) : (
            <ul className="space-y-3">
              {result.findings.map((finding, i) => (
                <li
                  key={i}
                  className="p-4 rounded-lg border border-border"
                >
                  <p className="font-medium text-foreground">
                    {finding.title}{" "}
                    <span
                      className={`text-xs font-semibold uppercase ${
                        SEVERITY_CLASSES[finding.severity] ??
                        "text-muted-foreground"
                      }`}
                    >
                      {finding.severity} severity
                    </span>
                  </p>
                  <p className="text-sm text-muted-foreground mt-1">
                    {finding.recommendation}
                  </p>
                </li>
              ))}
            </ul>
          )}

          {result.urls.length > 0 && (
            <div>
              <p className="text-xs font-medium text-muted-foreground mb-1">
                Links found in the message (shown as text — do not open them)
              </p>
              <ul className="space-y-1 text-sm text-muted-foreground break-all">
                {result.urls.map((foundUrl, i) => (
                  <li key={i}>{foundUrl}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </motion.div>
  );
}
