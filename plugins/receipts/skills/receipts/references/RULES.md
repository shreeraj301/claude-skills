# Verification rules

| Rule | Decision and worked example |
| --- | --- |
| R1 | Literal, normalized or opt-in cleaned match stays inside one source turn. NOT_FOUND: unsupported sentence; PARAPHRASED: added synonym around a close span; SPLICED: assembled words or incompatible source turns; WRONG_FILE: words only found in a different cited file; UNKNOWN_SOURCE: no such citation file; NOT_VERBATIM_NOTES: only a note matches. Fuzzy explanations are not proof. |
| R2 | Match independently to explicit participant ID. INTERVIEWER_QUOTED: Host said it; WRONG_SPEAKER: a different participant said it; SPEAKER_UNVERIFIED: annotation or source speaker is absent. |
| R3 | Exact turn ID, or anchored line/time plus at most one nearby turn. NO_LOCATION: no locator; WRONG_LOCATION: quote does not match near the supplied locator; AMBIGUOUS_MATCH: repeated matching turns have no unique resolution. Specific location wins when it removes ambiguity. |
| R4 | VAGUE_QUANTIFIER: “most users” with no informative count in that sentence. COUNT_MISMATCH: 6 of 9 written, 3 of 7 supported. QUANTIFIER_MISMATCH: 2 of 9 described as most. PERCENT_SMALL_N: percentage with N under 20. DENOMINATOR_UNVERIFIED: no explicit nonempty population. COUNT_UNVERIFIED: summary lacks an evidence mapping. OUTSIDE_SEGMENT, EVIDENCE_CODE_MISMATCH or EVIDENCE_UNVERIFIED: questionable/ineligible reference, not an automatically counted vote. |
| R5 | CONTEXT_RISK: a quote stops immediately before “but I would never pay” or starts mid-sentence. TRUNCATED: omitted middle contains a negation; case remains a human check. |
| R6 | NO_COUNTER_SEARCH: neither counter-excerpts nor recorded terms/codes and none-found outcome. CONFLICTING_EVIDENCE: same excerpt listed for and against. The script cannot prove that a search was thorough or that a receipt has the assigned polarity. |
| R7 | N1_HEADLINE: one participant's statement filed as a Key finding. Put it in Signals to watch. |
| R8 | The generated headers count validation results with no composite score. |

Normalization applies Unicode NFKC, smart-to-straight quote marks, whitespace collapse and case-fold; it is reported separately from literal. Clean verbatim explicitly permits known transcription artifacts and um/uh only. Never delete lexical “like”. A disclosed ellipsis joins ordered spans of at least four words within one turn. An exact hit with caveats can be structurally valid and still require a human before publication.
