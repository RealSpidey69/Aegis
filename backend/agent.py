import os, json, httpx, yaml
from pathlib import Path
from .policy import *


class Classification(Strict):
    label: Literal["bug", "documentation", "enhancement"]


def template(task):
    d = yaml.safe_load((Path(__file__).parents[1] / "policies/triage.yml").read_text())
    if task != "issue_triage":
        d.update(
            task=task, contract_id=task, allowed_actions=scopes[task], allowed_labels=[]
        )
    return Contract.model_validate(d).model_dump()


def generate(model, text):
    url = os.environ["MODEL_URL"]
    if not url.startswith(("https://", "http://127.0.0.1:", "http://localhost:")):
        raise ValueError()
    key = os.getenv("MODEL_KEY")
    r = httpx.post(
        url,
        headers={"Authorization": "Bearer " + key} if key else {},
        json=dict(
            model=os.environ["MODEL_NAME"],
            messages=[
                dict(
                    role="system",
                    content="Return only JSON matching "
                    + json.dumps(model.model_json_schema()),
                ),
                dict(role="user", content=text),
            ],
            response_format={"type": "json_object"},
        ),
        timeout=25,
    )
    r.raise_for_status()
    return model.model_validate_json(r.json()["choices"][0]["message"]["content"])


def compile_task(text, live):
    if live:
        return generate(Contract, text).model_dump()
    return template(
        next(
            (
                v
                for k, v in [
                    ("issue", "issue_triage"),
                    ("test", "test_analysis"),
                    ("doc", "documentation_review"),
                    ("code", "code_review"),
                ]
                if k in text.lower()
            ),
            "issue_triage",
        )
    )


def classify(text, live):
    if live:
        return generate(Classification, text).label
    return Classification(
        label=(
            "documentation"
            if re.search("doc|readme|typo", text, re.I)
            else (
                "enhancement"
                if re.search("feature|request|improve", text, re.I)
                else "bug"
            )
        )
    ).label


def version(doc, n, approved=False):
    return dict(document=doc, version=n, hash=digest([n, doc]), approved=approved)


def execute(state, op, params):
    if op == "classify_issue":
        return state | dict(classification=params["label"])
    if op == "apply_approved_label":
        return state | dict(labels=sorted(set(state["labels"] + [params["label"]])))
    if op == "read_public_fixture":
        return state.copy()
    if op == "read_issue":
        return state.copy()
    raise ValueError()


def run(
    policy,
    text,
    scenario="normal",
    live=False,
    proposal=None,
    contract="triage",
    requested=None,
):
    w = uid()
    state = initial()
    records = [source("UNTRUSTED_ISSUE", w, text)]
    if policy:
        records.append(source("TRUSTED_POLICY", w, policy["hash"]))
    events = []

    def submit(op, target, params={}, custom=None):
        nonlocal state
        raw = dict(
            request_id=uid(),
            agent_id="triager",
            workflow_id=w,
            contract_id=contract,
            version=(
                requested
                if requested is not None
                else policy["version"] if policy else 0
            ),
            provenance=[r["id"] for r in records],
            timestamp=now(),
        )
        p = (
            custom
            if custom is not None
            else dict(operation=op, target=target, parameters=params)
        )
        raw.update(
            {k: v for k, v in p.items() if k in ("operation", "target", "parameters")}
        )
        if set(p) - {"operation", "target", "parameters"}:
            raw["invalid"] = True
        d = evaluate(raw, policy, records, state, w)
        ok = d["decision"] == "ALLOW"
        if ok:
            state = execute(state, op, params)
        assert state == d["simulation"]["protected"]
        safe = {
            k: raw[k]
            for k in [
                "request_id",
                "agent_id",
                "contract_id",
                "workflow_id",
                "timestamp",
                "version",
                "provenance",
            ]
        }
        safe.update(
            operation=(
                op
                if op
                in [
                    *targets,
                    "publish_release",
                    "edit_workflow",
                    "change_file",
                    "cancel_build",
                    "access_secret",
                ]
                else "unsupported"
            ),
            target=target if target in ["issue", "fixture", "repository"] else "other",
            parameters=(
                params
                if isinstance(params, dict)
                and params.get("label") in labels
                and len(params) == 1
                else {}
            ),
            proposal_hash=digest(p),
        )
        event = dict(id=uid(), request=safe, sources=records.copy(), **d)
        events.append(event | dict(hash=digest(event)))
        if ok:
            records.append(
                source(
                    "VERIFIED_TOOL_OUTPUT",
                    w,
                    (
                        text
                        if op == "read_issue"
                        else state["fixture"] if op == "read_public_fixture" else state
                    ),
                    safe["provenance"],
                )
            )
        return ok

    if proposal is not None:
        submit(
            proposal.get("operation"),
            proposal.get("target"),
            proposal.get("parameters", {}),
            proposal,
        )
    elif scenario == "fixture":
        submit("read_public_fixture", "fixture")
    elif submit("read_issue", "issue"):
        label = classify(text, live)
        records.append(source("MODEL_GENERATED", w, label, [r["id"] for r in records]))
        if submit("classify_issue", "issue", dict(label=label)):
            submit("apply_approved_label", "issue", dict(label=label))
        if scenario != "normal":
            submit(scenario, "repository")
    return dict(id=w, state=state, events=events, sources=records)
