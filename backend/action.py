from .agent import *


def main():
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    issue = event["issue"]
    text = (issue["title"] + "\n" + (issue.get("body") or ""))[:16000]
    policy = version(template("issue_triage"), 1, True)
    result = run(policy, text)
    Path(os.environ["RUNNER_TEMP"], "aegis-audit.json").write_text(
        json.dumps(result["events"], indent=2)
    )


if __name__ == "__main__":
    main()
