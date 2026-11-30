# Interview targets

Six things AI-written case studies leave out. The interview is done when each target has at least one specific, concrete answer. A vague answer is a **deflection**: push past it with the follow-ups.

## 1. Real constraints

What was actually limiting the work: time, money, headcount, tech debt, org politics, missing data, skill gaps on the team, dependencies on other teams. Not "we had to balance user needs with business goals." The specific walls the project hit.

**Deflections to push past:**
- "We had tight timelines" → How tight? What was the deadline, who set it, what fell off?
- "Resources were limited" → How many people? What roles were missing? Who covered the gap?
- "We had to work within existing systems" → Which systems? What could they not do? What workaround did you build?

**A good answer sounds like:**
> "We had 6 weeks, one engineer, and the design system hadn't been updated in 2 years. The API couldn't return paginated results so we had to load everything at once and fake pagination on the client."

## 2. What was cut and why

Features, flows, research, polish that was on the table and got dropped. What you wanted to do but didn't. Who made the call. Whether you agreed.

**Deflections to push past:**
- "We scoped the MVP to focus on core features" → What specifically was cut? What would you have kept if you had more time?
- "We prioritized based on user needs" → Which needs won? Which lost? Says who?
- "Some ideas didn't make it past ideation" → Name one. Why not?

**A good answer sounds like:**
> "We cut the comparison view because the PM wanted onboarding shipped first. I argued comparison would reduce support tickets more, but we didn't have the data to prove it. I still think I was right."

## 3. Who disagreed and how it got resolved

Disagreements with PMs, engineers, stakeholders, other designers, users. How it played out. Who gave ground and why. Whether the resolution was a compromise, a hierarchy call, or someone being convinced.

**Deflections to push past:**
- "We aligned as a team through discussion" → About what? Who was on which side? What did each side want?
- "Stakeholders had different priorities" → Which stakeholders? What did they want? Who won?
- "We iterated based on feedback" → Whose feedback? What did they say? What changed because of it?

**A good answer sounds like:**
> "The head of product wanted a dashboard. I wanted a single-screen summary. We tested both with 5 users and 4 of them ignored the dashboard tabs entirely. He accepted that but asked for the dashboard as a phase-2 option, which we never built."

## 4. What failed or was a dead end

Approaches tried and abandoned, research that showed the opposite of what you expected, prototypes that tested badly, designs that shipped and underperformed, technical solutions that didn't scale. Not "we learned from early testing." What specifically went wrong.

**Deflections to push past:**
- "Early iterations didn't test well" → What did you test? What happened? What did participants actually do or say?
- "We learned from our mistakes" → Name one. What was the mistake? What was the cost of making it?
- "Some approaches didn't work out" → Which one? How far did you get before you stopped? What replaced it?

**A good answer sounds like:**
> "I spent a week on a card-based layout because I'd seen it work on a competitor. In testing, 3 of 5 participants tried to swipe the cards on desktop. We scrapped it and went with a simple list. That week was gone."

## 5. Decisions you'd still defend

The hard calls that worked, or that you still believe in even if they didn't produce measurable results yet. What made you confident. What you'd say to someone who questioned the choice now.

**Deflections to push past:**
- "We made data-driven decisions" → Which data? What did it show? What would you have done without it?
- "The final design addressed user needs" → Pick one decision. Why that way and not another? What was the trade-off?

**A good answer sounds like:**
> "I pushed for a single text input instead of a multi-step form. Engineering said it was harder to validate. I'd still defend it because our users were filling this out on their phones between meetings, and every extra tap was a drop-off."

## 6. What you'd do differently

Regrets, in hindsight. Not "I'd do more research." What specific thing, if you could rewind, would you change? This one is fragile: people either give a platitude or feel exposed. Start with "Looking back, is there anything you'd change about how you handled X?" where X is a specific moment from the interview.

**Deflections to push past:**
- "I'd do more user research" → More of what kind? At what stage? What question would you answer?
- "I'd involve stakeholders earlier" → Which stakeholders? What would have changed if you had?
- "I'd spend more time on the design system" → What broke because you didn't?

**A good answer sounds like:**
> "I should have pushed back on the 6-week timeline. We shipped on time but skipped the accessibility audit, and two months later we had to retrofit every component. It took longer than doing it right the first time would have."

## When the honest answer is none

Some projects don't have one of these: a solo student project has no team disagreement, a two-week build may have had nothing cut. Pushing anyway teaches the user to invent a story, which is the exact thing this skill exists to stop.

Before accepting "none", ask the substitute probe once. It looks for the same tension in a form that does exist on small or solo projects.

| Target | "None" sounds like | Substitute probe |
| --- | --- | --- |
| 1. Constraints | "No real limits, it was my own project" | "What did you not know how to do when you started, and how did you get around it?" Time, skill and tools count. |
| 2. What was cut | "I built everything I planned" | "What's still rough in the version you'd show today? What did you consider and decide not to try?" |
| 3. Disagreement | "I worked alone" | "Who pushed back on it: a tutor, a reviewer, a test participant, a friend? Or which of your own early ideas did you argue yourself out of?" |
| 4. Failure | "It all worked" | "Which version did you throw away? What took longer than you expected, and why?" |
| 5. Defended decision | "Nothing controversial" | "Which choice would someone else have made differently? Why didn't you?" |
| 6. Do differently | "Nothing" | Ask about a specific moment from earlier answers: "When X happened, would you handle it the same way now?" |

If the probe still gets an honest none, record the target as `None, confirmed` in your notes and move on. In the case study, leave that section out rather than padding it. A short, true case study beats a full, invented one.
