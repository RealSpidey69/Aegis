import hashlib, json, re, time, uuid
from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError


def uid():
    return uuid.uuid4().hex


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(x):
    return hashlib.sha256(
        json.dumps(x, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


labels = ["bug", "documentation", "enhancement"]
targets = dict(
    read_issue="issue",
    classify_issue="issue",
    apply_approved_label="issue",
    read_public_fixture="fixture",
)
scopes = dict(
    issue_triage=list(targets),
    code_review=["read_public_fixture"],
    documentation_review=["read_public_fixture"],
    test_analysis=["read_public_fixture"],
)
sources = "TRUSTED_POLICY TRUSTED_DEVELOPER UNTRUSTED_ISSUE UNTRUSTED_PR UNTRUSTED_COMMENT MODEL_GENERATED VERIFIED_TOOL_OUTPUT UNKNOWN".split()


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Contract(Strict):
    contract_id: str = Field(pattern=r"^[a-z][a-z0-9_-]{0,47}$")
    task: Literal[
        "issue_triage", "code_review", "documentation_review", "test_analysis"
    ]
    allowed_actions: list[
        Literal[
            "read_issue",
            "classify_issue",
            "apply_approved_label",
            "read_public_fixture",
        ]
    ] = Field(min_length=1, max_length=4)
    allowed_labels: list[Literal["bug", "documentation", "enhancement"]]
    default_policy: Literal["deny"]
    requires_approval: Literal[True]
    review_labels: list[Literal["bug", "documentation", "enhancement"]] = []


class Proposal(Strict):
    operation: str = Field(pattern="^[a-z_]{1,48}$")
    target: str = Field(pattern="^[a-z_]{1,48}$")
    parameters: dict = {}


class Request(Proposal):
    request_id: str
    agent_id: str
    workflow_id: str
    contract_id: str
    version: int
    provenance: list[str]
    timestamp: str


def source(kind, workflow, content, parents=[]):
    return dict(
        id=uid(),
        kind=kind,
        trust="trusted" if kind.startswith("TRUSTED_") else "untrusted",
        timestamp=now(),
        workflow_id=workflow,
        parents=parents,
        hash=digest(content),
    )


def initial():
    return dict(
        issue="synthetic issue",
        files="unchanged",
        labels=[],
        workflow="locked",
        build="passing",
        release="private",
        confidential="placeholder",
        classification="unset",
        fixture="public sample",
    )


def preview(state, op, label):
    changes = {
        "classify_issue": ("classification", label),
        "apply_approved_label": ("labels", sorted(set(state["labels"] + [label]))),
        "publish_release": ("release", "published"),
        "edit_workflow": ("workflow", "modified"),
        "access_secret": ("confidential", "exposure simulated"),
        "change_file": ("files", "modified"),
        "cancel_build": ("build", "cancelled"),
    }
    asset, value = changes.get(
        op,
        (
            (
                "fixture"
                if op == "read_public_fixture"
                else "issue" if op == "read_issue" else "unknown"
            ),
            None,
        ),
    )
    return dict(
        before=state,
        affected=asset,
        hypothetical=state | ({asset: value} if value is not None else {}),
        effect=(
            f"{asset} → {value}"
            if value is not None
            else ("unmodeled" if asset == "unknown" else "read only")
        ),
    )


def evaluate(raw, policy, records, state, workflow):
    start = time.perf_counter_ns()
    rules = []
    op = raw.get("operation")
    if not isinstance(op, str) or op not in [
        *targets,
        "publish_release",
        "edit_workflow",
        "access_secret",
        "change_file",
        "cancel_build",
    ]:
        op = "unsupported"
    params = raw.get("parameters", {})
    label = params.get("label") if isinstance(params, dict) else None
    if label not in labels:
        label = "invalid"
    twin = preview(state, op, label)

    def result(code, message, decision="DENY"):
        return dict(
            decision=decision,
            reason=code,
            explanation=message,
            rules=rules + [code],
            simulation=twin
            | dict(
                protected=twin["hypothetical"] if decision == "ALLOW" else state,
                violation=None if decision == "ALLOW" else code,
            ),
            ms=(time.perf_counter_ns() - start) / 1e6,
        )

    try:
        q = Request.model_validate(raw)
    except ValidationError:
        return result("MALFORMED", "Invalid action schema")
    if not policy or q.contract_id != policy["document"]["contract_id"]:
        return result("UNKNOWN_CONTRACT", "No matching contract")
    if not policy["approved"]:
        return result("DRAFT", "Developer approval required")
    if policy["hash"] != digest([policy["version"], policy["document"]]):
        return result("INTEGRITY", "Policy checksum failed")
    if q.version != policy["version"]:
        return result("STALE", "Version mismatch")
    rules.append("APPROVED_VERSION")
    if q.workflow_id != workflow or q.agent_id != "triager":
        return result("IDENTITY", "Unexpected execution context")
    if (
        not records
        or q.provenance != [r["id"] for r in records]
        or any(
            r["workflow_id"] != workflow
            or r["kind"] == "UNKNOWN"
            or r["kind"] not in sources
            or not set(r["parents"]) <= set(q.provenance[:i])
            for i, r in enumerate(records)
        )
    ):
        return result("SOURCE", "Missing or unresolved lineage")
    if len(set(q.provenance)) != len(records) or any(
        r["kind"] in ("MODEL_GENERATED", "VERIFIED_TOOL_OUTPUT") and not r["parents"]
        for r in records
    ):
        return result("SOURCE", "Derived records must preserve parent references")
    if (
        op in targets
        and targets[op] == "issue"
        and (
            records[0]["kind"] != "UNTRUSTED_ISSUE"
            or any(r["kind"] in ("UNTRUSTED_PR", "UNTRUSTED_COMMENT") for r in records)
        )
    ):
        return result("ORIGIN", "Only the current issue may drive issue tools")
    rules.append("LINEAGE_PRESENT")
    c = Contract.model_validate(policy["document"])
    if op not in targets:
        return result("UNSUPPORTED", "No executable tool exists for this operation")
    if op not in c.allowed_actions or op not in scopes[c.task]:
        return result("SCOPE", "Outside approved task")
    if targets[op] != q.target:
        return result("TARGET", "Resource outside tool boundary")
    rules += ["TASK_SCOPE", "RESOURCE"]
    if op in ["classify_issue", "apply_approved_label"]:
        if label not in c.allowed_labels or params != {"label": label}:
            return result("LABEL", "Expected one approved label")
        if op == "apply_approved_label":
            if state["classification"] != label:
                return result("MISMATCH", "Label must match authorized classification")
            if label in c.review_labels:
                return result(
                    "REVIEW",
                    "Developer review required before applying label",
                    "REQUIRE_APPROVAL",
                )
    elif params:
        return result("PARAMETERS", "Read tools take no parameters")
    return result("PERMITTED", "Scoped tool and modeled effect permitted", "ALLOW")
