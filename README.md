# Retail Data CI/CD with Databricks Asset Bundles

![Architecture](assets/architecture.svg)

**Azure Databricks · Declarative Automation Bundles (formerly Databricks Asset Bundles) · Lakeflow Jobs · GitHub Actions · Unity Catalog**

I designed a small retail-data project to make Databricks deployments repeatable across development, testing, and production. Instead of editing jobs directly in the workspace, I keep the notebooks, Job graph, pipeline configuration, and deployment settings together in version control.

This repository is a **prepared implementation and local practice project**, not a record of an already-deployed Azure environment. I can run the local unit tests without a Databricks workspace; the actual bundle validate/deploy/run steps still require a configured Azure Databricks account.

## What I built

- A bundle entry point (`databricks.yml`) with separate `dev`, `test`, and `prod` targets and shared variables.
- A Lakeflow Job that ingests order events, builds current-order and customer-sales Delta tables, and blocks completion on reconciliation failures.
- A separate optional Lakeflow Declarative Pipeline that summarizes order quality by status.
- GitHub Actions for local tests and static checks; optional Databricks validation uses short-lived workload identity federation (OIDC). A second, **manual-only** workflow deploys a selected target.
- Original synthetic events with duplicate messages, a cancellation, and timestamp ties, plus a local reference model and repeatability tests.

## The workflow

| Stage | File | Why I use it |
| :--- | :--- | :--- |
| Bundle entry point | `databricks.yml` | Targets, variables and resource inclusion. |
| Job resource | `resources/job.yml` | Dependencies, parameter passing and compute selection. |
| Pipeline resource | `resources/pipeline.yml` | Optional declarative data-quality summary. |
| Ingest | `src/notebooks/01_ingest_orders.py` | Preserve a reproducible Bronze snapshot. |
| Transform | `src/notebooks/02_transform_orders.py` | Latest-event wins, cancellations excluded from sales. |
| Validate | `src/notebooks/03_validate_orders.py` | Block publish on duplicate IDs or mismatched totals. |
| Continuous integration | `.github/workflows/ci.yml` | Unit tests + YAML checks, optional CLI validation. |
| Deployment | `.github/workflows/deploy.yml` | Manually promote to a selected target with OIDC. |

### My model

I chose **order event time plus a source sequence number** to break ties in incoming events. Bronze retains the input snapshot, Silver selects the latest state per order, and Gold summarizes non-cancelled sales by customer. The dataset deliberately contains one duplicate and a same-timestamp correction so I can demonstrate why deterministic tie-breaking matters.

The main Job is a **full-refresh snapshot lab**, not a streaming pipeline. Re-running the same file does not multiply data; production CDC would require checkpointing and audit controls.

## Try it locally

I use only Python's standard library for the reference-model tests. The YAML structure check needs PyYAML.

```bash
python -m unittest discover -s tests -v
python -m pip install PyYAML
python scripts/check_bundle.py
```

The sample produces five distinct current orders, with one cancellation excluded from sales. The local model is intentionally small enough to inspect by hand.

## Deploy in Azure Databricks (not yet executed)

I would first upload `sample_data/orders.csv` into a Unity Catalog volume and configure the required workspace/catalog permissions, an existing cluster ID, and Databricks CLI authentication.

```bash
# Use a workspace URL / profile with the correct access; no secrets in this repo.
databricks auth login --host https://<YOUR-AZURE-DATABRICKS-WORKSPACE>

# Set BUNDLE_VAR_cluster_id, BUNDLE_VAR_input_path, BUNDLE_VAR_catalog.
databricks bundle validate --target dev
databricks bundle deploy --target dev
databricks bundle run --target dev retail_orders_job
```

For a higher environment, I would validate the bundle against its corresponding workspace identity and run the approval-controlled GitHub Actions deployment. The production workflow **does not run automatically** when I push to `main`.

See [deployment runbook](docs/deployment.md) for permissions, configuration, exact commands, and recovery. See [design decisions](docs/design-decisions.md) for the trade-offs behind the implementation.

## Repository structure

```text
.
├── .github/workflows/     # CI and manual OIDC deployment
├── assets/                # Architecture diagram
├── databricks.yml         # Bundle configuration and targets
├── resources/             # Job and optional pipeline
├── src/notebooks/         # Bronze, Silver/Gold and reconciliation
├── src/pipelines/         # Optional Lakeflow Declarative Pipeline
├── src/local/             # Cloud-independent reference implementation
├── sample_data/           # Synthetic CSV
├── scripts/               # Bundle syntax/path checks
├── tests/                 # Unit tests
└── docs/                  # Design and runbook
```

## Status and reproducibility

| Check | Status |
| :--- | :--- |
| Original sample data and reference-model unit tests | Included; tested locally |
| Python compilation, YAML parsing and file-path checks | Included; tested locally |
| Databricks CLI `bundle validate` | Requires CLI and workspace authentication; not executed here |
| Cloud deploy/run, Unity Catalog permissions and pipeline refresh | Not executed; verify in Azure |
| GitHub federated identity setup and target approval rules | Instructions supplied; not configured |

## Learning reference

I used the architectural topics from [Ansh Lamba's Databricks Asset Bundle full course](https://youtu.be/Yz0pTr7LYG4) to define the exercises. The sample data, repository organization, scripts, tests, and documentation here are my own practice examples, not a redistribution of the instructor's downloadable project. The current Databricks term is **Declarative Automation Bundles**, while the course uses **Databricks Asset Bundles**.
