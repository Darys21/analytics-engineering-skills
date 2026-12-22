# Roadmap — Envisioned Workflows

This document records workflow ideas that were once present in `workflows/`
as placeholder stubs. The stubs were removed so that every file in
`workflows/` is a real, executable procedure; the intentions are kept here
instead. Until a workflow below is written in full (following
`templates/workflow_template.md`, added to the routing table in `SKILL.md`,
covered by at least one eval case, and passing
`scripts/validate_project.py --strict`), use the canonical workflow that
covers the need today.

| Envisioned workflow | Canonical workflow(s) covering it today |
|---|---|
| `backfill` — safely re-process a historical range | `workflows/pipeline.md` + `workflows/analytics-engineering.md` |
| `create-dax-measures` — implement DAX measures | `workflows/dax-analysis.md` |
| `create-staging-sql` — write staging transformation SQL | `workflows/analytics-engineering.md` + `workflows/sql-analysis.md` |
| `create-star-sql` — write dimension/fact SQL | `workflows/data-modeling.md` + `workflows/sql-analysis.md` |
| `create-tmdl-model` — author TMDL artifacts | `workflows/tmdl-analysis.md` + `workflows/dax-analysis.md` |
| `design-staging-schema` — define staging columns/types | `workflows/data-discovery.md` + `workflows/analytics-engineering.md` |
| `dimension-table-design` — design one dimension | `workflows/data-modeling.md` |
| `fact-table-design` — design one fact | `workflows/data-modeling.md` |
| `impact-analysis` — downstream impact of a change | `workflows/review.md` + `workflows/diagnose.md` |
| `new-contributor-onboarding` — first contribution walkthrough | `CONTRIBUTING.md` + `docs/contribution-guide.md` |
| `onboard-source-system` — bring a new source into staging | `workflows/data-discovery.md` + `workflows/data-quality.md` |
| `profile-source-data` — profile a raw/staged dataset | `workflows/data-discovery.md` + `scripts/quality_check.py` |
| `review-dax-measures` — structured DAX review | `workflows/dax-analysis.md` + `workflows/review.md` |
| `review-staging-sql` — structured staging SQL review | `workflows/sql-analysis.md` + `workflows/review.md` |
| `review-tmdl-model` — structural TMDL review | `workflows/tmdl-analysis.md` + `workflows/review.md` |
| `run-data-quality-checks` — run quality gates | `workflows/data-quality.md` + `scripts/quality_check.py` |
| `star-schema-design` — design a star schema | `workflows/data-modeling.md` |

A dedicated `reconciliation` workflow is also envisioned (source-to-mart
equality proof); today that need is covered by `workflows/data-quality.md`
and `references/reconciliation-matrix.md`.
