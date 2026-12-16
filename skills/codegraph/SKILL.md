---
name: codegraph
description: Analyze codebase structure, call paths, dependencies and change impact using CodeGraph from colbymchenry/codegraph, when a verified local CLI or MCP server is already available. Use for explicit CodeGraph requests or complex software architecture questions.
---
# CodeGraph — safe integration guide

Upstream: https://github.com/colbymchenry/codegraph (MIT). Documentation: https://colbymchenry.github.io/codegraph/. This independently written skill is not the CLI, MCP server, or official plugin. It works with an authorized existing installation; otherwise fall back to normal repository inspection and label that fallback.

## Analyze a project

1. Identify an explicitly approved repository or project folder. Do not scan home directories, school shared drives, student records, secrets, internal administrative documents or unrelated projects. Restrict the scan to relevant source code.
2. Check whether the CodeGraph CLI is already installed, using its version and help commands, or whether an authorized CodeGraph MCP connection is available. Check project index status. If absent, explain that the local CLI and per-project initialization are prerequisites; do not pretend they exist.
3. Prefer an existing local index. Use the documented CodeGraph explore tool or CLI to query a relevant symbol, file, caller/callee path, architectural dependency or change impact. Validate returned paths against the approved project and corroborate key results with actual source. Clearly label unresolved or inferred edges.
4. If a new index is needed, explain that CodeGraph creates a local .codegraph directory and may watch project changes. Get approval for the project scope before initiating an index. Never index sensitive school files or send code to unauthorized model services. Do not publish the index or add it to version control.
5. Report affected files and functions, source references and suggested tests; distinguish graph output from manual analysis.

## Setup safety

The official project offers platform-specific binaries and a separate interactive agent installer. Verify a pinned release, its SHA-256 checksum and build attestation before executing anything. Do not pipe remote scripts straight into a shell; do not automatically install/upgrade packages, configure hooks, auto-allow permissions, open ports, modify global agent configuration, or launch services. For a separately authorized deployment, review the affected configuration and limit it to the named agent and project. Disable telemetry and update checking via documented controls; the official installer defaults to anonymous telemetry on. See https://github.com/colbymchenry/codegraph/blob/main/TELEMETRY.md. Use synthetic/public source code for verification. No API keys, credentials, executable scripts or binaries are bundled in this skill.
