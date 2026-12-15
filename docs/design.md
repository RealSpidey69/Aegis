# Gateway design

## Contract schema

Start with [triage.yml](../policies/triage.yml). The console parses YAML or JSON and submits typed JSON. Identifiers start with a lowercase letter and allow lowercase letters, digits, underscores and hyphens up to 48 characters. Issue triage supports read_issue, classify_issue, apply_approved_label and read_public_fixture. Code review, documentation review and test analysis are read-only public fixture templates. Only triage has a reasoning agent.

Allowed labels are a subset of bug, documentation and enhancement. Optional review_labels must be a subset of allowed_labels. Default policy must be deny and approval must be required. Each draft creates a version. Only the latest draft can be activated with its reviewed checksum. A new draft leaves the active pointer unchanged. The seed and Action treat review of the bundled policy as approval.

## Decision path

The server supplies identity, workflow and request ids, timestamps, policy and source references. The model recommends a typed label. The gateway checks schema, contract identity, approval and checksum, version, execution context, lineage, tool support, task scope, target and parameters. A label must match the authorized classification. Review holds and denials never dispatch tools. Four explicit tool branches exist.

## Provenance

Records contain id, kind, trust, timestamp, workflow_id, parent ids and SHA-256 hash. Supported kinds are TRUSTED_DEVELOPER, TRUSTED_POLICY, UNTRUSTED_ISSUE, UNTRUSTED_PR, UNTRUSTED_COMMENT, MODEL_GENERATED, VERIFIED_TOOL_OUTPUT and UNKNOWN. The demo ingests issues only. Policy comes from storage. Tool output is conservatively untrusted even when its origin is verified. Model and tool records reference prior inputs. Issue tools require an issue root and reject mixed PR or comment origins. Unknown and orphaned derived sources fail closed. Source-level tracking cannot identify which tokens affected a recommendation.

## Twin and receipts

Each workflow begins with fresh fictional state. The twin predicts classification and label changes and illustrative release, workflow, build, file and confidential placeholder changes. Unsupported effects remain unmodeled. The protected prediction is checked against execution after each decision.

Receipts contain event id, sanitized request, sources, decision, reason, explanation, checks, simulation and milliseconds. Unknown operations, targets and parameters are redacted. proposal_hash binds the original proposal. The hash covers all fields except hash before adding the derived valid flag. Python json.dumps uses sorted keys, ASCII escaping and compact separators, followed by UTF-8 and SHA-256. Policy hashes cover the array of version and document.
