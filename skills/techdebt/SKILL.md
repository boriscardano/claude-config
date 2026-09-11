---
name: techdebt
description: Produce a read-only, prioritized technical-debt audit for a repository or specified focus area. Do not make changes unless the user separately asks.
---

# Audit technical debt

This is strictly read-only. Establish the repository root and requested scope, excluding generated, vendored, and migration files unless explicitly included. Identify recent churn hotspots and size the audit proportionately.

Use independent read-only reviews for correctness risks, structural complexity and duplication, dead code and stale markers, and security. Do not run tests. Include precise file:line references and tag every finding Critical, High, Medium, or Low. Inspect dependency health and infer likely coverage gaps from the source and test layout without executing the suite.

Deduplicate overlapping findings, preserve the highest severity, and prioritize impact and effort. Apply a minimality test to proposed remediation: prefer deletion, reuse, or a narrow local fix over a new abstraction.

Return a concise report with top quick wins, larger refactors worth planning, dependency and security concerns, coverage gaps, and low-value items not worth fixing. Do not create issues or edit code unless the user explicitly chooses a follow-up.
