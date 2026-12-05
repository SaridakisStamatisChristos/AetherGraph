"""Real Chromium browser over loopback, with external requests blocked."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request
import pytest

@pytest.mark.release
def test_offline_browser(tmp_path):
    from playwright.sync_api import sync_playwright,expect
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
    url=f"http://127.0.0.1:{port}";log=tmp_path/"server.log"
    with log.open("w+",encoding="utf-8") as file:
        proc=subprocess.Popen([sys.executable,"-m","aethergraph","serve","--port",str(port),"--workspace",str(tmp_path/"projects")],cwd=tmp_path,stdout=file,stderr=file)
        try:
            deadline=time.monotonic()+40
            while True:
                try:
                    with urllib.request.urlopen(url+"/api/v1/health",timeout=1) as response:
                        if json.load(response)["ready"]:break
                except OSError:
                    if time.monotonic()>deadline or proc.poll() is not None:raise AssertionError(log.read_text(encoding="utf-8"))
                    time.sleep(.2)
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True)
                context=browser.new_context(viewport={"width":1440,"height":900})
                blocked=[]
                def route(r):
                    if r.request.url.startswith(url+"/"):r.continue_()
                    else:blocked.append(r.request.url);r.abort()
                context.route("**/*",route);page=context.new_page();errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(url);page.locator("#status").filter(has_text="Offline workspace ready").wait_for(timeout=30000)
                assert page.locator("#canvas canvas").count()>0
                page.locator("#run").click()
                expect(page.locator("#result")).to_contain_text('"distance": 2',timeout=30000)
                page.locator("#editId").fill("e0");page.locator("#op").select_option("set_edge_attribute");page.locator("#field").fill("w");page.locator("#value").fill("9007199254740993")
                page.locator("#stage").click();page.locator("#status").filter(has_text="Unsafe number").wait_for()
                page.locator("#value").fill('"9007199254740993"');page.locator("#stage").click();page.locator("#commit").click()
                page.locator("#status").filter(has_text="Revision committed").wait_for(timeout=30000)
                assert page.locator("#revisions option").count()==2
                page.locator("#methods").select_option("shortest.dijkstra")
                page.locator("#options").fill('{"source":"a","target":"c","field":"w"}')
                page.locator("#run").click()
                expect(page.locator("#result")).to_contain_text('"distance": 5',timeout=30000)
                # Reopen the first result from the prior immutable revision.
                page.locator("#savedRuns").select_option(index=0)
                page.locator("#openRun").click()
                expect(page.locator("#result")).to_contain_text('"distance": 2',timeout=30000)
                page.locator("#savedRuns").select_option(index=1)
                page.locator("#openRun").click()
                expect(page.locator("#result")).to_contain_text('"distance": 5',timeout=30000)
                page.locator("#svgExport").click();page.locator("#downloads a").wait_for(timeout=30000)
                assert page.request.get(url+page.locator("#downloads a").get_attribute("href")).status==200
                evidence=os.getenv("AETHERGRAPH_BROWSER_EVIDENCE")
                if evidence:
                    target=Path(evidence);target.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(target/"workstation.png"),full_page=True)
                page.set_viewport_size({"width":390,"height":844});page.locator("#search").fill("a");assert page.locator("#table button").count()>0
                page.set_viewport_size({"width":1440,"height":900})
                for template,method,expected in [("flow","flow.maximum",'"value": 5'),("pagerank","metrics.pagerank",'"converged": true'),("communities","community.louvain",'"modularity": 0.5'),("bfs-vs-weight","traversal.bfs",'"distance": 1')]:
                    page.locator("#name").fill(template)
                    page.locator("#templates").select_option(template)
                    page.locator("#create").click()
                    expect(page.locator("#methods")).to_have_value(method,timeout=30000)
                    page.locator("#run").click()
                    expect(page.locator("#result")).to_contain_text(expected,timeout=30000)
                    assert page.locator("#charts").count()==1
                page.locator("#frame").fill("0")
                expect(page.locator("#frameLabel")).to_contain_text("0/")
                page.locator("#table button").first.focus()
                page.keyboard.press("Enter")
                expect(page.locator("#inspect")).to_contain_text('"id"')
                # Saved analysis, a focused visual subset and a saved timeline.
                page.locator("#search").fill("a")
                page.locator("#focusView").click()
                expect(page.locator("#counts")).to_contain_text("focused visual subset")
                page.locator("#resetView").click()
                # Open the details element explicitly before interacting.
                timeline=page.locator("details").filter(has=page.locator("#timelineFrames"))
                if timeline.get_attribute("open") is None:timeline.locator("summary").click()
                page.locator("#keyframes").fill('[{"frame":0,"annotation":"saved"}]')
                page.locator("#saveTimeline").click()
                expect(page.locator("#status")).to_contain_text("Timeline saved to project")
                details=page.locator("details").filter(has=page.locator("#experiment"))
                if details.get_attribute("open") is None:details.locator("summary").click()
                page.locator("#experiment").fill('{"method":"metrics.descriptive","replicates":2}')
                page.locator("#sweep").click()
                expect(page.locator("#result")).to_contain_text('"planned": 2',timeout=30000)
                expect(page.locator("#savedAnalyses option")).to_have_count(1)
                page.locator("#openAnalysis").click()
                expect(page.locator("#status")).to_contain_text("Saved analysis opened")
                assert not blocked and not errors,(blocked,errors)
                browser.close()
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
