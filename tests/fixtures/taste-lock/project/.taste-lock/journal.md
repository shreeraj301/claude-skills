# Taste Lock Journal

Project: <project name>
Stack: <e.g. Next.js, Tailwind CSS v4, TypeScript>
Last updated: <YYYY-MM-DD>

## Active locked baseline

- **Surface & borders:** Warm paper `#fbf8ef`, card surface `#f6f2ea`, `1px solid #cfc7b7`, `2px` radius, zero drop shadows
- **Ink & accent:** Ink `#231e16`, accent `#b85c38`
- **Typography:** Display `Fraunces`, body `Plus Jakarta Sans`
- **Layout:** Left-aligned editorial header, max 2 columns on desktop
- **Copy tone:** Plain, concrete, sentence case, no hype verbs

## Locked decisions

### TL-L01 Flat warm-paper cards with hairline borders
- **Category:** surface
- **Date:** 2026-11-29
- **Anchor:** `src/components/Card.tsx:8-14`
- **Approved implementation:**
  ```tsx
  <article className="bg-[#f6f2ea] border border-[#cfc7b7] rounded-[2px] p-6">
  ```
- **Why:** Keeps density editorial and readable without SaaS card float.

## Killed patterns

### TL-K01 Purple or indigo gradient backdrops and glow orbs
- **Category:** color / decoration
- **Date:** 2026-11-29
- **Rejected example:**
  ```tsx
  <section className="bg-gradient-to-r from-indigo-500 to-purple-600">
  ```
- **Use instead:** -> `TL-L01` flat `#fbf8ef` or `#f6f2ea` surface; separate sections with `border-t border-[#cfc7b7]` or spacing.
- **Disguised forms to watch:** `radial-gradient`, `conic-gradient`, `bg-clip-text text-transparent`, blurred gradient `div` orbs (`blur-2xl`, `blur-3xl`, `blur-[120px]`), zero-offset glow halos (`shadow-[0_0_40px_...]`), SVG `<linearGradient>` backdrops.
- **Why:** Looks like every generic AI launch page; killed after hero review.

## Exceptions

### TL-E01 Syntax colors allowed inside code blocks
- **Scope:** `src/components/CodeBlock.tsx`
- **Applies to:** `TL-DRIFT-COLOR`
- **Why:** Code examples need syntax contrast while UI chrome stays strictly in the locked palette.
