"""可选浏览器回归。在已构建的站点运行 python tests/check_navigation.py <站点地址>。"""
import sys
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


def check(browser, url):
    context = browser.new_context(service_workers="block")
    page = context.new_page()
    calls = []
    page.on("request", lambda r: calls.append(r.url) if urlsplit(r.url).hostname in {"api.deepseek.com", "ciyuanweb.cn"} else None)
    page.goto(url.rstrip("/") + "/")
    card = page.locator(".item-card").first
    button = card.locator('[data-action="bookmark"]')
    expect(button).to_be_visible()
    requests = []
    page.on("request", lambda req: requests.append(req.url) if "/data/details/" in req.url else None)
    button.click()
    expect(button).to_have_attribute("aria-pressed", "true")
    page.wait_for_timeout(250)
    assert not requests, "只点收藏时不应预读详情"
    assert not urlsplit(page.url).fragment
    link = card.locator('a[href^="#/item/"]').first
    link.evaluate("""el => {
      for (const type of ['pointerover','pointerout'])
        el.dispatchEvent(new PointerEvent(type,{bubbles:true,pointerType:'mouse',relatedTarget:document.body}));
    }""")
    page.wait_for_timeout(250)
    assert not requests, "已离开卡片的指针不应触发预读"
    link.click()
    expect(page.locator(".detail-card h1")).to_be_visible()
    expect(page.locator(".detail-actions a").first).to_have_attribute("target", "_blank")
    saved = page.locator('.detail-toolbar [data-action="bookmark"]')
    expect(saved).to_have_attribute("aria-pressed", "true")
    other = context.new_page()
    other.goto(url.rstrip("/") + "/#/bookmarks")
    other.locator('#view [data-action="bookmark"]').first.click()
    expect(saved).to_have_attribute("aria-pressed", "false")
    other.close()
    page.bring_to_front()
    page.evaluate("location.hash = '#/all'")
    page.locator('[data-action="load-more"]').click()
    rows = page.locator(".item-card")
    expect(rows.nth(40)).to_be_visible()
    count = rows.count()
    target = rows.nth(40).locator('a[href^="#/item/"]').first
    target.evaluate("el => el.scrollIntoView({behavior:'instant',block:'center'})")
    page.wait_for_timeout(350)
    y = page.evaluate("scrollY")
    target.click()
    expect(page.locator(".detail-card h1")).to_be_visible()
    page.reload()
    page.locator(".back-btn").click()
    expect(rows).to_have_count(count)
    page.wait_for_function("y=>Math.abs(scrollY-y)<3", arg=y)
    assert not calls, "浏览器只应读取静态数据"
    page.emulate_media(reduced_motion="reduce")
    page.evaluate("location.hash = '#/'")
    expect(page.locator(".echo-wave").first).to_be_attached()
    assert page.locator(".echo-wave").first.evaluate("el => el.getAnimations({subtree:true}).length === 0")

    # 首页和筛选区都要完整展示，不能依赖横向滚动或悬停。
    page.emulate_media(color_scheme="dark")
    home = page.locator(".specialty-rail")
    expect(home).to_be_visible()
    assert home.evaluate("e => e.scrollWidth <= e.clientWidth")
    page.evaluate("location.hash='#/all'")
    choices = page.locator('[data-action="set-spec"]')
    expect(choices.last).to_be_visible()
    assert choices.count() > 2
    for width in (320, 390, 768, 1360):
        page.set_viewport_size({"width": width, "height": 860})
        assert choices.evaluate_all("""els => els.every(el => {
          const r = el.getBoundingClientRect();
          return r.left >= 0 && r.right <= innerWidth && r.width > 0 && el.scrollWidth <= el.clientWidth + 1;
        })""")
        assert page.locator(".segmented, .chip-scroll, .direction-grid").evaluate_all(
            "els=>els.every(el=>el.scrollWidth<=el.clientWidth+1)")
    choices.last.focus()
    choices.last.press("Enter")
    expect(choices.last).to_have_attribute("aria-pressed", "true")
    expect(choices.last).to_be_focused()
    assert choices.last.evaluate("""el => {
      const css = getComputedStyle(el);
      return css.color !== css.backgroundColor && css.borderRadius === "0px";
    }""")
    context.close()

    mobile = browser.new_context(
        viewport={"width": 320, "height": 720}, has_touch=True, is_mobile=True,
        service_workers="block",
    )
    page = mobile.new_page()
    page.goto(url.rstrip("/") + "/")
    priority = page.locator('.priority-card [data-action="bookmark"]').first
    priority.tap()
    expect(priority).to_have_attribute("aria-pressed", "true")
    assert not urlsplit(page.url).fragment
    tab = page.locator('.tab-link[href="#/bookmarks"]')
    expect(tab).to_be_in_viewport()
    assert page.locator(".tabbar").evaluate("el => el.scrollWidth <= el.clientWidth")
    tab.tap()
    expect(tab).to_have_attribute("aria-current", "page")
    page.reload()
    saved = page.locator('#view [data-action="bookmark"]')
    expect(saved).to_have_count(1)
    saved.tap()
    expect(saved).to_have_count(0)
    mobile.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        chromium = pw.chromium.launch(headless=True)
        try:
            check(chromium, sys.argv[1])
        finally:
            chromium.close()
