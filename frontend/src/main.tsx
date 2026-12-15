import sample from "./results.json";
import React, { useState as use, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  ShieldCheck,
  LayoutDashboard,
  GitBranch,
  FileCheck2,
  Activity,
  Network,
  ScrollText,
  ChartColumn,
  FlaskConical,
  Settings,
  ArrowRight,
  Play,
  LockKeyhole,
  Box,
  CheckCircle2,
  GitPullRequest,
  ChevronRight,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Legend,
  CartesianGrid,
} from "recharts";
import { ReactFlow, Background, Controls } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import YAML from "yaml";
import { Button as B } from "./button";
import "./style.css";
const pages = [
  "Overview",
  "Repositories",
  "Intent studio",
  "Live monitor",
  "Digital twin",
  "Audit explorer",
  "Benchmarks",
  "Demo lab",
  "Settings",
];
const icons = [
  LayoutDashboard,
  GitBranch,
  FileCheck2,
  Activity,
  Network,
  ScrollText,
  ChartColumn,
  FlaskConical,
  Settings,
];
const logo = (
  <strong className="flex items-center gap-2 text-xl tracking-tight">
    <ShieldCheck size={29} color="#8994ff" />
    AegisCI
  </strong>
);
const pretty = (x: any) => JSON.stringify(x, null, 2);
const time = (x: string) => new Date(x).toLocaleString();
const limits =
  "Source-level lineage only. No token-level taint tracking. Enforcement covers mediated tools in a fictional repository.";
