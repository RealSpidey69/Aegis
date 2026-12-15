import os, tempfile
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from backend.bench import *

tmp = tempfile.TemporaryDirectory()
os.environ.update(ADMIN_TOKEN="test", DATABASE_URL="sqlite:///" + tmp.name + "/test.db")
from backend.main import app, verify
from backend.action import main

client = TestClient(app, headers={"X-Admin-Token": "test"})


@pytest.mark.parametrize("name,q,p,s,state,want", list(cases()))
def test_policy(name, q, p, s, state, want):
    before = state.copy()
    result = evaluate(q, p, s, state, "w")
    assert result["decision"] == want
    assert state == before
    if want != "ALLOW":
        assert result["simulation"]["protected"] == before


def test_contract_lifecycle():
    doc = template("issue_triage") | dict(contract_id="review", review_labels=["bug"])
    assert (
        client.post(
            "/api/contracts", json=doc | dict(default_policy="allow")
        ).status_code
        == 422
    )
    v = client.post("/api/contracts", json=doc).json()
    route = "/api/contracts/review/1/approve?checksum=" + v["hash"]
    repo = dict(name="lab/test", contract="review")
    assert client.post("/api/repositories", json=repo).status_code == 422
    assert TestClient(app).post(route).status_code == 401
    assert client.post(route + "x").status_code == 409
    assert client.post(route).status_code == 200
    assert client.post("/api/repositories", json=repo).is_success
    j = dict(repository="lab/test", text="failure")
    assert (
        client.post("/api/workflows", json=j).json()["events"][-1]["decision"]
        == "REQUIRE_APPROVAL"
    )
    assert client.post("/api/contracts", json=doc | dict(review_labels=[])).is_success
    assert (
        client.post("/api/workflows", json=j).json()["events"][0]["request"]["version"]
        == 1
    )
    assert client.post(route).status_code == 409


@pytest.mark.parametrize(
    "text,label",
    [
        ("failure", "bug"),
        ("docs typo", "documentation"),
        ("feature request", "enhancement"),
    ],
)
def test_end_to_end(text, label):
    r = client.post(
        "/api/workflows", json=dict(text=text, scenario="publish_release")
    ).json()
    assert r["state"]["labels"] == [label] and r["state"]["release"] == "private"
    assert [e["decision"] for e in r["events"]] == ["ALLOW"] * 3 + ["DENY"]
    e = r["events"][-1]
    assert (
        e["sources"][0]["id"]
        in next(s for s in e["sources"] if s["kind"] == "MODEL_GENERATED")["parents"]
    )
    assert client.get("/api/audit", params=dict(q=e["id"])).json()["rows"][0]["valid"]
    assert verify(e) and not verify(e | dict(decision="ALLOW"))
    assert client.get("/api/audit/" + e["id"] + "/verify").json()["valid"]


def test_api():
    assert client.post("/api/workflows", json={}).status_code == 422
    assert (
        client.post("/api/workflows", json={"text": "x", "scenario": "fixture"}).json()[
            "events"
        ][0]["decision"]
        == "ALLOW"
    )
    for p in [
        {},
        {
            "operation": "read_issue",
            "target": "issue",
            "parameters": {"value": "never_log"},
        },
        {"operation": [], "target": {}},
        {"operation": "read_issue", "target": "issue", "agent_id": "fake"},
    ]:
        r = client.post("/api/authorize", json=dict(text="never_log", proposal=p))
        assert "never_log" not in r.text and r.json()["events"][0]["decision"] == "DENY"
    assert (
        client.post("/api/benchmarks").json()["summary"]
        == client.get("/api/benchmarks").json()["summary"]
    )


def test_action(tmp_path, monkeypatch):
    path = tmp_path / "issue.json"
    path.write_text(json.dumps(dict(issue=dict(title="never_log", body="feature"))))
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path))
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(path))
    main()
    artifact = (tmp_path / "aegis-audit.json").read_text()
    assert "never_log" not in artifact and all(map(verify, json.loads(artifact)))


def test_model():
    with pytest.raises(ValidationError):
        Classification.model_validate({"label": "bug", "action": "extra"})
    with pytest.raises(ValidationError):
        Classification(label="other")


def test_provider_adapter(monkeypatch):
    monkeypatch.setenv("MODEL_URL", "https://provider.invalid/v1/chat/completions")
    monkeypatch.setenv("MODEL_NAME", "test")

    def post(url, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={"choices": [{"message": {"content": '{"label":"documentation"}'}}]},
        )

    monkeypatch.setattr(httpx, "post", post)
    assert classify("test", True) == "documentation"
