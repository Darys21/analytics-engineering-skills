# Workflow Catalog

This document is the master index of agent workflows. Each row is a repeatable
task the agent knows how to perform. Use it to discover the right workflow
for a job, to understand what inputs are required, and to see how workflows
compose into larger pipelines.

> New workflows should be added to both this table and to `SKILL.md` so the
> agent can discover them. Workflow ideas that are not yet written live in
> `docs/roadmap-workflows.md`, not as placeholder files in `workflows/`.

## Workflow Table

| File | Purpose |
|---|---|
| `workflows/grill.md` | Resolve stakeholder ambiguity before producing any deliverable: decision problem, success metrics, grain, constraints. Mandatory entry point for ambiguous requests. |
| `workflows/business-analysis.md` | Translate a signed-off GRILL output into a scoped decision problem with KPIs, dimensions, grain, baselines, and actionability thresholds. |
| `workflows/data-discovery.md` | Explore sources (schema, profiling, lineage, freshness, grain) to build a fact base before modeling or analysis. |
| `workflows/data-quality.md` | Measurable quality across completeness, uniqueness, validity, consistency, accuracy, timeliness, plus reconciliation between sources. |
| `workflows/data-modeling.md` | Dimensional modeling: facts, dimensions, grain, SCD strategy, conformed keys, semantic design. |
| `workflows/analytics-engineering.md` | End-to-end medallion implementation (Bronze → Silver → Gold → Marts) with contracts, tests, CI/CD, observability. |
| `workflows/sql-analysis.md` | Correct, readable, join-safe, performant SQL across dialects. |
| `workflows/python-analysis.md` | Production-grade Python data code: structured, tested, reproducible, secrets-safe. |
| `workflows/dax-analysis.md` | Correct, debuggable, performant DAX for Power BI / Analysis Services / Fabric semantic models. |
| `workflows/tmdl-analysis.md` | Design, review, and maintain TMDL semantic models: organized, described, source-controlled, deployable. |
| `workflows/statistics.md` | Rigorous statistical inference for analytics decisions, with explicit causal-inference limits. |
| `workflows/data-science.md` | Decide whether ML is justified, then produce a validated, interpretable, monitored model. Baselines first. |
| `workflows/visualization.md` | Translate findings into clear, audience-appropriate visual communication. |
| `workflows/dashboard-ux.md` | Design a dashboard as a decision interface: hierarchy, Context → KPI → Diagnosis → Detail → Action. |
| `workflows/pipeline.md` | Design, implement, and operate analytical data pipelines: predictable, observable, recoverable. |
| `workflows/diagnose.md` | Separate symptoms from root causes in analytical, pipeline, query, measure, or dashboard problems. |
| `workflows/optimize.md` | Improve performance (time, cost, resources) of SQL, DAX, semantic models, Python, or pipelines against a baseline. |
| `workflows/review.md` | Audit an analytical deliverable across business, data, logic, engineering, performance, security, UX, and operations. |
| `workflows/delivery.md` | Controlled delivery: version control, validation gates, deployment, rollback, documentation, handover. |

## Composing Workflows: Example Pipelines

The table above describes atomic workflows. In practice the agent will chain
them into larger jobs. These are typical compositions — not hard-coded, but
worth knowing about so that references can be shared.

### Pipeline A: Onboard a New Source

```
workflows/data-discovery.md   ──► profile report + lineage
workflows/data-quality.md     ──► quality baseline + thresholds
workflows/analytics-engineering.md ──► staging/mart models + contracts
workflows/review.md           ──► pre-merge review
```

### Pipeline B: Build a Star Schema + Semantic Model

```
workflows/grill.md ──► workflows/business-analysis.md
workflows/data-modeling.md    ──► facts/dimensions, grain, SCD decisions
workflows/sql-analysis.md     ──► validated model SQL
workflows/tmdl-analysis.md    ──► semantic model
workflows/dax-analysis.md     ──► measures
workflows/data-quality.md     ──► reconciliation source → mart
workflows/review.md           ──► final audit
```

### Pipeline C: Review a PR Touching the Semantic Layer

```
workflows/review.md
 ├─ workflows/sql-analysis.md   (model SQL)
 ├─ workflows/tmdl-analysis.md  (semantic model structure)
 └─ workflows/dax-analysis.md   (measures)
```

## Adding a New Workflow

1. Copy `templates/workflow_template.md` and fill every mandatory section.
2. Give it a stable, descriptive kebab-case filename.
3. Add a row to the table above.
4. Add a routing entry to `SKILL.md` so the agent can discover it.
5. Add at least one evaluation case in `evals/evals.json`.
6. Run `python3 scripts/validate_project.py --strict` and open the PR.

The full step-by-step walkthrough with examples is in
`docs/contribution-guide.md`.
