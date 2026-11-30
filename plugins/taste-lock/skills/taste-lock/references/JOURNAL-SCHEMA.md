# Journal and rules schema

Every project protected by `taste-lock` stores two git-tracked files at `<project>/.taste-lock/`:

1. `.taste-lock/journal.md` — Human- and agent-readable decision ledger (`LOCKED`, `KILLED`, `EXCEPTION`).
2. `.taste-lock/rules.json` — Machine-checkable signatures and optional token allowlists checked by `scripts/check_taste.py`.

## `.taste-lock/journal.md` template

```markdown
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
```

## Entry conventions

- **Immutable IDs:** Number sequentially (`TL-L01`, `TL-K01`, `TL-E01`). Never reuse a retired ID.
- **Superseding:** When design direction intentionally changes, append `[SUPERSEDED by TL-L04]` to the old heading (`### TL-K01 ... [SUPERSEDED by TL-L04]`) and either remove the matching rule from `rules.json` or set `"enabled": false` on it. `check_taste.py --validate` accepts `[SUPERSEDED]`, `[SUPERSEDED by TL-xxx]`, `[ARCHIVED]` and `[RETIRED]` (any case).
- **Mandatory positive replacement:** Every `TL-Kxx` entry must specify `Use instead:` pointing to a `TL-Lxx` rule or concrete alternative so sessions replace rejected patterns instead of leaving a visual vacuum.
- **Inline suppressions:** Only valid when referencing a registered exception ID:
  `{/* taste-lock-allow: TL-E01 */}` or `/* taste-lock-allow: TL-E01 */` on the matched line. Unregistered exception IDs are ignored by `check_taste.py`.

## `.taste-lock/rules.json` schema

```json
{
  "version": "1.0.0",
  "scan": {
    "include": ["*.tsx", "*.jsx", "*.ts", "*.js", "*.css", "*.scss", "*.html", "*.vue", "*.svelte", "*.astro"],
    "exclude": ["node_modules/**", ".git/**", ".next/**", "dist/**", "build/**", ".taste-lock/**"]
  },
  "exceptions": {
    "TL-E01": {
      "paths": ["src/components/CodeBlock.tsx"],
      "rule_ids": ["TL-DRIFT-COLOR"],
      "reason": "Syntax highlighting colors inside code blocks"
    }
  },
  "token_lock": {
    "enabled": false,
    "allowed_colors": ["#fbf8ef", "#f6f2ea", "#cfc7b7", "#231e16", "#b85c38"],
    "allowed_fonts": ["Fraunces", "Plus Jakarta Sans"],
    "allow_paths": ["src/components/CodeBlock.tsx"],
    "forbidden_properties": [
      {
        "id": "TL-PROP-SHADOW",
        "property": "box-shadow",
        "allow_values": ["none", "initial", "unset"],
        "replacement": "Use 1px solid #cfc7b7 hairline border (TL-L01)."
      }
    ]
  },
  "killed_rules": [
    {
      "id": "TL-K01",
      "summary": "Purple/indigo gradient backdrops and glow orbs",
      "replacement": "Use flat #fbf8ef / #f6f2ea surface and hairline dividers (TL-L01).",
      "patterns": [
        { "pattern": "\\bbg-gradient-to-(?:r|l|t|b|tr|tl|br|bl)\\b", "note": "Tailwind gradient direction" },
        { "pattern": "linear-gradient\\s*\\(", "ignore_case": true, "note": "CSS linear-gradient" }
      ],
      "disguised_patterns": [
        { "pattern": "\\b(?:radial|conic)-gradient\\s*\\(", "ignore_case": true, "note": "radial/conic CSS gradient" },
        { "pattern": "\\bbg-(?:linear|radial|conic)-", "note": "Tailwind v4 gradient utility" },
        { "pattern": "bg-clip-text.{0,120}text-transparent|text-transparent.{0,120}bg-clip-text", "scope": "file", "note": "gradient text effect" },
        { "pattern": "<(?:linear|radial)Gradient\\b", "note": "SVG gradient backdrop" },
        { "pattern": "\\bblur-(?:2xl|3xl|\\[\\d{2,}px\\])", "note": "blurred ambient glow orb, including blur-[120px]" },
        { "pattern": "\\b(?:drop-)?shadow-\\[0_0_\\d{2,}px|box-shadow:\\s*0\\s+0\\s+\\d{2,}px", "ignore_case": true, "note": "zero-offset glow halo" }
      ],
      "allow_paths": [],
      "allow_line_patterns": [],
      "exception_ids": []
    }
  ]
}
```

### Field notes for `rules.json`

- `patterns` and `disguised_patterns` accept either plain regex strings or `{ "pattern", "kind": "regex" | "literal", "scope": "line" | "file", "ignore_case": true|false, "note": "..." }`.
- Use `"scope": "file"` when two utilities or tags can wrap across multiple lines in JSX or CSS (keep regexes bounded, e.g., `.{0,180}`, to avoid accidental cross-component matches).
- Keep `token_lock.enabled` as `false` until the user explicitly locks the project's palette or typography, or configure `token_lock.allow_paths` for legacy/vendor directories so drift checks stay signal-rich.
- Set `"enabled": false` on a `killed_rules` item to switch it off without deleting it (for example after its journal entry is marked `[SUPERSEDED by TL-xxx]`).
- Set `"audit_only": true` on a `killed_rules` item only when the killed pattern is purely structural or editorial (for instance, *"centered marketing hero copy"*) so `check_taste.py --validate` knows the rule is enforced in Stage 2 instead of silently missing patterns.
