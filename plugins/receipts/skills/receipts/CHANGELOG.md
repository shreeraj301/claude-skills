# Changelog

## 1.0.1 (2026-12-12)

- Description rewritten in the third person with a clear trigger.
- Audit annotations can name the speaker as written in the transcript (for example DHH). It resolves to a roster ID when the label maps to one participant. Before, the documented speaker field was ignored and every correct quote came back unverified.
- A quote that closes with a full stop where the source sentence continues ("Constants made sense to me." from "...made sense to me, but variables didn't") is now matched, and still carries a context warning. Before, it was marked paraphrased.
- Markdown headings are no longer checked as claims, so a title like "How people got into programming" is not a vague quantifier.

## 1.0.0

- Added the network-free quote auditor, provenance checks, participant/segment recount, evidence ledger, and local Markdown/CSV/HTML.
- Added explicit transcript-source integrity and redacted shareable-copy support.
- Verified labelled WebVTT/SRT, Zoom timestamped chat and plain text equivalence on synthetic fixtures. See the plugin README for test scope.
