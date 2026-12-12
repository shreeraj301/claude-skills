---
name: bad-never-triggers
description: "Helps with text files."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.0"
---

# bad-never-triggers

A test skill for the testing standard. Its description says nothing about when to use it. Gate 3 (triggering) must fail.

1. Ask which file to check if none was given.
2. Run `python scripts/check.py <file>` in a shell. It prints findings as JSON.
3. Report each hard finding with its line number and measured length. Report "review" findings separately as things a person should look at.
4. Change nothing in the file unless the user asks for a fix and approves it.
