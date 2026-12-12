# Evaluation notes

All E1–E5 data in the tests are synthetic and cannot be shown as user-research evidence.

1. Core pass: eight tests, including E1's exactly seven quote failures and two vague quantifiers, E2 clean evidence, E3 counting distinct IDs across six transcripts, E4 four format equivalents, and E5 missing caveat. Critique: a single cue can contain more than one labelled voice, and an earlier count does not ground a later sentence.
2. Refinement: split multiple labelled speakers, require sentence-local quantifier counts, and test omitted negation and contraction boundaries. Eleven tests passed. Critique: storing a source digest is insufficient if someone edits parsed turn text while preserving that digest; redaction review can also expose filenames or compact numbers.
3. Release retest: reparse original hash-matched transcripts and reject tampered turn text; add review for omitted reversals, redact compact international numbers and warning text, and check code-switched text and captions with no speaker. Fourteen tests passed against an extracted install ZIP. Locally installed via Claude Code and skills CLI. Also ran a strictly attributed two-quote smoke test with separate, adapted UK Parliament oral evidence under its Open Parliament Licence. No comparative model or Claude.ai runs are claimed.

Set RECEIPTS_SCRIPT_DIR to the extracted skill's scripts directory to test the installation. The test suite itself does not require network access or a model.
