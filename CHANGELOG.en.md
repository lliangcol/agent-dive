# Changelog

This project uses a simplified Keep a Changelog style to record visible changes for users and contributors.

## Unreleased

### Added

- The first batch of AI Agent project deep dive, diagrams, learning tasks and learning notes skeleton.
- Ponytail project analysis, evidence, diagrams, learning tasks, and progress records.
- `scripts/check-agent-dive.py` Content consistency check.
- Six Python teaching examples covering an Agent Loop, an SDK tool loop, tool registration and concurrency, RAG, and MCP-style calls.
- GitHub open source community files, Issue/PR templates and CI verification configurations.

### Changed

- Adjusted the repository license from placeholder to the official MIT License.
- Hardened project checks for top-level JSON types, source commits, progress states, Markdown fences, English index coverage, project counts, and unindexed directories.
- Replaced `eval()` in the MCP example calculator with an AST allowlist and added Anthropic tool-error `is_error` semantics plus non-`tool_use` stop handling.
- Synchronized Chinese and English entry documents, example status, and current metrics; fixed unclosed code fences and missing final newlines.

### Notes

- Most of the current samples are in the `analyzing` state. The generated document should not be considered as completed operational verification without `evidence.md` evidence.
