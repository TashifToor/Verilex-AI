# VeriLex AI - Design Philosophy

## Design Direction: Premium Enterprise Trust

**Design Movement:** Inspired by Stripe, Linear, Notion, Vanta, Mercury, and Ramp — modern SaaS with institutional credibility.

**Core Principles:**
1. **Trustworthiness Through Clarity** — Clean typography, ample whitespace, and precise information hierarchy build confidence in the platform's reliability.
2. **Sophisticated Minimalism** — Remove visual noise; every element serves a purpose. Avoid decorative AI tropes (robots, glowing brains, neon).
3. **Elegant Restraint** — Use emerald accents sparingly to signal trust and security without overwhelming the interface.
4. **Enterprise-Grade Professionalism** — Soft shadows, smooth transitions, and refined spacing convey a Series A-funded startup.

**Color Philosophy:**
- **Primary:** White (`#FFFFFF`) — Clean, trustworthy, premium
- **Secondary:** Dark Navy (`#0F172A` / `oklch(0.141 0.005 285.823)`) — Authority, stability, legal gravitas
- **Accent:** Emerald (`#10B981` / `oklch(0.60 0.15 160)`) — Trust, security, verification
- **Neutral Grays:** Carefully calibrated for hierarchy and readability
- **Emotional Intent:** Emerald signals "verified," "secure," and "trustworthy" without being aggressive.

**Layout Paradigm:**
- **Hero Section:** Asymmetric layout with headline on left, dashboard preview on right (desktop); stacked on mobile.
- **Feature Cards:** Soft shadows, generous padding, subtle hover lift effect.
- **Dashboard:** Multi-column grid with card-based information architecture, no overwhelming data density.
- **Navigation:** Sticky header with minimal chrome; clear visual hierarchy between sections.

**Signature Elements:**
1. **Emerald Accent Line** — Subtle left border on key cards and highlights; reinforces the "verified" concept.
2. **Soft Shadows** — `shadow-sm` and `shadow-md` with low opacity; creates depth without drama.
3. **Generous Whitespace** — Large gaps between sections (64px+); breathing room signals premium quality.

**Interaction Philosophy:**
- **Micro-interactions:** Smooth 200–250ms transitions on hover, button press, and modal entrance.
- **Feedback:** Buttons scale slightly on press (97% scale); cards lift on hover.
- **Restraint:** No excessive animations; motion reinforces hierarchy and flow.

**Animation Guidelines:**
- **Button Press:** 160ms ease-out, scale(0.97)
- **Card Hover:** 200ms ease-out, translateY(-4px), shadow increase
- **Modal/Drawer:** 250ms ease-out, scale(0.95) → scale(1) + opacity fade-in
- **List Stagger:** 30–50ms between items for cascading reveal
- **Respect prefers-reduced-motion:** Gate all non-essential animations

**Typography System:**
- **Display Font:** `Geist` (bold, 700) for headlines — modern, geometric, premium
- **Body Font:** `Inter` (400–600) for body text — clean, highly readable
- **Hierarchy:**
  - H1: 48px / 700 weight / 56px line-height (hero headline)
  - H2: 36px / 700 weight / 44px line-height (section titles)
  - H3: 24px / 600 weight / 32px line-height (card titles)
  - Body: 16px / 400 weight / 24px line-height
  - Small: 14px / 400 weight / 20px line-height

**Brand Essence:**
- **Positioning:** "The trust layer for legal and financial decisions — AI-powered verification that removes doubt."
- **Personality:** Authoritative, Reassuring, Innovative
- **Brand Voice:**
  - Headlines: Direct, confident, outcome-focused (e.g., "Verify Before You Trust," "Know What You're Signing")
  - CTAs: Action-oriented, clear benefit (e.g., "Start Free," "Analyze Now")
  - Microcopy: Helpful, not patronizing (e.g., "Upload any contract to begin analysis")

**Wordmark & Logo:**
- **Concept:** Geometric shield with a checkmark inside — symbolizes verification and trust
- **Style:** Bold, minimal, no text; works at all sizes
- **Color:** Emerald on white; white on dark navy

**Signature Brand Color:**
- **Emerald (#10B981)** — Unmistakably VeriLex; signals "verified," "secure," "trusted"

## Style Decisions

- **Spacing Scale:** 4px, 8px, 16px, 24px, 32px, 48px, 64px (use consistently)
- **Border Radius:** 8px for cards, 6px for buttons, 4px for inputs
- **Shadows:** Soft, low-opacity shadows only; no harsh drop shadows
- **Transitions:** 200–250ms ease-out for UI state changes; 300ms max for modals
- **Responsive Breakpoints:** Mobile (320px), Tablet (768px), Desktop (1024px+)
