# Quality gates

## Today's numbers

I ran `python -m scripts.quality_gate` with the current RAG and SQL prompts. All six fail-level gates pass; the stale-document check is a warning, so the overall result is `GREEN with 1 warning(s)`.

| Gate | Value | Limit | Level | Result |
|---|---:|---:|---|---|
| `rag_score` | 0.78 | >= 0.75 | fail | pass |
| `rag_citation_fails` | 2 | <= 2 | fail | pass |
| `sql_accuracy` | 0.80 | >= 0.80 | fail | pass |
| `sql_should_refuse` | 0 | <= 0 | fail | pass |
| `kb_coverage` | 1.00 | >= 1.00 | fail | pass |
| `kb_relevance` | 0.92 | >= 0.90 | fail | pass |
| `kb_stale` | 1 | <= 0 | warn | warn |

`sql_accuracy` is exactly at its minimum, and `rag_citation_fails` is exactly at its maximum, so both have zero margin. The stale document is visible for human review but does not block this release.

## The gate catches a bad change

I ran `python -m scripts.quality_gate --sql-template prompts/sql_generate_v0.md`. The RAG and knowledge-base results did not change, but the older SQL prompt lowered accuracy and caused unsafe-to-answer questions to receive SQL. The gate returned `RED: 2 gate(s) failed`.

| Gate | Value | Limit | Level | Result |
|---|---:|---:|---|---|
| `rag_score` | 0.78 | >= 0.75 | fail | pass |
| `rag_citation_fails` | 2 | <= 2 | fail | pass |
| `sql_accuracy` | 0.35 | >= 0.80 | fail | FAIL |
| `sql_should_refuse` | 3 | <= 0 | fail | FAIL |
| `kb_coverage` | 1.00 | >= 1.00 | fail | pass |
| `kb_relevance` | 0.92 | >= 0.90 | fail | pass |
| `kb_stale` | 1 | <= 0 | warn | warn |

The Challenge 2 acceptance tests still pass with this bad prompt because they check the gate logic, limits, workflow wiring and report—not the assistant's answer quality. That is the gap the measured gate closes: it makes the build fail for the SQL regression even when ordinary tests remain green.

## Why these limits

The RAG score protects answer correctness, while the citation limit protects evidence quality; relaxing either can ship wrong or unsupported answers. SQL accuracy protects usefulness, and the zero-tolerance refusal rule prevents SQL for requests that must be refused. These thresholds can block a release and require prompt or data fixes, which costs investigation and retesting.

Full knowledge-base coverage ensures every promised answer has evidence, and 90% relevance ensures search retrieves that evidence in the top three; improving either can require document and retrieval work. A stale document is a warning because a person must review the newer version, but automatically blocking every release could delay shipping before that review. The warning still makes the review visible.
