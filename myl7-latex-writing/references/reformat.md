# Reformat existing prose without changing the text

1. Save a separate snapshot of the current file, including uncommitted edits.
2. Read each paragraph in the requested passage. Put each sentence on its own source line. Join lines that wrap a single sentence and split lines that contain several. Keep the words, punctuation, citations, and paragraph boundaries in place.
3. Read the resulting passage against the original. Check each break in context. Preserve layout inside display equations, table rows, comments, macro definitions, and literal text. Inline math and commands can remain on the same line as the sentence that contains them.
4. Compare the final file with the saved snapshot using the command below. Require exit status zero. Report the line-count change and any sentence boundaries that still need the author's judgment.

Run the command from the skill directory:

```sh
python3 scripts/split_sentences.py --verify-against /path/to/original.tex /path/to/formatted.tex
```

This check compares the text after normalizing spaces and line endings, the positions of blank lines, and the presence of a final newline.
