# Count the people, not the quotes

Report n of N, using distinct passing participant IDs and the complete explicit roster for the segment. If the same person speaks in three sessions, that contributes at most one. The base vocabulary includes all, every, everyone, nobody, most, majority, many, several, some, a few, few, often, usually, rarely, users, participants, people and percentages.

The detector is designed for ordinary English summary prose. A quantifier needs a count in its sentence; most and majority require more than half, all and everyone require the full denominator, nobody requires zero. Other words have no universal numeric cutoffs and require a human to judge. Rounded percentages fit only when N is at least 20 and the stated figure is within 0.5 percentage points of the verified count. In old summaries, counts require an explicit evidence-to-claim mapping. Do not infer support solely from adjacency.
