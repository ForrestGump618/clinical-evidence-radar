"""可选 Playwright 回归：python scripts/check_interactions.py 静态目录或已发布站点 URL。"""
from __future__ import annotations

import functools
import os
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def exercise(browser, base, width):
    context = browser.new_context(color_scheme="light", viewport={"width": width, "height": 880})
    page = context.new_page()
    origin = urlsplit(base).netloc
    errors, requests = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: requests.append(r.url))
    # 只检查站内交互，不触发线上计数、评论或外站跳转。
    page.route("**/*", lambda r: r.continue_() if urlsplit(r.request.url).netloc == origin else r.abort())
    page.goto(base)
    page.set_default_timeout(14000)
    expect(page.locator(".hero-title")).to_be_visible()
    assert not any("search.json" in url or "quick.json" in url for url in requests)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.locator(".hero-desc, .hero-card + .section .section-sub")).to_have_count(0)
    with page.expect_response("**/data/version.json*"):
        page.reload()
    expect(page.locator(".hero-title")).to_be_visible()
    assert sum("start.json" in url for url in requests) == 1
    page.locator('[data-action="track"]').click()
    page.locator("#search-input").fill("NCT03737643")
    expect(page.locator(".search-row").first).to_be_visible()
    assert not any("search.json" in url for url in requests)
    page.locator("#search-save").click()
    expect(page.locator("[data-saved]")).to_have_text("NCT03737643")
    page.locator("#search-clear").click()
    page.locator("[data-saved]").click()
    page.locator("#search-share").click()
    expect(page.locator(".toast-region")).to_contain_text("链接已复制")
    page.locator("#search-scope").check()
    expect(page.locator(".search-row").first).to_be_visible()
    assert any("search.json" in url for url in requests)
    page.locator("#search-close").click()
    page.goto(base + "#/search?q=NCT03737643&type=trial&scope=quick")
    expect(page.locator("#search-type")).to_have_value("trial")
    expect(page.locator(".search-row")).to_have_count(1)
    page.locator(".search-row").first.click()
    expect(page.locator(".detail-card")).to_be_visible()
    expect(page.locator(".origin-links")).to_contain_text("NCT03737643")
    page.locator("#theme-toggle").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    assert page.evaluate("localStorage.getItem('shokax-color-scheme')") == "dark"
    tab = context.new_page()
    tab.route("**/*", lambda r: r.continue_() if urlsplit(r.request.url).netloc == origin else r.abort())
    tab.goto(base)
    expect(tab.locator("html")).to_have_attribute("data-theme", "dark")
    tab.evaluate("localStorage.setItem('ce-theme','dark');localStorage.setItem('shokax-color-scheme','light')")
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    tab.evaluate("localStorage.removeItem('shokax-color-scheme')")
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    tab.evaluate("localStorage.removeItem('ce-theme')")
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    page.emulate_media(color_scheme="dark")
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    tab.close()
    page.goto(base + "#/all")
    page.locator('[data-action="set-type"][data-value="trial"]').click()
    page.locator('[data-action="set-spec"][data-value="oncology"]').click()
    expect(page.locator(".item-card").first).to_be_visible()
    expect(page.locator(".result-line")).to_contain_text("已显示")
    page.goto(base + "#/conferences")
    expect(page.locator(".page-title")).to_have_text("关键临床会议")
    expect(page.locator(".section").first).to_contain_text("近期会议报告")
    page.goto(base + "#/about")
    expect(page.locator(".source-list")).to_contain_text("Europe PMC")
    page.locator(".network-toggle").click()
    expect(page.locator(".network-link")).to_have_count(4)
    expect(page.locator(".network-link").first).to_have_attribute("href", "https://forrestgump618.github.io/")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    print(f"{width}px: OK ({len(requests)} requests throughout test)")
    context.close()


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "dist"
    server = None
    if target.startswith("https://"):
        base = target.rstrip("/") + "/"
    else:
        assert (Path(target) / "index.html").exists()
        handler = functools.partial(QuietHandler, directory=target)
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, channel=os.getenv("CE_BROWSER_CHANNEL"))
            for width in [1366, 390]:
                exercise(browser, base, width)
            browser.close()
    finally:
        if server:
            server.shutdown()
