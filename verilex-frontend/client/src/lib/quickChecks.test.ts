import { describe, expect, it } from "vitest";
import { clampScore, highlightSegments, riskPresentation } from "./quickChecks";

describe("riskPresentation", () => {
  it("maps each backend level to a label and tone", () => {
    expect(riskPresentation("low")).toMatchObject({ label: "Low risk", tone: "safe" });
    expect(riskPresentation("medium")).toMatchObject({
      label: "Medium risk",
      tone: "caution",
    });
    expect(riskPresentation("high")).toMatchObject({
      label: "High risk",
      tone: "danger",
    });
  });

  it("stays neutral for unknown or missing levels", () => {
    expect(riskPresentation("critical").tone).toBe("neutral");
    expect(riskPresentation(null).tone).toBe("neutral");
    expect(riskPresentation(undefined).label).toBe("Unknown risk");
  });
});

describe("clampScore", () => {
  it("clamps into 0-100 and rounds", () => {
    expect(clampScore(42.6)).toBe(43);
    expect(clampScore(-5)).toBe(0);
    expect(clampScore(250)).toBe(100);
    expect(clampScore(Number.NaN)).toBe(0);
  });
});

describe("highlightSegments", () => {
  it("highlights an evidence span in place and preserves the text", () => {
    const text = "Share the OTP sent to you";
    const segments = highlightSegments(text, [{ start: 10, end: 13 }]);
    expect(segments).toEqual([
      { text: "Share the ", highlighted: false },
      { text: "OTP", highlighted: true },
      { text: " sent to you", highlighted: false },
    ]);
    expect(segments.map((s) => s.text).join("")).toBe(text);
  });

  it("merges overlapping spans and sorts out-of-order input", () => {
    const segments = highlightSegments("abcdefghij", [
      { start: 6, end: 9 },
      { start: 2, end: 5 },
      { start: 4, end: 7 },
    ]);
    expect(segments).toEqual([
      { text: "ab", highlighted: false },
      { text: "cdefghi", highlighted: true },
      { text: "j", highlighted: false },
    ]);
  });

  it("clamps out-of-range spans and drops empty ones", () => {
    expect(
      highlightSegments("hello", [
        { start: -10, end: 2 },
        { start: 3, end: 3 },
        { start: 99, end: 120 },
      ]),
    ).toEqual([
      { text: "he", highlighted: true },
      { text: "llo", highlighted: false },
    ]);
  });

  it("returns the whole text plain when there are no spans", () => {
    expect(highlightSegments("nothing flagged", [])).toEqual([
      { text: "nothing flagged", highlighted: false },
    ]);
    expect(highlightSegments("", [{ start: 0, end: 1 }])).toEqual([]);
  });
});
