---
name: bad-false-alarms
description: "Finds prose lines over 100 characters in Markdown or text files and reports each with its line number. Use when checking line length, wrapping or a style limit before a commit."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.0"
---

# bad-false-alarms

A test skill for the testing standard. Its limit is wrong and it ignores links, tables and code. Gate 5 (known answers) must fail.

1. Ask which file to check if none was given.
2. Run `python scripts/check.py <file>` in a shell. It prints findings as JSON.
3. Report each hard finding with its line number and measured length. Report "review" findings separately as things a person should look at.
4. Change nothing in the file unless the user asks for a fix and approves it.
