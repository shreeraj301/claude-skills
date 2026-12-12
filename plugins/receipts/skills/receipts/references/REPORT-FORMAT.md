# CLI and input shapes

Run these scripts from the installed skill directory using Python 3.9 or newer. Write working outputs outside the source folder to prevent reports from being rescanned.

    python scripts/parse.py ./interviews --speakers speakers.csv --out turns.json
    python scripts/verify.py findings --turns turns.json --source-dir ./interviews --input proposals.json --ledger-out approved-excerpts.json --out verified.json
    python scripts/verify.py audit --turns turns.json --source-dir ./interviews --input old-summary.md --annotations citations.json --out audit.json
    python scripts/build_report.py --verified verified.json --out private-report
    python scripts/redact.py --verified verified.json --mapping pseudonyms.json --out redacted.json
    python scripts/build_report.py --verified redacted.json --omit-context --out review-before-sharing

Each excerpt in proposals.json has id, quote, participant, source and at least one of turn_id, timestamp, line or start_ms. Add topic_codes as a list. A findings record has id, claim (with n of N), evidence (list of excerpt IDs), optional segment, section (key or signal), optional topic_codes, and either counter_evidence (IDs) or counter_search with outcome none_found plus nonempty lists terms and codes. Those records live under root arrays excerpts and findings; research_question is optional. Pass 1 supplies an empty findings array. Assess context warnings before giving the reduced ledger to Pass 2.

In audit, annotations JSON has quotes, an array of one-based index plus participant (roster ID) or speaker (the label as written in the transcript, resolved only when it maps to one participant), source and location fields; never set quote text here. Markdown headings are not checked as claims. It may include claims with sentence_index, quote_indexes, and optional segment. Sentences are numbered after masking quoted text; a first run without claim annotations lists sentence_index in verified JSON. The auditor finds straight/curly quote spans and simple Markdown blockquotes; reported speech without quote markers and uncommon formatting must be mapped manually as findings-mode records. Missing annotations do not pass by assumption.

Exit 0 is a structurally clean verification, 1 means a recorded finding or context concern, 2 is a command/input error. JSON on exit 1 is still a usable report artifact. Audit output is audit-report.md plus audit.html. Synthesis emits findings.md, receipts-report.md, evidence.csv and receipts.html. HTML contains inline CSS only, escaped content and no network requests. Default context is private. Redacted outputs are separately marked and are not verifiable against the original wording; look for residual identifying information manually.
