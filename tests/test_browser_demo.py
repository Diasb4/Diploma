"""Stateful browser smoke test for a freshly seeded, dedicated demo database."""

import csv
import os
from pathlib import Path

import pytest


@pytest.mark.skipif(not os.getenv("MAS_BROWSER_URL") or not os.getenv("MAS_DEMO_PASSWORD"),
                    reason="Start the seeded demo backend and frontend to run the browser test")
def test_predefense_browser_workflow():
    playwright = pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import expect
    expect.set_options(timeout=60000)

    url = os.environ["MAS_BROWSER_URL"]
    password = os.environ["MAS_DEMO_PASSWORD"]
    evidence = Path(os.environ["MAS_BROWSER_EVIDENCE_DIR"]) if os.getenv("MAS_BROWSER_EVIDENCE_DIR") else None
    if evidence:
        evidence.mkdir(parents=True, exist_ok=True)

    with playwright.sync_playwright() as session:
        browser = session.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        context.set_default_timeout(60000)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def login(username):
            page.goto(url)
            page.get_by_label("Username").fill(username)
            page.get_by_label("Password").fill(password)
            page.get_by_role("button", name="Sign in", exact=True).click()

        def navigate(name, mobile=False):
            if mobile:
                page.get_by_role("button", name="Open menu").click()
            page.get_by_role("navigation").get_by_role("button", name=name, exact=True).click()

        def screenshot(name):
            if evidence:
                page.evaluate("window.scrollTo(0, 0)")
                page.screenshot(path=str(evidence / f"{name}.png"), full_page=True)

        def no_page_overflow():
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")

        def logout():
            page.get_by_role("button", name="Sign out").click()
            expect(page.get_by_role("heading", name="Sign in to MAS")).to_be_visible()

        login("demo-student-1")
        expect(page.get_by_role("heading", name="Thesis proposal")).to_be_visible()
        expect(page.get_by_label("Title")).to_have_value("Explainable text classification for support tickets")
        page.get_by_role("button", name="Submit proposal").click()
        expect(page.get_by_text("Proposal submitted.")).to_be_visible()
        expect(page.locator(".recommendation-card")).to_have_count(3)
        if os.environ.get("MAS_BROWSER_MODEL") == "bge-m3":
            expect(page.locator(".model-note")).to_contain_text("BAAI/bge-m3@5617a9f61b028005a4858fdac845db406aefb181")
        screenshot("student-proposal")
        page.set_viewport_size({"width": 360, "height": 800})
        no_page_overflow()
        screenshot("student-proposal-mobile")
        page.locator(".recommendation-card").filter(has_text="Demo supervisor — AI").get_by_role("button", name="Add to my list").click()
        expect(page.get_by_role("heading", name="Preferences")).to_be_visible()
        page.locator(".supervisor-row").filter(has_text="Demo supervisor — Software").get_by_role("button", name="Add", exact=True).click()
        page.get_by_role("button", name="Move Demo supervisor — Software up").click()
        expect(page.locator(".rank-row").first).to_contain_text("Demo supervisor — Software")
        page.get_by_role("button", name="Submit preferences").click()
        expect(page.get_by_text("Preferences accepted.")).to_be_visible()
        no_page_overflow()
        screenshot("student-preferences-mobile")
        page.set_viewport_size({"width": 1440, "height": 900})
        page.reload()
        expect(page.get_by_role("heading", name="Thesis proposal")).to_be_visible()
        navigate("Preferences")
        expect(page.locator(".rank-row").first).to_contain_text("Demo supervisor — Software")
        screenshot("student-preferences")
        navigate("Results")
        expect(page.get_by_text("Results are not published yet")).to_be_visible()
        logout()

        login("demo-supervisor-4")
        expect(page.get_by_role("heading", name="Research profile")).to_be_visible()
        page.get_by_label("Proposed student capacity").fill("1")
        page.get_by_role("button", name="Save profile").click()
        expect(page.get_by_text("Research profile and proposed capacity saved.")).to_be_visible()
        screenshot("supervisor-profile")
        logout()

        login("demo-coordinator")
        expect(page.get_by_role("heading", name="Cycle setup")).to_be_visible()
        page.locator("tr").filter(has_text="Demo supervisor — Data").get_by_role("button", name="Approve").click()
        expect(page.get_by_text("Capacity approved.")).to_be_visible()
        screenshot("coordinator-setup")
        navigate("Allocation")
        page.get_by_role("button", name="Save as new version").click()
        expect(page.get_by_text("Ranking policy approved.")).to_be_visible()
        page.get_by_role("button", name="Freeze inputs").click()
        expect(page.get_by_text("Inputs frozen.")).to_be_visible()
        page.get_by_role("button", name="Run allocation").click()
        expect(page.locator(".validation.passed")).to_have_count(4)
        if os.environ.get("MAS_BROWSER_MODEL") == "bge-m3":
            expect(page.locator(".model-note").filter(has_text="Algorithm")).to_contain_text("BAAI/bge-m3@5617a9f61b028005a4858fdac845db406aefb181")
        expect(page.get_by_role("button", name="Publish allocation")).to_be_enabled()
        screenshot("coordinator-draft")
        page.set_viewport_size({"width": 360, "height": 800})
        no_page_overflow()
        screenshot("coordinator-draft-mobile")
        page.set_viewport_size({"width": 1440, "height": 900})
        page.get_by_role("button", name="Publish allocation").click()
        expect(page.get_by_text("Allocation published.")).to_be_visible()
        expect(page.get_by_role("button", name="Export CSV")).to_be_enabled()
        with page.expect_download() as downloaded:
            page.get_by_role("button", name="Export CSV").click()
        with open(downloaded.value.path(), encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        assert len(rows) == 6
        assert {row["outcome"] for row in rows} == {"assigned", "unmatched", "ineligible"}
        screenshot("coordinator-published")
        navigate("Audit log")
        expect(page.get_by_text("allocation published", exact=True)).to_be_visible()
        screenshot("audit-log")
        logout()

        login("demo-student-1")
        expect(page.get_by_role("heading", name="Thesis proposal")).to_be_visible()
        navigate("Results")
        expect(page.get_by_role("heading", name="Demo supervisor — Software")).to_be_visible()
        screenshot("student-result")
        logout()
        login("demo-supervisor-2")
        expect(page.get_by_role("heading", name="Research profile")).to_be_visible()
        navigate("Assigned students")
        expect(page.get_by_text("Demo Student 1", exact=True)).to_be_visible()
        screenshot("supervisor-result")
        assert not errors, errors
        context.close()
        browser.close()