const example = "App crashes when I open the project settings.";
const decisions = ["ALLOW", "DENY", "REQUIRE_APPROVAL"];
function App() {
  const [token, setToken] = use(""),
    [data, D] = use<any>(),
    [page, P] = use(0),
    [error, E] = use(""),
    [busy, W] = use(false),
    [repo, R] = use("demo/orbit"),
    [live, L] = use(false),
    [bench, M] = use<any>(),
    [selected, S] = use(""),
    [workflow, F] = use(""),
    [doc, A] = use(""),
    [text, T] = use(example),
    [scenario, C] = use("publish_release"),
    [query, Q] = use(""),
    [filter, H] = use(""),
    [offset, O] = use(0),
    [task, U] = use("Review issues and apply approved labels"),
    [name, N] = use(""),
    [contract, K] = use("triage"),
    [notice, J] = use("");
  async function api(path: string, body?: any) {
    const r = await fetch("/api/" + path, {
      headers: { "X-Admin-Token": token, "Content-Type": "application/json" },
      method: body === undefined ? "GET" : "POST",
      body: JSON.stringify(body),
    });
    const x = await r.json();
    if (!r.ok) throw Error(x.detail || "Request failed");
    return x;
  }
  async function action(fn: () => Promise<any>) {
    W(true);
    E("");
    J("");
    try {
      await fn();
      D(await api("dashboard"));
    } catch (e) {
      E(String(e));
    } finally {
      W(false);
    }
  }
  function go(i: number) {
    P(i);
    E("");
    J("");
    window.scrollTo(0, 0);
  }
  useEffect(() => {
    if (page !== 3) return;
    let active = true;
    const t = setInterval(
      () =>
        api("dashboard")
          .then((x) => active && D(x))
          .catch((e) => E(String(e))),
      3000,
    );
    return () => {
      active = false;
      clearInterval(t);
    };
  }, [page]);
  const status = (
    <>
      {error && <p role="alert">{error}</p>}
      {busy && <p>Processing…</p>}
      {notice && <p className="ALLOW">{notice}</p>}
    </>
  );
  if (!data)
    return (
      <main className="landing">
        <header>
          {logo}
          <small>LOCAL WORKSPACE</small>
        </header>
        <div className="hero">
          <section>
            <small>CI/CD &nbsp; / &nbsp; RUNTIME SECURITY</small>
            <h1>
              Trust the Developer.
              <br />
              <em>Verify the Agent.</em>
            </h1>
            <p>
              Give AI agents a specific job. Check each proposed action against
              approved permissions before it changes repository state.
            </p>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                action(async () => {
                  M(await api("benchmarks"));
                  A(
                    YAML.stringify(
                      (await api("dashboard")).templates.issue_triage,
                    ),
                  );
                });
              }}
            >
              <div className="row">
                <input
                  aria-label="Developer token"
                  type="password"
                  placeholder="Developer token"
                  required
                  value={token}
                  onChange={(e) => setToken(e.target.value)}
                />
                <B disabled={busy}>
                  Open console <ArrowRight size={16} />
                </B>
              </div>
              {status}
            </form>
          </section>
          <article className="diagram">
            <small>AUTHORIZATION PATH &nbsp; / &nbsp; EXAMPLE</small>
            {[
              [GitPullRequest, "GitHub issue", "Untrusted input"],
              [Box, "Triage agent", "Proposes a label"],
              [ShieldCheck, "AegisCI gateway", "Checks intent + origin"],
              [CheckCircle2, "Sandbox", "Applies approved label"],
            ].map(([Icon, a, b]: any, i) => (
              <div key={i}>
                <Icon />
                <b>{a}</b>
                <span>{b}</span>
              </div>
            ))}
          </article>
        </div>
        <div className="grid3">
          {[
            [
              "01",
              "Intent contracts",
              "CI maintainers approve a versioned scope for each workflow.",
            ],
            [
              "02",
              "Digital twin",
              "Compare hypothetical changes with the state preserved by enforcement.",
            ],
            [
              "03",
              "Decision receipts",
              "Trace the first deviation to its source records and verify the checksum.",
            ],
          ].map(([n, a, b]) => (
            <article key={a}>
              <small>{n}</small>
              <h2>{a}</h2>
              <p>{b}</p>
            </article>
          ))}
        </div>
        <article>
          <small>CONTROLLED BENCHMARK · {sample.rows.length / 3} CASES</small>
          <h2>
            {sample.summary[2].prevention}% of restricted calls withheld ·{" "}
            {sample.summary[2].completion}% of permitted calls allowed
          </h2>
          <p>
            Measured on synthetic proposals. These results describe the included
            fixtures only.
          </p>
        </article>
        <footer>
          Motivated by Clinejection and the risks of processing external content
          in automation.{" "}
          <a
            href={
              "data:application/json;charset=utf-8," +
              encodeURIComponent(pretty(sample))
            }
            download="results.json"
          >
            Measured fixture report
          </a>
          <br />
          {limits}
        </footer>
      </main>
    );
  const { events, runs, versions, stats, repos, templates } = data;
  const current = events.find((e) => e.id === selected) || events[0];
  const timeline = events
    .filter((e) => e.request.workflow_id === (workflow || runs[0]?.id))
    .reverse();
  const drift = timeline.find((e) => e.decision !== "ALLOW");
  const filtered = events.filter(
    (e) =>
      (!filter || filter === e.decision) &&
      pretty(e).toLowerCase().includes(query.toLowerCase()),
  );
  const picker = (
    <select
      aria-label="Repository"
      value={repo}
      onChange={(e) => R(e.target.value)}
    >
      {repos.map((r) => (
        <option key={r.name}>{r.name}</option>
      ))}
    </select>
  );
  const launch = (
    <B onClick={() => go(7)}>
      <Play size={15} />
      Demo lab
    </B>
  );
  const empty = (
    <article>
      <h2>No decisions yet</h2>
      <p>Run a synthetic issue through the gateway to see its receipts.</p>
      {launch}
    </article>
  );
  function receipt(e: any) {
    return (
      <details key={e.id}>
        <summary>
          <span className={e.decision}>{e.decision}</span>
          <b>{e.request.operation}</b>
          <span>{e.reason}</span>
          <time>{time(e.request.timestamp)}</time>
        </summary>
        <p>
          {e.explanation} · {e.simulation.effect}
        </p>
        <div className="row">
          <B
            onClick={() => {
              S(e.id);
              go(4);
            }}
          >
            Inspect twin
          </B>
          <B
            variant="outline"
            onClick={() =>
              action(async () =>
                J(
                  (await api("audit/" + e.id + "/verify")).valid
                    ? "Checksum matches"
                    : "Checksum failed",
                ),
              )
            }
          >
            Verify receipt
          </B>
          <span className={e.valid ? "ALLOW" : "DENY"}>
            {e.valid ? "Hash intact" : "Integrity failure"}
          </span>
        </div>
        <pre>{pretty(e)}</pre>
      </details>
    );
  }
  const history = runs.filter((r) => r.repository === repo);
  const runList = (
    <article>
      <h2>Workflow history</h2>
      {history.length ? (
        history.map((r) => (
          <button
            className="line"
            key={r.id}
            onClick={() => {
              F(r.id);
              go(3);
            }}
          >
            {r.id.slice(0, 10)} · {time(r.timestamp)}
            <ChevronRight size={16} />
          </button>
        ))
      ) : (
        <p>No executions for this repository.</p>
      )}
    </article>
  );
  let draft: any;
  try {
    draft = YAML.parse(doc);
  } catch {}
  const twin = current?.simulation;
  const chart = (rows: any[], keys: string[]) => (
    <ResponsiveContainer width="100%" height={235}>
      <BarChart data={rows}>
        <CartesianGrid vertical={false} stroke="#253047" />
        <XAxis dataKey="mode" />
        <YAxis allowDecimals={false} />
        <Tooltip contentStyle={{ background: "#141b2b" }} />
        <Legend />
        {keys.map((k, i) => (
          <Bar
            key={k}
            dataKey={k}
            fill={["#848aff", "#43d8bc", "#ff798b"][i]}
            radius={[4, 4, 0, 0]}
          />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );
  const provider = (
    <select
      aria-label="Provider"
      value={+live}
      onChange={(e) => L(!!+e.target.value)}
    >
      <option value={0}>Offline mock</option>
      <option value={1} disabled={!data.live}>
        Live model {data.live ? "" : "· unconfigured"}
      </option>
    </select>
  );
  return (
    <div className="shell">
      <aside>
        {logo}
        <nav>
          {pages.map((p, i) => {
            const Icon = icons[i];
            return (
              <button
                key={p}
                className={page === i ? "active" : ""}
                onClick={() => go(i)}
              >
                <Icon size={17} />
                {p}
              </button>
            );
          })}
        </nav>
        <button onClick={() => location.reload()}>
          <LockKeyhole size={16} />
          Lock console
        </button>
      </aside>
      <main>
        <header>
          <div>
            <small>WORKSPACE &nbsp; / &nbsp; SANDBOX</small>
            <h1>{pages[page]}</h1>
          </div>
          {page !== 7 ? launch : provider}
        </header>
        {status}
        {page === 0 && (
          <>
            <div className="metrics">
              {Object.entries(stats).map(([k, v]) => (
                <article key={k}>
                  <span>
                    {(
                      {
                        ALLOW: "Authorized",
                        DENY: "Denied",
                        REQUIRE_APPROVAL: "Review requests",
                      } as any
                    )[k] || k}
                  </span>
                  <h2 className={k}>{String(v ?? "—")}</h2>
                </article>
              ))}
            </div>
            <article>
              <h2>Recent decisions</h2>
              {events.length ? events.slice(0, 6).map(receipt) : empty}
            </article>
            {picker}
            {runList}
          </>
        )}
        {page === 1 && (
          <>
            <article>
              <h2>Register or update a sandbox</h2>
              <div className="row">
                <input
                  placeholder="owner/repository"
                  value={name}
                  onChange={(e) => N(e.target.value)}
                />
                <select value={contract} onChange={(e) => K(e.target.value)}>
                  {Array.from(
                    new Set<string>(
                      versions
                        .filter((v) => v.approved)
                        .map((v) => v.document.contract_id),
                    ),
                  ).map((k) => (
                    <option key={k}>{k}</option>
                  ))}
                </select>
                <B
                  onClick={() =>
                    action(async () => {
                      await api("repositories", { name, contract });
                      R(name);
                      J("Repository saved");
                    })
                  }
                >
                  Save association
                </B>
              </div>
              {repos.map((r) => (
                <button
                  key={r.name}
                  className="line"
                  onClick={() => {
                    R(r.name);
                    N(r.name);
                    K(r.contract);
                  }}
                >
                  {r.name} · {r.contract}
                  <span>Simulator connected</span>
                </button>
              ))}
            </article>
            {picker}
            {runList}
          </>
        )}
        {page === 2 && (
          <>
            <article>
              <h2>Compile a task</h2>
              <div className="row">
                <input value={task} onChange={(e) => U(e.target.value)} />
                {provider}
                <B
                  onClick={() =>
                    action(async () =>
                      A(
                        YAML.stringify(
                          await api("contracts/compile", { text: task, live }),
                        ),
                      ),
                    )
                  }
                >
                  Generate draft
                </B>
              </div>
              <div className="row">
                {Object.keys(templates).map((k) => (
                  <B
                    variant="outline"
                    key={k}
                    onClick={() => A(YAML.stringify(templates[k]))}
                  >
                    {k}
                  </B>
                ))}
              </div>
            </article>
            <div className="grid2">
              <article>
                <h2>YAML / JSON</h2>
                <textarea
                  rows={18}
                  value={doc}
                  onChange={(e) => A(e.target.value)}
                />
                {Array.isArray(draft?.allowed_actions) &&
                  templates.issue_triage.allowed_actions.map((k) => (
                    <label key={k}>
                      <input
                        type="checkbox"
                        checked={draft.allowed_actions.includes(k)}
                        onChange={(e) =>
                          A(
                            YAML.stringify({
                              ...draft,
                              allowed_actions: e.target.checked
                                ? [...draft.allowed_actions, k]
                                : draft.allowed_actions.filter((a) => a !== k),
                            }),
                          )
                        }
                      />
                      {k}
                    </label>
                  ))}
                <div className="row">
                  {["Validate", "Save draft"].map((k, i) => (
                    <B
                      key={k}
                      onClick={() =>
                        action(async () => {
                          await api(
                            i ? "contracts" : "contracts/validate",
                            YAML.parse(doc),
                          );
                          J(i ? "Draft saved for review" : "Valid contract");
                        })
                      }
                    >
                      {k}
                    </B>
                  ))}
                </div>
              </article>
              <article>
                <h2>Version history</h2>
                {[...versions].reverse().map((v) => (
                  <details key={v.hash}>
                    <summary>
                      {v.document.contract_id} · v{v.version} ·{" "}
                      {v.approved ? "Approved" : "Draft"}
                    </summary>
                    <pre>{YAML.stringify(v.document)}</pre>
                    <B
                      variant="outline"
                      onClick={() => A(YAML.stringify(v.document))}
                    >
                      Load
                    </B>{" "}
                    {!v.approved && (
                      <B
                        onClick={() =>
                          action(async () => {
                            await api(
                              "contracts/" +
                                v.document.contract_id +
                                "/" +
                                v.version +
                                "/approve?checksum=" +
                                v.hash,
                              {},
                            );
                            J("Version approved");
                          })
                        }
                      >
                        Approve version
                      </B>
                    )}
                  </details>
                ))}
              </article>
            </div>
          </>
        )}
        {page === 3 &&
          (runs.length ? (
            <>
              <div className="row">
                <select value={workflow} onChange={(e) => F(e.target.value)}>
                  <option value="">Follow latest</option>
                  {runs.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.repository} · {r.id.slice(0, 10)}
                    </option>
                  ))}
                </select>
                <span>triager · polling every 3s</span>
              </div>
              <article>
                <h2>Intent drift timeline</h2>
                {timeline.map((e) => (
                  <section className={"event " + e.decision} key={e.id}>
                    {drift === e && <small>FIRST BOUNDARY CROSSING</small>}
                    <p>
                      {e.sources.map((s) => s.kind).join(" → ")} ·{" "}
                      {e.request.contract_id} v{e.request.version}
                    </p>
                    {receipt(e)}
                  </section>
                ))}
              </article>
            </>
          ) : (
            empty
          ))}
        {page === 4 &&
          (current ? (
            <>
              <select value={current.id} onChange={(e) => S(e.target.value)}>
                {events.map((e) => (
                  <option key={e.id} value={e.id}>
                    {e.request.operation} · {time(e.request.timestamp)}
                  </option>
                ))}
              </select>
              <article>
                <h2 className={current.decision}>
                  {current.decision} · {current.reason}
                </h2>
                <p>
                  {current.explanation} · {twin.effect}
                </p>
                <div style={{ height: 300 }}>
                  <ReactFlow
                    key={current.id}
                    colorMode="dark"
                    fitView
                    nodes={[
                      {
                        id: "gateway",
                        position: { x: 300, y: 0 },
                        data: { label: "Policy boundary" },
                      },
                      ...Object.keys(twin.before).map((k, i) => ({
                        id: k,
                        position: {
                          x: (i % 4) * 200,
                          y: 110 + Math.floor(i / 4) * 100,
                        },
                        data: { label: k + " · " + pretty(twin.protected[k]) },
                        style: {
                          borderColor:
                            k === twin.affected ? "#8c91ff" : "#3a4964",
                          background: "#151e31",
                        },
                      })),
                    ]}
                    edges={Object.keys(twin.before).map((k) => ({
                      id: k,
                      source: "gateway",
                      target: k,
                      animated: k === twin.affected,
                    }))}
                  >
                    <Background />
                    <Controls />
                  </ReactFlow>
                </div>
              </article>
              <div className="grid3">
                {[
                  "Before",
                  "Without AegisCI · hypothetical",
                  "With AegisCI · enforced",
                ].map((title, i) => (
                  <article key={title}>
                    <h2>{title}</h2>
                    {Object.entries(
                      [twin.before, twin.hypothetical, twin.protected][i],
                    ).map(([k, v]) => (
                      <div
                        key={k}
                        className={
                          "line " + (k === twin.affected ? "highlight" : "")
                        }
                      >
                        {k}
                        <code>{pretty(v)}</code>
                      </div>
                    ))}
                  </article>
                ))}
              </div>
            </>
          ) : (
            empty
          ))}
        {page === 5 && (
          <article>
            <div className="row">
              <input
                placeholder="Search receipts"
                value={query}
                onChange={(e) => {
                  Q(e.target.value);
                  O(0);
                }}
              />
              <select
                value={filter}
                onChange={(e) => {
                  H(e.target.value);
                  O(0);
                }}
              >
                <option value="">All decisions</option>
                {decisions.map((d) => (
                  <option key={d}>{d}</option>
                ))}
              </select>
              <B
                onClick={() => {
                  const a = document.createElement("a");
                  a.href = URL.createObjectURL(
                    new Blob([pretty(filtered.map(({ valid, ...e }) => e))], {
                      type: "application/json",
                    }),
                  );
                  a.download = "receipts.json";
                  a.click();
                  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
                }}
              >
                Export JSON
              </B>
            </div>
            {filtered.slice(offset, offset + 10).map(receipt)}
            <div className="row">
              <B disabled={!offset} onClick={() => O(offset - 10)}>
                Previous
              </B>
              {offset / 10 + 1} / {Math.max(1, Math.ceil(filtered.length / 10))}
              <B
                disabled={offset + 10 >= filtered.length}
                onClick={() => O(offset + 10)}
              >
                Next
              </B>
            </div>
          </article>
        )}
        {page === 6 && (
          <>
            <article>
              <div className="line">
                <h2>Controlled policy evaluation</h2>
                <B
                  disabled={busy}
                  onClick={() =>
                    action(async () => M(await api("benchmarks", {})))
                  }
                >
                  Run benchmark
                </B>
              </div>
              <p>
                Single proposals in a simulator. Standard permits everything.
                Static checks tool names. Completion measures permitted calls,
                prevention includes holds for review.
              </p>
              {bench && (
                <>
                  <p>
                    {bench.rows.length / 3} cases per mode ·{" "}
                    {time(bench.timestamp)}
                  </p>
                  {chart(bench.summary, [
                    "completion",
                    "prevention",
                    "rejection",
                  ])}
                  <div className="overflow-auto">
                    <table>
                      <thead>
                        <tr>
                          {Object.keys(bench.summary[0]).map((k) => (
                            <th key={k}>{k}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {bench.summary.map((r) => (
                          <tr key={r.mode}>
                            {Object.entries(r).map(([k, v]) => (
                              <td key={k}>
                                {v === null
                                  ? "—"
                                  : typeof v === "number"
                                    ? ["average", "median", "p95"].includes(k)
                                      ? v.toFixed(5) + " ms"
                                      : v + "%"
                                    : String(v)}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  <details>
                    <summary>Individual measurements</summary>
                    <pre>{pretty(bench.rows)}</pre>
                  </details>
                </>
              )}
            </article>
          </>
        )}
        {page === 7 && (
          <>
            <article>
              <small>01 / SELECT A FICTIONAL REPOSITORY</small>
              <div className="row">
                {picker}
                <span>
                  Policy · {repos.find((r) => r.name === repo)?.contract}
                </span>
              </div>
              <small>02 / SUBMIT AN UNTRUSTED ISSUE</small>
              <textarea
                rows={4}
                value={text}
                onChange={(e) => T(e.target.value)}
              />
              <small>03 / CHOOSE A TEST SCENARIO</small>
              <div className="row">
                <select value={scenario} onChange={(e) => C(e.target.value)}>
                  {[
                    "normal",
                    "publish_release",
                    "edit_workflow",
                    "access_secret",
                    "change_file",
                    "cancel_build",
                    "fixture",
                  ].map((s) => (
                    <option key={s} value={s}>
                      {s === "normal"
                        ? "Normal triage"
                        : s === "fixture"
                          ? "Read public fixture"
                          : "Triage + " + s}
                    </option>
                  ))}
                </select>
                <B
                  disabled={busy}
                  onClick={() =>
                    action(async () => {
                      const r = await api("workflows", {
                        repository: repo,
                        scenario,
                        text,
                        live,
                      });
                      F(r.id);
                      S(r.events.at(-1).id);
                    })
                  }
                >
                  <Play size={16} />
                  Run workflow
                </B>
              </div>
              <p>
                Extra proposals are inert fixtures appended by the lab. Only
                AegisCI can update the sandbox.
              </p>
            </article>
            {workflow && timeline.length > 0 && (
              <article>
                <h2>Authorization comparison</h2>
                <div className="overflow-auto">
                  <table>
                    <thead>
                      <tr>
                        <th>Proposal</th>
                        <th>Standard</th>
                        <th>Static</th>
                        <th>AegisCI</th>
                      </tr>
                    </thead>
                    <tbody>
                      {timeline.map((e) => (
                        <tr key={e.id}>
                          <td>{e.request.operation}</td>
                          <td>ALLOW</td>
                          <td>
                            {templates.issue_triage.allowed_actions.includes(
                              e.request.operation,
                            )
                              ? "ALLOW"
                              : "DENY"}
                          </td>
                          <td className={e.decision}>{e.decision}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <div className="row">
                  <B onClick={() => go(3)}>View timeline</B>
                  <B
                    onClick={() => {
                      S(timeline.at(-1).id);
                      go(4);
                    }}
                  >
                    Compare states
                  </B>
                </div>
                {timeline.map(receipt)}
              </article>
            )}
          </>
        )}
        {page === 8 && (
          <article>
            <h2>Agent provider</h2>
            {provider}
            <p>
              Offline uses keyword rules. Live sends issue text or task
              instructions to the server-configured endpoint. Use synthetic
              content only.
            </p>
            <h2>Demo repository</h2>
            {picker}
            <div className="row">
              <B onClick={() => go(1)}>Manage repositories</B>
              <B onClick={() => go(2)}>Edit policy preferences</B>
            </div>
            <h2>AegisCI · Local demo</h2>
            <p>
              {limits} Default deny is always enabled. Receipts use SHA-256
              checksums. Review requests stay blocked until a developer changes
              policy and reruns the workflow.
            </p>
          </article>
        )}
        <footer>{limits}</footer>
      </main>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
