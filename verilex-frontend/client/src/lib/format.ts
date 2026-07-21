/**
 * Parse a date string from the backend as UTC even when it has no
 * timezone marker. The backend serializes naive UTC datetimes (no "Z"
 * suffix) — without this, the browser interprets them as local time,
 * which silently shifts every timestamp by the user's UTC offset.
 */
function parseBackendDate(dateStr: string): Date {
  const hasTimezone = /Z$|[+-]\d{2}:?\d{2}$/.test(dateStr);
  return new Date(hasTimezone ? dateStr : `${dateStr}Z`);
}

/** Turn an ISO date string into a short "time ago" label. */
export function timeAgo(dateStr?: string | null): string {
  if (!dateStr) return "";
  const date = parseBackendDate(dateStr);
  if (Number.isNaN(date.getTime())) return "";

  const seconds = Math.floor((Date.now() - date.getTime()) / 1000);
  if (seconds < 60) return "just now";
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes} min${minutes === 1 ? "" : "s"} ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours} hour${hours === 1 ? "" : "s"} ago`;
  const days = Math.floor(hours / 24);
  if (days < 30) return `${days} day${days === 1 ? "" : "s"} ago`;
  const months = Math.floor(days / 30);
  if (months < 12) return `${months} month${months === 1 ? "" : "s"} ago`;
  const years = Math.floor(months / 12);
  return `${years} year${years === 1 ? "" : "s"} ago`;
}

/** Format a backend date string as a short local date (e.g. "Jul 19, 2026"). */
export function formatDate(dateStr?: string | null): string {
  if (!dateStr) return "";
  const date = parseBackendDate(dateStr);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

/** Turn a snake_case / lowercase type string into a readable label. */
export function humanize(value?: string | null): string {
  if (!value) return "Unknown";
  return value
    .split("_")
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}

/** Extract a user-facing error message from an axios error.
 *
 * The backend returns two different shapes:
 *  - VeriLexException subclasses (auth errors, duplicate email, quota, etc.):
 *      { success: false, error_code, message, details }
 *  - FastAPI/Pydantic validation errors (422):
 *      { detail: [{ loc, msg, type }, ...] }
 */
export function apiErrorMessage(err: unknown, fallback = "Something went wrong. Please try again."): string {
  const anyErr = err as any;
  const data = anyErr?.response?.data;

  if (data?.message) return data.message;

  if (Array.isArray(data?.detail) && data.detail.length > 0) {
    return data.detail[0]?.msg || fallback;
  }
  if (typeof data?.detail === "string") return data.detail;

  return anyErr?.message || fallback;
}