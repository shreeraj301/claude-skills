# Source formats

The parser accepts UTF-8 only, preserves spoken text in each parsed turn, and stores the original file basename and SHA-256. A turn ID uses basename plus ordinal. Keep original files unchanged; --source-dir reparses matching content and confirms original bytes before verification. Duplicate filenames are rejected. Line numbers refer to physical text lines, except CSV uses the ending line of the record.

| Source | Example | Handling |
| --- | --- | --- |
| WebVTT (including Teams and Zoom VTT) | time cue 00:00:03.000 --> 00:00:06.000 followed by &lt;v Rina&gt;I kept it. | Decode supported WebVTT inline tags and escape syntax; split explicit voice spans inside a cue. |
| SRT | numeric index, 00:00:03,000 --> 00:00:06,000, then Rina: I kept it. | Split labelled voices inside a cue. An unlabeled caption remains speaker unknown. |
| Zoom plain chat log | 00:00:03 From Rina to Everyone: I kept it. | Keep speaker and timestamp; treat it as chat text only when authorised. |
| Google Meet, Otter, Zoom plain speaker export | Rina 00:00:03 on a heading line, then I kept it. | Import known heading patterns or export to speaker-labelled text/VTT first. DOCX and arbitrary product templates are not accepted directly. |
| Dovetail or other CSV | speaker,text,timestamp then Rina,I kept it.,00:00:03 | Column aliases supported: speaker/participant/name/voice/speaker_name, text/transcript/quote/content/utterance/excerpt, timestamp/time/start/start_time/start_ms. |
| Labelled text | P03 [00:12:31]: I kept it. | Use the timestamp or line; Name: plain text is a line-based turn. |
| Notes or Granola summaries | Rina: follow up on pricing. | Use --notes (Markdown sources are automatically notes). Notes can be navigable but cannot verify a verbatim quote. |

For unusual exporter formats, transform to supported text using an explicit mapping and retain the original. Parse warning messages and review unknown or duplicate display labels; do not assign speaker labels from guesswork. Subtitle boundaries limit matching; split words across independently timed cues do not verify as one turn. Audio/vision, DOCX and translated text are not independently audited.

Roster CSV: participant_id,speaker,segment,interviewer (true/false). Repeat a participant ID to list aliases across sessions, or use pipe-separated segments. Explicit roster entries without transcript turns still belong to the denominator. Source references: [W3C WebVTT](https://www.w3.org/TR/webvtt1/), [Otter export formats](https://help.otter.ai/hc/en-us/articles/360047733634-Export-conversations).
