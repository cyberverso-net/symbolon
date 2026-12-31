# Writing style guide

These rules apply to everything written in the project: documentation, comments, issues, pull requests, commit messages and release notes.

## Language

- British English: *licence* (noun) and *license* (verb), *organisation*, *behaviour*, *serialise*, *initialise*.
- Technical but plain. Use the exact term from the standard (*Holder*, *Verifier*, *SessionTranscript*), and explain it the first time it appears in a document if the reader may not know it.
- No marketing language: avoid words such as *powerful*, *seamless*, *cutting-edge*, *robust* (unless describing a tested property).
- No emoji.

## Sentences and structure

- Lead with the point. The first sentence of a document or section states what it is for or what it concludes.
- Short sentences, ideally under 25 words. One idea per sentence.
- Active voice: "The verifier rejects…" rather than "…is rejected by the verifier".
- Use commas or full stops rather than long dashes.
- Use tables for comparisons and reference material, numbered lists for sequences, and bullets only for genuinely parallel items.
- State numbers with units, and dates in ISO 8601 format (2026-10-22).

## Substance

- A document says who it is for and what it is for in its first sentences. A section with nothing to say is removed, not filled.
- Every statement about the code, a number, a version or another project is checked against its source when it is written. Nothing is stated from memory.
- A document describes the current state. How it came to be belongs in the decision records and the changelog, not in dated paragraphs.
- A fact is stated in one document. Other documents link to it.
- A comment says why the code is as it is. It does not repeat what the code does, and it does not tell the history of a change.
- No summary that repeats the text above it, and no sentence that only announces what follows.
- A sentence that could be removed without loss is removed.

## Referencing standards

Cite standards by number and clause: "OpenID4VP 1.0, Appendix B.2.6" and "ISO/IEC 18013-5:2021, 9.1.5.1". Name the version when the difference matters. Link to the publicly available text where one exists.

## Package headers

- Package headers state the proof status honestly: proved, tested, trusted, and cite the records they implement.

## Commit messages, issues and pull requests

- Commit summary: imperative mood, at most 72 characters, no trailing full stop ("Add a check for broken links").
- Body: why the change was made, wrapped at 72 characters.
- Issue and pull request titles follow the same form as commit summaries.
- Content is factual and self-contained; a reader should not need any other conversation to understand it.
