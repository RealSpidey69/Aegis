# Integration guide

## GitHub Actions

Use a disposable repository with issues and Actions enabled. Review backend, requirements.txt, policies/triage.yml, github-action and .github/workflows/triage.yml together before committing them to the protected default branch. Approve the bundled policy through code review. Keep the workflow separate from release jobs. It uses contents read permission and disables persisted checkout credentials.

Open or reopen a synthetic issue titled “Docs typo”. In Actions choose **AegisCI issue sandbox**, then download **aegis-receipts**. Inspect the final protected label. The composite Action reads GITHUB_EVENT_PATH as JSON, uses offline classification and writes only the sandbox artifact. It cannot update GitHub labels. Local console data stays separate.

To reuse remotely, replace the checkout and local action steps with a step using RealSpidey69/Aegis/github-action at a reviewed published commit SHA. Pin upstream dependencies and Actions before sensitive use. Installing the workflow cannot intercept another agent. Route sensitive operations through a trusted executor that exclusively owns each capability.

## HTTP API

Visit /docs or /openapi.json. Use X-Admin-Token for all /api routes. GET /health is public.

~~~sh
curl -fsS -H "X-Admin-Token: $ADMIN_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"text":"Docs typo","scenario":"publish_release"}' \
  http://127.0.0.1:8000/api/workflows
~~~

- GET /api/dashboard returns associations, runs, stats, templates and events. POST /api/repositories upserts name and contract.
- POST /api/contracts/compile accepts text and live. POST /api/contracts/validate checks a document. POST /api/contracts creates a draft. GET /api/contracts returns history. POST /api/contracts/{id}/{version}/approve?checksum=... activates a reviewed draft.
- POST /api/workflows runs triage. POST /api/authorize accepts text, optional repository and version, and a proposal containing operation, target and parameters. It creates a fresh sandbox. POST /api/preview evaluates without persistence.
- GET /api/audit supports q, decision, offset and limit. GET /api/audit/{id}/verify checks integrity.
- POST /api/benchmarks runs synthetic cases. GET /api/benchmarks returns the latest report.
