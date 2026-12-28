import api from "./api";

/**
 * Typed client + presentation helpers for the deterministic quick-check
 * endpoints (POST /quick-checks/url | /entities | /message).
 *
 * These checks run with no LLM call, no database write and no quota
 * spend, and every finding carries its evidence: reasons for a URL,
 * character spans for entities and scam-message findings. The helpers
 * below turn those spans into renderable segments so a page can show
 * the evidence highlighted in place — without dangerouslySetInnerHTML.
 */

export type RiskLevel = "low" | "medium" | "high";

export interface UrlCheckResult {
  url: string;
  score: number;
  level: RiskLevel;
  reasons: string[];
}

export type EntityKind =
  | "email"
  | "url"
  | "phone"
  | "date"
  | "money"
  | "percentage";

export interface ExtractedEntity {
  kind: EntityKind;
  value: string;
  normalized: string;
  start: number;
  end: number;
}

export interface EntityExtractionResult {
  counts: Partial<Record<EntityKind, number>>;
  entities: ExtractedEntity[];
}

export interface MessageFinding {
  category: string;
  severity: RiskLevel;
  title: string;
  evidence: string;
  start: number;
  end: number;
  recommendation: string;
}

export interface MessageCheckResult {
  score: number;
  level: RiskLevel;
  urls: string[];
  findings: MessageFinding[];
}

/** Backend input limits (services/quick_checks.py) — mirror for UX. */
export const MAX_URL_LENGTH = 2048;
export const MAX_TEXT_LENGTH = 20_000;

export const quickChecksApi = {
  checkUrl: (url: string) =>
    api
      .post<{ data: UrlCheckResult }>("/quick-checks/url", { url })
      .then((r) => r.data.data),

  extractEntities: (text: string) =>
    api
      .post<{ data: EntityExtractionResult }>("/quick-checks/entities", {
        text,
      })
      .then((r) => r.data.data),

  checkMessage: (text: string) =>
    api
      .post<{ data: MessageCheckResult }>("/quick-checks/message", { text })
      .then((r) => r.data.data),
};

export type RiskTone = "safe" | "caution" | "danger" | "neutral";

export interface RiskPresentation {
  label: string;
  tone: RiskTone;
  description: string;
}

const RISK_PRESENTATION: Record<RiskLevel, RiskPresentation> = {
  low: {
    label: "Low risk",
    tone: "safe",
    description: "No strong warning signs were found.",
  },
  medium: {
    label: "Medium risk",
    tone: "caution",
    description: "Some warning signs — verify before you act.",
  },
  high: {
    label: "High risk",
    tone: "danger",
    description: "Strong warning signs — do not proceed without verifying.",
  },
};

/** Human label/tone for a backend risk level; unknown values stay neutral. */
export function riskPresentation(level?: string | null): RiskPresentation {
  if (level && level in RISK_PRESENTATION) {
    return RISK_PRESENTATION[level as RiskLevel];
  }
  return {
    label: "Unknown risk",
    tone: "neutral",
    description: "The risk level could not be determined.",
  };
}

/** Clamp a backend score into the 0–100 range a progress bar expects. */
export function clampScore(score: number): number {
  if (!Number.isFinite(score)) return 0;
  return Math.min(100, Math.max(0, Math.round(score)));
}

export interface EvidenceSpan {
  start: number;
  end: number;
}

export interface HighlightSegment {
  text: string;
  highlighted: boolean;
}

/**
 * Split `text` into plain/highlighted segments for the given evidence
 * spans (entity or finding offsets into the original text).
 *
 * Spans are clamped to the text, empty/invalid spans are dropped, and
 * overlapping spans merge — so rendering the segments in order always
 * reproduces the original text exactly.
 */
export function highlightSegments(
  text: string,
  spans: EvidenceSpan[],
): HighlightSegment[] {
  if (!text) return [];

  const merged: EvidenceSpan[] = [];
  const sorted = spans
    .map((span) => ({
      start: Math.max(0, Math.min(text.length, span.start)),
      end: Math.max(0, Math.min(text.length, span.end)),
    }))
    .filter((span) => span.end > span.start)
    .sort((a, b) => a.start - b.start || a.end - b.end);

  for (const span of sorted) {
    const last = merged[merged.length - 1];
    if (last && span.start <= last.end) {
      last.end = Math.max(last.end, span.end);
    } else {
      merged.push({ ...span });
    }
  }

  const segments: HighlightSegment[] = [];
  let cursor = 0;
  for (const span of merged) {
    if (span.start > cursor) {
      segments.push({ text: text.slice(cursor, span.start), highlighted: false });
    }
    segments.push({ text: text.slice(span.start, span.end), highlighted: true });
    cursor = span.end;
  }
  if (cursor < text.length) {
    segments.push({ text: text.slice(cursor), highlighted: false });
  }
  return segments;
}
