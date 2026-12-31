import { useState } from "react";
import { motion } from "framer-motion";
import { ListFilter, Loader2, ScanText } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { apiErrorMessage } from "@/lib/format";
import {
  MAX_TEXT_LENGTH,
  highlightSegments,
  quickChecksApi,
  type EntityExtractionResult,
  type EntityKind,
} from "@/lib/quickChecks";

/**
 * Instant entity-extraction panel.
 *
 * Pastes raw contract / notice text and runs the deterministic
 * POST /quick-checks/entities endpoint — no LLM call, no document
 * upload, no quota spend. Entities come back with character spans,
 * so each email, link, phone, date, amount and percentage is
 * highlighted in place in the original text, then listed grouped
 * by kind with its normalised value where that differs.
 */

const KIND_LABELS: Record<EntityKind, string> = {
  email: "Emails",
  url: "Links",
  phone: "Phone numbers",
  date: "Dates",
  money: "Amounts",
  percentage: "Percentages",
};

const KIND_ORDER: EntityKind[] = [
  "email",
  "url",
  "phone",
  "date",
  "money",
  "percentage",
];

export default function QuickEntityExtract() {
  const [text, setText] = useState("");
  const [checkedText, setCheckedText] = useState("");
  const [isExtracting, setIsExtracting] = useState(false);
  const [result, setResult] = useState<EntityExtractionResult | null>(null);

  const trimmed = text.trim();
  const segments =
    result && checkedText
      ? highlightSegments(checkedText, result.entities)
      : [];
  const total = result?.entities.length ?? 0;

  const handleExtract = async () => {
    if (!trimmed || isExtracting) return;
    setIsExtracting(true);
    setResult(null);
    try {
      const data = await quickChecksApi.extractEntities(trimmed);
      setCheckedText(trimmed);
      setResult(data);
      toast.success("Entity extraction complete");
    } catch (err) {
      toast.error(
        apiErrorMessage(err, "Entity extraction failed. Please try again."),
      );
    } finally {
      setIsExtracting(false);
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
        <ScanText className="h-6 w-6 text-primary" />
        <h2 className="text-xl font-bold text-foreground">
          Extract Key Details From Text
        </h2>
      </div>
      <p className="text-sm text-muted-foreground mb-4">
        Paste contract or notice text to pull out emails, links, phone
        numbers, dates, amounts and percentages instantly — no AI
        analysis, no document upload.
      </p>

      <Textarea
        placeholder="Paste the text here…"
        value={text}
        maxLength={MAX_TEXT_LENGTH}
        onChange={(e) => setText(e.target.value)}
        className="min-h-28"
        aria-label="Text to extract entities from"
      />
      <div className="flex items-center justify-between mt-3">
        <span className="text-xs text-muted-foreground">
          {text.length.toLocaleString()} / {MAX_TEXT_LENGTH.toLocaleString()}{" "}
          characters
        </span>
        <div className="flex gap-3">
          {(text || result) && (
            <Button
              variant="outline"
              onClick={handleClear}
              disabled={isExtracting}
            >
              Clear
            </Button>
          )}
          <Button
            onClick={handleExtract}
            disabled={isExtracting || !trimmed}
            className="bg-primary hover:bg-primary/90 text-primary-foreground"
          >
            {isExtracting ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <>
                <ListFilter className="h-4 w-4 mr-2" />
                Extract Details
              </>
            )}
          </Button>
        </div>
      </div>

      {result && (
        <div className="mt-6 space-y-5">
          {total === 0 ? (
            <p className="text-sm text-muted-foreground">
              No emails, links, phone numbers, dates, amounts or
              percentages were found in this text.
            </p>
          ) : (
            <>
              <div className="flex flex-wrap gap-2">
                {KIND_ORDER.filter((kind) => result.counts[kind]).map(
                  (kind) => (
                    <span
                      key={kind}
                      className="px-3 py-1 rounded-full border border-primary/30 bg-primary/5 text-sm text-primary"
                    >
                      {KIND_LABELS[kind]}: {result.counts[kind]}
                    </span>
                  ),
                )}
              </div>

              <div>
                <p className="text-xs font-medium text-muted-foreground mb-2">
                  Your text, with the extracted details highlighted
                </p>
                <p className="text-sm text-muted-foreground whitespace-pre-wrap break-words p-4 rounded-lg border border-border bg-secondary/30">
                  {segments.map((segment, i) =>
                    segment.highlighted ? (
                      <mark
                        key={i}
                        className="bg-primary/15 text-foreground rounded px-0.5"
                      >
                        {segment.text}
                      </mark>
                    ) : (
                      <span key={i}>{segment.text}</span>
                    ),
                  )}
                </p>
              </div>

              <div className="space-y-4">
                {KIND_ORDER.map((kind) => {
                  const entities = result.entities.filter(
                    (entity) => entity.kind === kind,
                  );
                  if (entities.length === 0) return null;
                  return (
                    <div key={kind}>
                      <p className="text-xs font-medium text-muted-foreground mb-2">
                        {KIND_LABELS[kind]}
                      </p>
                      <ul className="space-y-1 text-sm text-muted-foreground break-all">
                        {entities.map((entity, i) => (
                          <li key={i}>
                            • {entity.value}
                            {entity.normalized &&
                              entity.normalized !== entity.value && (
                                <span> → {entity.normalized}</span>
                              )}
                          </li>
                        ))}
                      </ul>
                    </div>
                  );
                })}
              </div>
            </>
          )}
        </div>
      )}
    </motion.div>
  );
}
