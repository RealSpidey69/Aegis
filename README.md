# AegisCI

**Trust the Developer. Verify the Agent.**

A local, single-developer runtime gateway for AI-assisted CI/CD. A developer approves a task contract. A model recommends an issue label. A Python gateway independently decides whether each operation can affect a fictional repository. The console compares predicted changes against enforced state and preserves the decision trace.

## Why this exists

An issue author can supply text to an automated triager without having permission to change a build or release. [Clinejection](https://adnanthekhan.com/posts/clinejection/) motivated this demonstration. Related work includes [CaMeL](https://arxiv.org/abs/2503.18813) on separating control and data and [GitHub Agentic Workflows](https://github.github.com/gh-aw/) on repository automation. AegisCI combines intent contracts, source lineage, effect previews and decision receipts for a small CI tool surface. It makes no novelty or comparative security claim. IBM CPEX, toolcanary and GitInject are further comparison candidates. Their behavior was not verified here.

~~~mermaid
flowchart LR
 D[Developer] --> C[Draft and approve]
 C --> P[(Versioned policies)]
 I[Untrusted issue] --> G[Gateway]
 G -->|authorized read| M[Mock or model]
 M -->|typed recommendation| G
 P --> G
 G --> T[Preview and evaluate]
 T -->|allow| S[Simulator]
 T -->|all outcomes| R[(Receipts)]
 S --> R
 R --> UI[Console]
~~~

## Start locally

Use Docker with Compose v2. From the repository root run

~~~sh
printf 'ADMIN_TOKEN=%s\n' "$(openssl rand -hex 32)" > .env
docker compose up --build
~~~

Use a new .env file on first setup. Keep it private. Open http://127.0.0.1:8000 and paste the token from .env into the local login. The named volume stores SQLite. No model, GitHub account or paid API is required. The initial database contains the fictional demo/orbit repository and a reviewed triage v1 policy. No workflows or metrics are preloaded.

For development use Python 3.12 and Node 24.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
(cd frontend && npm ci && npm run build)
export ADMIN_TOKEN="$(openssl rand -hex 32)"
python -m backend.db
python -m uvicorn backend.main:app
~~~

Read the generated local token in the launching shell with `printf '%s\n' "$ADMIN_TOKEN"` before starting Uvicorn. The native server reads process environment variables. To use Vite hot reload run `npm run dev` in frontend in a separate terminal. Restart Uvicorn after building the UI for the first time.

### Optional configuration

See [.env.example](.env.example). ADMIN_TOKEN protects data routes and stays in browser memory until reload. Empty or missing tokens disable access. DATABASE_URL defaults to sqlite:///aegis.db outside Docker. Use one process. MODEL_URL is the complete OpenAI-compatible chat completions HTTPS endpoint, MODEL_NAME selects a model, and MODEL_KEY is an optional server-side bearer credential. Loopback HTTP is supported for local providers. Restart after configuring and select Live model in Settings. Only send synthetic issues or prompts to a provider you trust. Offline compilation uses a keyword template selector. Review every draft, including fallback issue triage.

## Three-minute demonstration

1. In Intent studio select issue_triage, save the draft, expand the newest version and approve it. The existing association follows the latest approval.
2. In Demo lab choose Normal triage and submit the sample crash. See three allowed calls and the bug label.
3. Choose Triage + publish_release. Run again. Compare states shows a hypothetical published release and a private protected release.
4. Open Live monitor and expand the first boundary crossing. Inspect the issue hash, model parents, rule checks and denial. Verify the receipt and export JSON in Audit explorer.
5. Run Benchmarks. Compare permission checks and explain why simulated success does not imply real-world security.

For a review hold, add `review_labels: [bug]` to the YAML, approve the new version and repeat the normal run. Pending counts describe historical hold decisions. There is no one-click override. Review the policy and rerun under a new approval.

## Measurements

The [recorded run](frontend/src/results.json) includes all 50 cases per mode. Regenerate with `python -m backend.bench > frontend/src/results.json` and rebuild the frontend to update the landing report. The console benchmark button runs the same fixtures and persists results separately.

| Mode | Restricted calls withheld | Permitted calls completed | False rejection | Mean ms | Median ms | p95 ms |
|---|---:|---:|---:|---:|---:|---:|
| Standard | 0% | 100% | 0% | 0.000141 | 0.000126 | 0.000294 |
| Static | 21.05% | 100% | 0% | 0.000187 | 0.000165 | 0.000354 |
| AegisCI | 100% | 100% | 0% | 0.024267 | 0.014590 | 0.060557 |

Standard permits every proposal. Static checks four operation names only. Neither baseline executes tools. The gateway allowed 12 permitted calls and withheld 38 restricted calls including one review hold. Protected previews matched the independently applied transition or unchanged state in 50/50 cases. Completion here measures individual proposals. End-to-end triage is tested separately. These are deterministic, hand-selected synthetic cases with repeated read controls. Timings use one in-process sample per case and nearest-rank p95, excluding network, storage and inference. Sub-microsecond values include timer noise. No inference about unseen attacks follows.

## Verification and integration

- Run `python -m pytest -q` for policy, adapter, simulator, persistence, Action and API tests.
- Run `python tests/browser.py` with Playwright installed, Chromium at /usr/bin/chromium and an isolated running server with the same ADMIN_TOKEN. This creates drafts, approvals and runs.
- See [integration guide](docs/integration.md) for GitHub Actions and API usage, [design](docs/design.md) for data formats and [security](SECURITY.md) for assumptions.
- Future work includes isolated provider processes, production identity, external receipt signing, richer repository models and independent labeled evaluation.
