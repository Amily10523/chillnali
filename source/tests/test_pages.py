"""每一頁都用電腦和手機打開一次：沒有錯誤、不會左右捲、內容都在、沒有缺字"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from data import EVENTS, VENUES  # noqa: E402
from server import BASE, DIST, Report, browser  # noqa: E402

SCREENS = {"電腦": (1440, 900), "平板": (820, 1180), "手機": (390, 844), "小手機": (320, 640)}

# 找出切掉的字：文字比按鈕、票券寬
CUT = """() => [...document.querySelectorAll('.btn,.chip,.tag,.seg b,.seg small,.stub,h3,td')]
  .filter(x => x.offsetParent && x.scrollWidth > x.clientWidth + 2 && getComputedStyle(x).display !== 'inline')
  .map(x => x.className + ':' + x.textContent.slice(0, 20))"""


def main():
    r = Report()
    paths = sorted(str(f.relative_to(DIST))[: -len("index.html")] for f in DIST.rglob("index.html"))
    events = {f"events/{e['slug']}/": e for e in EVENTS}
    with browser() as b:
        for name, (w, h) in SCREENS.items():
            phone = w < 500
            c = b.new_context(viewport={"width": w, "height": h}, has_touch=phone, is_mobile=phone)
            page = c.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)
            page.on("response", lambda x: errors.append(f"{x.status} {x.url}") if x.status >= 400 else None)
            page.on(
                "request",
                lambda x: (
                    errors.append("外部檔案 " + x.url) if not x.url.startswith((BASE, "data:")) else None
                ),
            )
            for path in paths:
                errors.clear()
                page.goto(BASE + path)
                page.evaluate("document.fonts.ready.then(() => 1)")
                where = f"{name} /{path}"
                r.check(not errors, f"{where} 錯誤 {errors[:2]}")
                over = page.evaluate("document.documentElement.scrollWidth - innerWidth")
                r.check(over <= 0, f"{where} 太寬 {over}px")
                r.check(
                    page.evaluate("document.fonts.check('900 40px \"Chiron GoRound TC\"', '展')"),
                    f"{where} 字型",
                )
                cut = page.evaluate(CUT)
                r.check(not cut, f"{where} 字被切掉 {cut[:3]}")
                if path in events:
                    _event(r, page, events[path], where)
            c.close()
    print(f"{len(paths)} 頁 × {len(SCREENS)} 種螢幕")
    return r.done("每一頁")


def _event(r, page, e, where):
    text = page.inner_text("main")
    for need in (
        e["name"],
        VENUES[e["venue"]][3],
        e["price"],
        e["entry"],
        e["hours"],
        e["bonus"],
        e["note"],
        e["age"],
        *e["hi"],
    ):
        r.check(need in text, f"{where} 少了「{need}」")
    out = page.eval_on_selector_all("[data-out]", "l => l.map(a => a.href)")
    r.check(len(out) == len(e["src"]), f"{where} 來源數量 {len(out)}")
    r.check(page.locator(".near").count() >= 1 or "目前沒有其他活動" in text, f"{where} 同區活動")
    button = page.locator("aside [data-add]")
    button.click()
    r.check(button.inner_text() == "已加入 ✓", f"{where} 加入清單")
    r.check(page.inner_text("[data-count]") == "1", f"{where} 清單數量")
    button.click()
    r.check(page.inner_text("[data-count]") == "0", f"{where} 移出清單")
    with page.expect_download() as d:
        page.click("[data-ics]")
    ics = Path(d.value.path()).read_text(encoding="utf-8")
    r.check(
        f"DTSTART;VALUE=DATE:{e['start'].replace('-', '')}" in ics and e["name"][:6] in ics, f"{where} 行事曆"
    )


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
