# Design decisions

I treat deployment configuration as code so that changing a notebook doesn't require manually rebuilding jobs in the UI. The root `databricks.yml` defines shared variables and target-specific behavior; separate YAML files define the Job and the optional Lakeflow Declarative Pipeline. That makes review diffs more manageable.

I keep `dev`, `test`, and `prod` logically separated by schema and deployment root; I don't claim the three targets are already provisioned. For an enterprise rollout, I would deploy to distinct Azure Databricks workspaces as well. I intentionally leave the workspace URL to Databricks authentication configuration instead of hardcoding a personal workspace or token.

I use an existing cluster to avoid claiming a universal serverless setup. A production rollout should use policy-controlled job compute or validated serverless availability, right-size costs, and enforce least-privilege workspace and catalog permissions.

I make the batch Job a three-stage chain: ingest, transform, then validate. The transformation orders events by `(event_at, event_seq)` to choose the latest state. The sample also has a deliberate duplicate and a timestamp tie so the test must exercise that logic. Cancellations remain visible in Silver but don't contribute to Gold sales.

I keep the declarative pipeline example separate because declarative refresh semantics differ from the batch Job; conflating the two would obscure the lesson about deploying multiple resource types in a bundle. The pipeline reads the Silver table after deployment and calculates quality metrics, but hasn't been run in a Databricks workspace.

I choose GitHub Actions OIDC instead of a PAT. CI runs local unit tests and configuration inspection without credentials, then optionally validates the Databricks bundle with a configured federated identity. Deployment is a separate manual workflow; production should require GitHub environment approval. No secrets are checked into the repository.

I deliberately use a full refresh for this small synthetic snapshot to keep the deployment exercise reproducible. This is a lab trade-off, not a recommended production pipeline pattern.
