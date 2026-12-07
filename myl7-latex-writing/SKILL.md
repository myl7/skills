---
name: myl7-latex-writing
description: Write and edit LaTeX prose with one sentence per source line. Also use for formatting existing prose while preserving its text and paragraph boundaries.
---

# Write LaTeX prose one sentence per line

Write each complete sentence on one source line, starting at column zero.
Keep long sentences on one line and separate paragraphs with one blank line.
Use the same layout in abstracts, captions, footnotes, and list items.

Keep an opening command with its text and a closing brace with the text it closes.

```tex
\caption{The bars show median latency.
The error bars show the interquartile range.}
```

Read the whole sentence, including its citations and inline math, before choosing the line break.
The same abbreviation can occur inside a sentence or at its end:

```tex
We follow Smith et al. in the first trial.
The second trial reproduces the result of Smith et al.
Both trials use the same inputs.
```

Keep table rows intact and preserve the layout of display math, code, and comments.

If the user asks to change only the layout of existing text, follow [Reformat existing prose](references/reformat.md).
That procedure also checks that the text matches the original.
