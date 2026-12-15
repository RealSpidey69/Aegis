"""Run against a disposable local server with ADMIN_TOKEN set."""

import os
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    p = b.new_page()
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.set_default_timeout(5000)
    p.goto("http://127.0.0.1:8000")
    p.get_by_label("Developer token").fill(os.environ["ADMIN_TOKEN"])

    def click(name):
        p.get_by_role("button", name=name, exact=True).first.click()

    click("Open console")
    click("Demo lab")
    click("Run workflow")
    click("Compare states")
    p.get_by_text("Without AegisCI · hypothetical").wait_for()
    click("Live monitor")
    p.get_by_text("FIRST BOUNDARY CROSSING").wait_for()
    click("Audit explorer")
    p.locator("summary").first.click()
    click("Verify receipt")
    p.get_by_text("Checksum matches").wait_for()
    click("Intent studio")
    click("Save draft")
    p.get_by_text("Draft saved for review").wait_for()
    p.locator("summary").first.click()
    click("Approve version")
    p.get_by_text("Version approved").wait_for()
    click("Benchmarks")
    click("Run benchmark")
    p.get_by_text("Individual measurements").wait_for()
    p.set_viewport_size({"width": 390, "height": 844})
    for page in [
        "Overview",
        "Intent studio",
        "Live monitor",
        "Digital twin",
        "Benchmarks",
        "Repositories",
        "Demo lab",
        "Settings",
        "Audit explorer",
    ]:
        p.locator("nav").get_by_text(page, exact=True).click()
        p.wait_for_timeout(150)
        assert p.evaluate("document.body.scrollWidth") <= 390, page
    assert not errors, errors
    b.close()
