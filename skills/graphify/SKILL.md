---
name: graphify
description: Build or query a knowledge graph for a user-approved codebase, project documents, or repository with Graphify. Use when the user requests Graphify, code architecture/dependency maps, or cross-document relationships. Prefer a local, read-only approach and avoid automatic installations, scanning private school data, or external uploads.
---
# Graphify — ChatGPT safe integration

Official source: https://github.com/Graphify-Labs/graphify (Apache-2.0). Documentation: https://docs.graphify.com. This is an independently written safety-focused integration guide, not a bundled copy of the full CLI.

1. Confirm the exact folder or public repository and whether a graph already exists in graphify-out/graph.json. Prefer existing graphs and targeted searches for simple questions.
2. Exclude credentials, student records, special-education or health data, school internal documents and private photos unless explicit scope and authorized processing are established. Never send sensitive data to external model providers or cloud storage.
3. Check whether the trusted Graphify CLI is already installed (command -v graphify, graphify --version, graphify --help). If absent, explain that the package is graphifyy and official instructions recommend uv tool install graphifyy. Do not install or update automatically; ask before executing third-party code, after checking release and dependencies. Do not use --break-system-packages.
4. For an approved local code-only corpus, inspect documented commands for that version and run the documented local graph build workflow. Keep outputs in the approved project folder. For docs/PDF/images, confirm the semantic processing destination and cost before sending content anywhere; prefer in-session extraction with authorized tools. If the CLI is absent, offer a manual dependency graph using local source inspection and distinguish this alternative from Graphify output.
5. Use graphify query, graphify path and graphify explain only if supported by the installed version. Confirm important findings against original source files; mark inferred relationships.
6. Return graph.html, graph.json and GRAPH_REPORT.md when actually generated, with scope and limitations. Do not enable hooks, watch, MCP, cloud sync, database push, or remote deployment without distinct approval.
