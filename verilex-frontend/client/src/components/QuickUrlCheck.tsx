import { useState } from "react";
import { motion } from "framer-motion";
import { Link2, Loader2, ShieldCheck } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { apiErrorMessage } from "@/lib/format";
import {
  MAX_URL_LENGTH,
  clampScore,
  quickChecksApi,
  riskPresentation,
  type RiskTone,
  type UrlCheckResult,
} from "@/lib/quickChecks";

/**
 * Instant URL-safety check panel.
 *
 * Runs the deterministic POST /quick-checks/url endpoint — heuristic
 * checks only (look-alike brands, punycode, raw IPs, high-abuse TLDs,
 * credential-bait keywords), so there is no LLM call, no document
 * upload and no quota spend. The checked address is shown back as
 * plain text, never as a clickable link, so a risky URL cannot be
 * opened by accident from the result.
 */

const TONE_CLASSES: Record<RiskTone, string> = {
  safe: "border-emerald-500/30 bg-emerald-500/5 text-emerald-600",
  caution: "border-yellow-500/30 bg-yellow-500/5 text-yellow-600",
  danger: "border-destructive/30 bg-destructive/5 text-destructive",
  neutral: "border-border bg-muted/40 text-muted-foreground",
};

const BAR_CLASSES: Record<RiskTone, string> = {
  safe: "bg-emerald-500",
  caution: "bg-yellow-500",
  danger: "bg-destructive",
  neutral: "bg-muted-foreground",
};

export default function QuickUrlCheck() {
  const [url, setUrl] = useState("");
  const [isChecking, setIsChecking] = useState(false);
  const [result, setResult] = useState<UrlCheckResult | null>(null);

  const trimmed = url.trim();
  const presentation = result ? riskPresentation(result.level) : null;
  const score = result ? clampScore(result.score) : 0;

  const handleCheck = async () => {
    if (!trimmed || isChecking) return;
    setIsChecking(true);
    setResult(null);
    try {
      const data = await quickChecksApi.checkUrl(trimmed);
      setResult(data);
      toast.success("URL check complete");
    } catch (err) {
      toast.error(
        apiErrorMessage(err, "URL check failed. Please try again."),
      );
    } finally {
      setIsChecking(false);
    }
  };

  const handleClear = () => {
    setUrl("");
    setResult(null);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, delay: 0.2 }}
      className="bg-white p-8 rounded-lg border border-border"
    >
      <div className="flex items-center gap-3 mb-2">
        <Link2 className="h-6 w-6 text-primary" />
        <h2 className="text-xl font-bold text-foreground">
          Check a Suspicious Link
        </h2>
      </div>
      <p className="text-sm text-muted-foreground mb-4">
        Paste a link before you open it. This checks the address itself for
        look-alike brands and other warning signs — instantly, with no AI
        analysis and no document upload.
      </p>

      <div className="flex gap-4">
        <Input
          type="text"
          inputMode="url"
          autoComplete="off"
          spellCheck={false}
          placeholder="Paste the suspicious link here…"
          value={url}
          maxLength={MAX_URL_LENGTH}
          onChange={(e) => setUrl(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") void handleCheck();
          }}
          className="flex-1"
          aria-label="Suspicious link address"
        />
        {(url || result) && (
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
              Check Link
            </>
          )}
        </Button>
      </div>

      {result && presentation && (
        <div className="mt-6 space-y-4">
          <div
            className={`p-4 rounded-lg border ${TONE_CLASSES[presentation.tone]}`}
          >
            <p className="font-semibold">
              {presentation.label} — risk score {score}/100
            </p>
            <p className="text-sm mt-1">{presentation.description}</p>
            <div
              className="mt-3 h-2 rounded-full bg-black/10 overflow-hidden"
              role="progressbar"
              aria-valuenow={score}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label="URL risk score"
            >
              <div
                className={`h-full rounded-full ${BAR_CLASSES[presentation.tone]}`}
                style={{ width: `${score}%` }}
              />
            </div>
          </div>

          <div>
            <p className="text-xs font-medium text-muted-foreground mb-1">
              Checked address (shown as text — do not open it from here)
            </p>
            <p className="text-sm text-muted-foreground break-all">
              {result.url}
            </p>
          </div>

          <div>
            <p className="text-xs font-medium text-muted-foreground mb-2">
              Why this score
            </p>
            <ul className="space-y-2 text-sm text-muted-foreground">
              {result.reasons.map((reason, i) => (
                <li key={i}>• {reason}</li>
              ))}
            </ul>
          </div>

          {presentation.tone === "safe" && (
            <p className="text-sm text-muted-foreground">
              No warning signs in the address is not a guarantee the site is
              safe — if it asks for a password or payment, reach the service
              through its official app or website instead.
            </p>
          )}
        </div>
      )}
    </motion.div>
  );
}
