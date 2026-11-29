# Case study AI tells

Patterns specific to portfolio case studies. Apply these alongside the general AI writing patterns in [`AI-TELLS.md`](AI-TELLS.md). A case study can pass a general rewrite and still read as AI-written if these survive.

## Structure tells

### Five-step spine

The narrative follows Empathize -> Define -> Ideate -> Prototype -> Test (or a close variant: Discover, Define, Develop, Deliver). The steps become headings. Each section reads as a report on that phase rather than a story with tension.

**Fix:** Use the actual project arc. The structure comes from what happened, not from a process model. If the most interesting thing was a disagreement with the PM in week 3, that shapes the narrative. The process model can appear as a sentence ("We ran five interviews in the first week") but never as the skeleton.

### Conflict-free narrative

No disagreements, no failures, no dead ends. Every decision is presented as obvious in retrospect. The team "aligned" and the outcome was "positive."

**Fix:** The interview extracted conflicts and failures. Weave them into the narrative as turning points, not as confessions. A disagreement that got resolved is more interesting than a decision that was obvious.

### Neat resolution

"After testing, we arrived at the final design." "Based on research insights, we refined the solution." The transition from problem to solution has no friction.

**Fix:** Name what changed between the test and the final design. What did you see in the test? What did you throw out? What survived? Show a before/after at the decision level, not just the screen level.

## Claims tells

### Round numbers with no source

"Reduced load time by 50%." "Increased engagement by 3x." "90% of users preferred the new design." Round numbers in outcomes are almost always invented or rounded past usefulness.

**Fix:** Check the claims ledger. If the number has a source, use the actual number (even if ugly: "Reduced load time from 4.2s to 2.8s, measured in Lighthouse over 20 runs"). If no source, cut it or mark it `[illustrative — not measured]`.

### Stacked outcomes

"Improved usability, increased engagement, and boosted retention." Three outcomes in one sentence, none sourced. The triad structure (see `AI-TELLS.md` §6) makes it worse.

**Fix:** One outcome per sentence, each sourced individually from the ledger. If you can only source one, that one sentence is stronger than three unsourced ones.

### Vague user quotes

"Users loved the new design." "Participants found it intuitive." "The feedback was overwhelmingly positive." No method, no count, no actual words.

**Fix:** Name the method and the finding. "4 of 6 participants completed the checkout without help, up from 1 of 6 on the old flow." If you have an actual user quote, use it with context: who said it, during what activity.

## Voice tells

### Unearned "we"

"We conducted 15 user interviews." "We designed a component library." The plural hides what the writer actually did. In a portfolio case study, the reader wants to know your contribution.

**Fix:** Be specific. "I ran 3 of the 15 interviews and synthesized all the notes" is a real contribution. "We" is fine for genuine team decisions; it fails when it inflates one person's role.

### Design-speak filler

"User-centric approach." "Seamless experience." "Pain points." "Journey mapping revealed key insights." "We leveraged design thinking." Words that sound like a process description, not a story.

**Fix:** Replace with what actually happened. Instead of "We identified key pain points through journey mapping," try "Users were entering their address twice — once for shipping, once for billing — and three of them abandoned checkout at that step."

### Humble-brag framing

"I had the unique opportunity to..." "I was fortunate to lead..." "This project challenged me to grow as a designer." The false modesty is its own tell.

**Fix:** State what you did, plainly. "I led the redesign of the checkout flow" needs no frame.

### Retrospective certainty

Every decision is narrated as though the outcome was known at the time. "We knew that simplifying the navigation would improve discoverability." You didn't know. You hypothesized, tested, and found out.

**Fix:** Narrate the uncertainty. "We thought simplifying the navigation would help discoverability. It did for new users, but returning users couldn't find features they'd used before. We added a search bar as a fallback."
