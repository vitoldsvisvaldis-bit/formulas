# Project Corpus Archaeology

**Scanner:** 1.0.0  
**Root:** `/run/media/goldengc/old1/GGCWORKINGPLACE/PROJECTS`  
**Generated:** 2026-10-09T02:50:31.324187+00:00  
**Mode:** Read-only source analysis

## Summary

- Files seen: 112698
- Text files analyzed: 102929
- Source files analyzed: 44242
- Documents analyzed: 18248
- Markdown sections/headings: 337504
- Symbols extracted: 458927
- Relationships extracted: 660052
- Interface/contract candidates: 200000
- Mechanism file/category candidates: 221838
- Test files: 35883
- Git repositories discovered: 5
- Excluded directories: 42
- Files too large for text analysis: 6
- Read/parse errors: 0

## Reports

- `file_inventory.tsv` — file paths, sizes, types, hashes where text was analyzed, scan status.
- `project_summary.tsv` — first-level project-group inventory.
- `extension_summary.tsv` — file types and counts.
- `markdown_sections.tsv` — headings, section hierarchy, excerpts and source lines.
- `concept_candidates.tsv` — ranked architecture/mechanism/design heading candidates.
- `symbols.tsv` — classes, functions, interfaces, types, enums and Python imports.
- `relationships.tsv` — Markdown links, wikilinks, imports and includes, with resolution status.
- `interface_contracts.tsv` — HTTP routes, events, persistence, protocols, control and execution-boundary candidates.
- `mechanism_candidates.tsv` — ranked source/file candidates with matching terms and line evidence.
- `test_inventory.tsv` — likely test source files.
- `duplicate_candidates.tsv` — repeated hashes among analyzed text files.
- `git_repositories.tsv` — repository roots, commit identity, branch and sanitized remotes.
- `excluded_paths.tsv` — skipped dependency/build/cache directories.
- `too_large_files.tsv` — large files left for targeted review.
- `scan_errors.tsv` — file access and parsing errors.
- `summary.json` — machine-readable counts and provenance.

## Interpretation rules

Automated extraction does not prove that a mechanism is correct, active, or compatible.
Promote a finding only after reading its implementation, its callers, tests and the relevant
version history. Preserve facts, inferences, hypotheses and unresolved conflicts separately.

## Recommended next pass

Review `mechanism_candidates.tsv` by category, then trace each important mechanism through
its implementation, tests, callers, configuration, interfaces and failure paths. Keep the
historical corpus read-only; canonical adaptations belong in `SERVER 0001`.
