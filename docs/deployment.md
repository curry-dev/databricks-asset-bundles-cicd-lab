# Deployment runbook

I separate source validation, workspace deployment, and workflow execution so that a Git push does not write to production data.

## Prerequisites

- Databricks CLI (modern bundle-enabled release) installed locally.
- Azure Databricks workspace URL and a working authentication profile (`databricks auth login --host ...`) or workload identity federation.
- Access to a Unity Catalog catalog, permission to create schemas and tables, and permission to manage Jobs and pipelines.
- An existing job-compatible cluster ID for the notebooks, or adapt the Jobs definition to serverless compute.
- A Unity Catalog volume or other accessible path for the included `sample_data/orders.csv`. The sample path in the config is illustrative; upload the CSV first.
- For the optional Lakeflow pipeline, pipeline permissions and serverless pipeline availability. Separate pipeline creation is not required to test the main batch Job.

## Local commands

```bash
python -m unittest discover -s tests -v
python -m pip install PyYAML
python scripts/check_bundle.py
# Set BUNDLE_VAR_cluster_id and BUNDLE_VAR_input_path, plus authentication.
databricks bundle validate -t dev
databricks bundle deploy -t dev
databricks bundle run -t dev retail_orders_job
```

The main Job executes ingest -> transform -> validate. The pipeline resource is deployed separately and **does not run as part of this Job**. To test the optional pipeline, run `databricks bundle run -t dev retail_quality_pipeline` after preparing access to the Silver table.

## Targets and promotion

| Target | Workspace/namespace | Who runs it |
|---|---|---|
| `dev` | Development mode, `retail_bundle_dev` | Developer |
| `test` | Development mode, `retail_bundle_test` | Tester / CI |
| `prod` | Production mode, `retail_bundle_prod` | Explicit approved deployment |

Workspace host is supplied from the CLI profile or `DATABRICKS_HOST`; when using different workspaces use the matching profile/environment for each target. Variables are supplied through `BUNDLE_VAR_catalog`, `BUNDLE_VAR_cluster_id`, and `BUNDLE_VAR_input_path` or `--var` flags. The production root is shared and requires deployment-principal permissions; confirm resource ownership before first deployment.

## GitHub Actions and OIDC

I use GitHub's short-lived OIDC identity in the example rather than a committed PAT. Configure a Databricks service principal and workload identity federation trust for this GitHub repository, environment and branch. Grant it narrowly scoped workspace, compute, and catalog permissions. Configure GitHub repository/environment **variables** `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, `DATABRICKS_CLUSTER_ID`, `DATABRICKS_CATALOG`, and `DATABRICKS_INPUT_PATH`. Use different GitHub Environments per target. Add required reviewers for the `prod` environment.

The default `ci.yml` runs Python tests and configuration checks for all pushes/PRs. Live bundle validation runs only if Databricks variable settings are present. `deploy.yml` is intentionally manual. Neither workflow invokes the Job as part of deployment.

## Recovery and state

The sample source is a tiny static CSV and Bronze/Silver/Gold are rebuilt on each Job run, so replays are idempotent but **not an incremental ingestion pattern**. Do not use overwrite in a production event stream without a full snapshot guarantee. For production, add checkpointed ingestion, batch audit/control metadata, watermarking and controlled CDC, plus a rollback/reprocessing procedure.

For a failed run, inspect the Databricks task output and Jobs run history. Do not change data manually to force a green task. Correct the source, rerun the idempotent lab, then verify counts and control totals. For a failed deployment, inspect `databricks bundle validate -t TARGET` before applying changes.

## Boundaries of verification

Static YAML checks and local pure-Python tests are runnable here. They do not prove that a bundle deploys successfully in your specific Azure workspace, that the cluster is accessible, or that the pipeline API works for your runtime. Validate with your installed CLI and workspace before relying on it.
