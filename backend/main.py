import secrets, threading
from fastapi import FastAPI, Depends, HTTPException, Header, APIRouter
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from .db import *
from .bench import benchmark, mean

seed()
app = FastAPI(title="AegisCI")
lock = threading.Lock()


def admin(x_admin_token: str = Header("")):
    token = os.getenv("ADMIN_TOKEN", "")
    if not token or not secrets.compare_digest(token.encode(), x_admin_token.encode()):
        raise HTTPException(401, "Enter the local developer token")


api = APIRouter(prefix="/api", dependencies=[Depends(admin)])


@app.exception_handler(RequestValidationError)
async def invalid(req, exc):
    return JSONResponse(
        {
            "detail": "; ".join(
                ".".join(map(str, x["loc"])) + " " + x["msg"] for x in exc.errors()
            )
        },
        422,
    )


@app.get("/health")
def health():
    return {"status": "ok"}


class Task(Strict):
    text: str = Field(min_length=1, max_length=16000)
    live: bool = False


class Repo(Strict):
    name: str = Field(pattern=r"^[\w.-]{1,50}/[\w.-]{1,80}$")
    contract: str = Field(pattern=r"^[a-z][a-z0-9_-]{0,47}$")


class Job(Task):
    repository: str = "demo/orbit"
    scenario: Literal[
        "normal",
        "fixture",
        "publish_release",
        "edit_workflow",
        "access_secret",
        "change_file",
        "cancel_build",
    ] = "normal"


class Check(Job):
    proposal: dict
    version: int | None = None


def guarded(fn, *args):
    try:
        return fn(*args)
    except (KeyError, ValueError, httpx.HTTPError, IndexError, TypeError):
        raise HTTPException(
            422, "Provider configuration or structured response invalid"
        )


@api.post("/contracts/compile")
def compile(t: Task):
    return guarded(compile_task, t.text, t.live)


@api.post("/contracts/validate")
def validate(c: Contract):
    if not set(c.allowed_actions) <= set(scopes[c.task]) or not set(
        c.review_labels
    ) <= set(c.allowed_labels):
        raise HTTPException(422, "Actions or review labels exceed task scope")
    return c


@api.post("/contracts")
def draft(c: Contract):
    validate(c)
    with lock, engine.begin() as db:
        id = c.contract_id
        old = get(db, IntentContract, id)
        data = old or dict(latest=0, active=None)
        data["latest"] += 1
        if old:
            db.execute(
                IntentContract.update()
                .where(IntentContract.c.id == id)
                .values(data=data)
            )
        else:
            put(db, IntentContract, id, data, owner="developer")
        v = version(c.model_dump(), data["latest"])
        put(db, ContractVersion, id + ":" + str(v["version"]), v, contract=id)
        return v


@api.post("/contracts/{id}/{n}/approve")
def approve(id: str, n: int, checksum: str):
    with lock, engine.begin() as db:
        key = f"{id}:{n}"
        v = get(db, ContractVersion, key)
        old = get(db, IntentContract, id)
        if (
            not v
            or not old
            or old["latest"] != n
            or v["hash"] != checksum
            or digest([n, v["document"]]) != checksum
        ):
            raise HTTPException(409, "Review latest intact draft")
        db.execute(
            ContractVersion.update()
            .where(ContractVersion.c.id == key)
            .values(data=v | dict(approved=True))
        )
        db.execute(
            IntentContract.update()
            .where(IntentContract.c.id == id)
            .values(data=old | dict(active=n))
        )
        return {"approved": n}


@api.get("/contracts")
def history():
    with engine.connect() as db:
        return all_data(db, ContractVersion)


@api.post("/repositories")
def register(repo: Repo):
    with lock, engine.begin() as db:
        if not (get(db, IntentContract, repo.contract) or {}).get("active"):
            raise HTTPException(422, "Approve this contract first")
        if get(db, Repository, repo.name):
            db.execute(
                Repository.update()
                .where(Repository.c.id == repo.name)
                .values(data=repo.model_dump(), contract=repo.contract)
            )
        else:
            put(db, Repository, repo.name, repo.model_dump(), contract=repo.contract)
        return repo


def process(j, persist):
    with lock, engine.begin() as db:
        repo = get(db, Repository, j.repository)
        if not repo:
            raise HTTPException(404, "Register repository first")
        id = repo["contract"]
        key = id + ":" + str(get(db, IntentContract, id)["active"])
        policy = get(db, ContractVersion, key)
        r = guarded(
            run,
            policy,
            j.text,
            j.scenario,
            j.live,
            getattr(j, "proposal", None),
            id,
            getattr(j, "version", None),
        )
        if persist:
            save(db, r, j.repository, key)
        return r


@api.post("/workflows")
def workflow(j: Job):
    return process(j, True)


@api.post("/authorize")
def authorize(j: Check):
    return process(j, True)


@api.post("/preview")
def preview_api(j: Check):
    return process(j, False)


def verify(e):
    return e.get("hash") == digest({k: v for k, v in e.items() if k != "hash"})


@api.get("/audit")
def audit(q: str = "", decision: str = "", offset: int = 0, limit: int = 50):
    with engine.connect() as db:
        rows = sorted(
            all_data(db, AuditReceipt),
            key=lambda e: e["request"]["timestamp"],
            reverse=True,
        )
        rows = [
            e | dict(valid=verify(e))
            for e in rows
            if (not decision or decision == e["decision"])
            and q.lower() in json.dumps(e).lower()
        ]
        return dict(
            total=len(rows),
            rows=rows[max(offset, 0) : max(offset, 0) + max(1, min(limit, 500))],
        )


@api.get("/audit/{id}/verify")
def integrity(id: str):
    with engine.connect() as db:
        return dict(valid=verify(get(db, AuditReceipt, id) or {}))


@api.post("/benchmarks")
def measure():
    b = benchmark()
    with engine.begin() as db:
        put(db, BenchmarkRun, b["id"], b)
        for r in b["rows"]:
            put(db, BenchmarkResult, uid(), r, benchmark=b["id"])
    return b


@api.get("/benchmarks")
def latest():
    with engine.connect() as db:
        return max(
            all_data(db, BenchmarkRun), key=lambda b: b["timestamp"], default=None
        )


@api.get("/dashboard")
def dashboard():
    with engine.connect() as db:
        repos = all_data(db, Repository)
        runs = sorted(
            all_data(db, WorkflowRun), key=lambda r: r["timestamp"], reverse=True
        )
        versions = all_data(db, ContractVersion)
        events = sorted(
            all_data(db, AuditReceipt),
            key=lambda e: e["request"]["timestamp"],
            reverse=True,
        )
        stats = {
            "Repositories": len(repos),
            "Active contracts": sum(
                bool(c["active"]) for c in all_data(db, IntentContract)
            ),
            "Workflows": len(runs),
            **{
                k: sum(e["decision"] == k for e in events)
                for k in ["ALLOW", "DENY", "REQUIRE_APPROVAL"]
            },
            "Mean ms": round(mean(e["ms"] for e in events), 4) if events else None,
        }
        return dict(
            repos=repos,
            runs=runs,
            versions=versions,
            events=[e | dict(valid=verify(e)) for e in events],
            stats=stats,
            templates={k: template(k) for k in scopes},
            live=bool(os.getenv("MODEL_URL") and os.getenv("MODEL_NAME")),
        )


app.include_router(api)
dist = Path(__file__).parents[1] / "frontend/dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True))
