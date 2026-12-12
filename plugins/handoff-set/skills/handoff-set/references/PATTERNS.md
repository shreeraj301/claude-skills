# Source candidates

| Pattern | Inspect before classifying |
| --- | --- |
| Hardcoded arrays, fixtures, faker, mock names or MSW | Does the app consume this as mock data or is it a deliberate static list? Save source line, type and sample. |
| Promise delays, random failures and localStorage | Who owns this simulated behavior? Mark MOCK or document deliberate local persistence. |
| fetch, Axios, SWR, React Query, server actions, Supabase and Firebase | A client call can still target a mock. Trace ownership; record method, route and contract without secrets. |
| Empty handler, console.log, sentinel link, TODO | Candidate DEAD_CONTROL or intentional STUB; confirm or document as unfinished. |
| Loading, error, offline or permission branches | Candidate BUILT state; require a repeatable trigger and visible evidence. |
| CSS transitions, Web Animations, GSAP | Record trigger, values, duration, easing, delay and reduced-motion behavior. |

Static mode does not establish reachability, behavior, measured tokens, or spec pass. Source scan omits literal candidate content to reduce incidental disclosure. Before allowlisting even a loopback GET, confirm the local dev server will not relay or mutate real services.
