---
name: omniroute
description: Review, plan, or troubleshoot the OmniRoute model gateway, routing, model selection, usage, budget, and health checks. Use on explicit OmniRoute requests. This is a safety-focused operating guide for an existing authorized deployment, not an installed server or model provider.
---
# OmniRoute — safe operator guide

Upstream: https://github.com/cheaper-inference/OmniRoute (formerly diegosouzapw/OmniRoute). Existing local catalog: https://github.com/hsiang0422-star/claude-skills (cli-* and omni-* skills).

- Establish whether user wants planning, configuration review, or an operation on an existing deployment. Determine target environment and version. Consult upstream docs and the corresponding existing skill for that version.
- If the CLI exists, check omniroute --version and its help; if no authorized endpoint or CLI exists, give a plan only. Do not install a server, open a network tunnel, configure autostart, or change the ChatGPT model backend.
- For authorized read-only tasks, inspect health, model inventory, routing policy, and aggregate usage through documented endpoints; never print tokens, session cookies, API keys, request bodies, or sensitive school data.
- Ask explicitly before any changes to providers, keys, proxy, routes, budgets, retention, cloud backups, webhooks, or configuration; show expected cost and data destination. Never disable authentication, expose public ports, or transmit student/personal information or confidential school records.
- Use synthetic text for testing; do not send real credentials in chat or command arguments. Do not route ChatGPT traffic through the service.
- Report what is verified, what needs server setup, and any unresolved security implications. This guide contains no scripts or executable service.
