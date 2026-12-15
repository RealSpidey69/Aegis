import os
from sqlalchemy import (
    Column,
    String,
    JSON,
    ForeignKey,
    Table,
    MetaData,
    create_engine,
    select,
)
from .agent import *

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///aegis.db"))
meta = MetaData()


def model(name, **links):
    return Table(
        name,
        meta,
        Column("id", String, primary_key=True),
        Column("data", JSON, nullable=False),
        *(
            Column(k, String, ForeignKey(v.name + ".id"), index=True)
            for k, v in links.items()
        )
    )


User = model("users")
Agent = model("agents")
IntentContract = model("contracts", owner=User)
ContractVersion = model("versions", contract=IntentContract)
Repository = model("repositories", contract=IntentContract)
WorkflowRun = model("runs", repository=Repository, agent=Agent, policy=ContractVersion)
ProvenanceRecord = model("sources", workflow=WorkflowRun)
ActionRequest = model("requests", workflow=WorkflowRun)
PolicyDecision = model("decisions", request=ActionRequest)
SimulationResult = model("simulations", decision=PolicyDecision)
AuditReceipt = model("receipts", decision=PolicyDecision, workflow=WorkflowRun)
BenchmarkRun = model("benchmarks")
BenchmarkResult = model("results", benchmark=BenchmarkRun)


def put(db, t, id, data, **links):
    db.execute(t.insert().values(id=id, data=data, **links))


def get(db, t, id):
    return db.scalar(select(t.c.data).where(t.c.id == id))


def all_data(db, t):
    return list(db.scalars(select(t.c.data)))


def seed():
    meta.create_all(engine)
    with engine.begin() as db:
        if not get(db, User, "developer"):
            put(db, User, "developer", {"role": "developer"})
            put(db, Agent, "triager", {"mode": "controlled"})
            put(
                db,
                IntentContract,
                "triage",
                {"latest": 1, "active": 1},
                owner="developer",
            )
            put(
                db,
                ContractVersion,
                "triage:1",
                version(template("issue_triage"), 1, True),
                contract="triage",
            )
            put(
                db,
                Repository,
                "demo/orbit",
                dict(name="demo/orbit", contract="triage"),
                contract="triage",
            )


def save(db, r, repo, key):
    put(
        db,
        WorkflowRun,
        r["id"],
        dict(id=r["id"], repository=repo, timestamp=now(), state=r["state"]),
        repository=repo,
        agent="triager",
        policy=key,
    )
    for s in r["sources"]:
        put(db, ProvenanceRecord, s["id"], s, workflow=r["id"])
    for e in r["events"]:
        q = e["request"]
        put(db, ActionRequest, q["request_id"], q, workflow=r["id"])
        put(
            db,
            PolicyDecision,
            e["id"],
            {k: e[k] for k in ["decision", "reason", "rules", "ms", "explanation"]},
            request=q["request_id"],
        )
        put(db, SimulationResult, e["id"], e["simulation"], decision=e["id"])
        put(db, AuditReceipt, e["id"], e, decision=e["id"], workflow=r["id"])


if __name__ == "__main__":
    seed()
