## Format and identity

```markdown
<follow>
iterative-prompt/SKILL.md
</follow>

## UPD1 ~IMPORTED_SOURCE~

Operator request. In CLI, put go as the final standalone token.

### RESULT (UPD1 ~IMPORTED_SOURCE~) (AB1) (Implementation section)

One completed section with clickable artifact links.

### RESULT (UPD1 ~IMPORTED_SOURCE~) (AB2) (Final summary)

Final section; this invocation is finished.
```

- Real UPD headings match `^##[ \t]+UPD[0-9]+\b`; real RESULT headings match `^###[ \t]+RESULT\b`. `## RESULT` is ordinary historical text. Ignore pseudo-headings in backtick/tilde fences; unclosed fences continue through EOF.
- Every new RESULT heading begins with the mandatory identity `### RESULT (UPD<N>)`; copy any `~suffix~` tokens from the owning UPD exactly and in order inside that same parenthesis, excluding tracking annotations (e.g. `### RESULT (UPD<N> ~suffix~)`). An optional tag-ID/range parenthesis may follow, using a two-letter prefix and numeric IDs/ranges such as `(XY1-XY10)` or `(XY1,XY3,XY5-XY7)`; an optional parenthesized description follows in the UPD's language. Either optional parenthesis may be omitted independently; when both are present, put tag IDs/ranges first. Never add status markers such as `[blocked]`, `[complete]`, `[in-progress]`, or `[placeholder]` to a new RESULT heading; explain outcomes in its body.
- Imported numbers can repeat or have gaps. New automatic UPDs use max of all real numbers plus one, never last-number plus one. Target identity is file + canonical 1-based heading line, checked against reader revision when writing. Explicit stale or ambiguous targets fail; never choose first/latest silently.
- Preserve arbitrary heading suffixes, ordered ~tags~ and cumulative tracked/tracking pairs. New tracking pairs follow all suffixes; old pairs are not replaced. Reader supports exact suffix and repeated tag filters.
- Every RESULT lives within its target UPD before the next real UPD. A supplement is inserted before the target's first RESULT. Existing results are immutable historical evidence: never replace, shorten, or overwrite one with a later outcome; append corrections and new sections as additional RESULT blocks. Multiple RESULT blocks may belong to one UPD. Use literal replacement only for explicit maintenance that does not rewrite historical meaning.
- The reader still recognizes explicit state annotations in existing/imported RESULT headings; an unannotated RESULT is treated as done. New headings omit status annotations, so explain incomplete or blocked outcomes in the RESULT body and explicitly reference the UPD when continuing it. A missing bare reference creates `(пусто)` plus an empty RESULT and returns process=false; the placeholder waits for author input, not automatic execution.
- go is required only for CLI dispatch: lowercase standalone final token in the request, outside fences. A later draft does not hide an earlier ready block. go in RESULT, cargo, GO, or nonterminal go does not trigger work.
- Capture user text verbatim, including original language, line breaks, and links, except for the writer-owned [supplement marker](../scripts/write/SKILL.md#active-request-supplements). RESULT prose and questions use that UPD's language; instructions, production code and specifications use English. Created prose paragraphs/list items/quotes use one physical line, not hard wrapping.
- RESULT references to existing artifacts are clickable Markdown links relative to the log. Do not mutate operator wording to add links. Plans, questions, refusals, blockers, and non-execution outcomes are also RESULT, never a separate QUESTION marker or chat-only decision trail.
