"""功能：照使用者會做的事，一項一項真的點過"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from data import EVENTS, FEATURED  # noqa: E402
from server import BASE, Report, browser  # noqa: E402

SLUG = "pokemon-craft-exhibition-songshan-2027"


def shown(page):
    """畫面上的活動數，和標題寫的數字要一樣"""
    n = page.locator(".card:visible").count()
    assert n == int(page.inner_text("#n")), (n, page.inner_text("#n"))
    return n


def home_filters(r, page):
    page.goto(BASE)
    total = shown(page)
    r.check(total >= len(EVENTS) - 3, f"首頁活動數 {total}")
    for value, test in {
        "2027-02": lambda e: e["start"] < "2027-03-01" and (not e["end"] or e["end"] >= "2027-02-01"),
        "2027-03": lambda e: not e["end"] or e["end"] >= "2027-03-01",
    }.items():
        page.click(f'#filters [data-v="{value}"]')
        r.check(shown(page) == sum(map(test, EVENTS)), f"月份 {value} {shown(page)}")
    page.click('#filters [data-k=when][data-v="all"]')
    for t in ("exhibition", "popup", "cafe", "convention"):
        page.click(f'#filters [data-v="{t}"]')
        r.check(shown(page) == sum(e["type"] == t for e in EVENTS), f"類型 {t} {shown(page)}")
    page.click('#filters [data-k=type][data-v="all"]')
    page.click("#filters [data-k=free]")
    r.check(shown(page) == sum(e["rule"] == "free" for e in EVENTS), "免費入場")
    page.click("#filters [data-k=free]")
    for v in ("weekend", "future"):
        page.click(f'#filters [data-v="{v}"]')
        r.check(0 < shown(page) < total, f"時間 {v}")
    page.click('#filters [data-k=when][data-v="all"]')
    for q in ("寶可夢", "松菸", "三創", "找不到的字", "CHIIKAWA", "南港"):
        n = page.evaluate(
            """q => EV.filter(e => !(e.end && e.end < '2026-12-25') && (e.name + e.word + e.ipname + e.vname + e.vshort + e.district + e.tname).toLowerCase().includes(q.toLowerCase())).length""",
            q,
        )
        page.fill("#q", q)
        got = shown(page)
        r.check(got == n, f"搜尋 {q}：{got}，應該是 {n}")
        r.check(page.is_visible("#none") == (n == 0), f"搜尋 {q} 的空白提示")
    page.fill("#q", "")
    r.check(shown(page) == total, "清掉搜尋要全部回來")


def drawer(r, page):
    page.goto(BASE)
    total = shown(page)
    for opener in (".tab", ".more"):
        page.click(opener)
        page.wait_for_timeout(350)
        r.check(page.is_visible("#drawer"), f"{opener} 打開篩選")
        page.keyboard.press("Escape")
        page.wait_for_timeout(350)
        r.check(not page.is_visible("#drawer"), "Esc 關閉篩選")
    page.click(".tab")
    page.wait_for_timeout(350)
    for v in ("huashan", "songyan", "exhibition"):
        page.click(f'#drawer [data-v="{v}"]')
    want = sum(e["venue"] in ("huashan", "songyan") and e["type"] == "exhibition" for e in EVENTS)
    r.check(int(page.inner_text("[data-res]")) == want, "場館複選加類型")
    page.click(".go2")
    page.wait_for_timeout(350)
    r.check(shown(page) == want, "關閉後的活動數")
    r.check(page.locator("#picked .chip").count() == 2, "已選標籤")
    r.check(page.inner_text(".tab small") == "3", "拉籤上的數字")
    page.locator("#picked .chip").first.click()
    r.check(page.locator("#picked .chip").count() == 1, "點標籤取消篩選")
    page.click(".tab")
    page.wait_for_timeout(350)
    page.click("[data-clear]")
    page.click("[data-close]")
    page.wait_for_timeout(350)
    r.check(shown(page) == total, "全部清除")
    # 其他頁點了是換頁
    page.goto(BASE + "about/")
    page.click(".tab")
    page.wait_for_timeout(350)
    r.check(not page.is_visible('#drawer [data-v="weekend"]'), "內頁不顯示只有首頁能用的篩選")
    page.click('#drawer [data-v="huashan"]')
    page.wait_for_url("**/venues/huashan-1914/")
    for path in ("check/", f"events/{SLUG}/"):
        page.goto(BASE + path)
        r.check(page.locator(".tab:visible").count() == 0, f"{path} 不該有拉籤")


def back_to_top(r, page):
    for path in ("", "venues/songshan/", f"events/{SLUG}/"):
        page.goto(BASE + path)
        page.wait_for_timeout(400)
        r.check(not page.is_visible(".up"), f"/{path} 在最上面時不該出現回頂部")
        page.evaluate("scrollTo({top: document.body.scrollHeight, behavior: 'instant'})")
        page.wait_for_timeout(500)
        far = page.evaluate("scrollY > innerHeight * 0.8")
        r.check(page.is_visible(".up") == far, f"/{path} 往下捲後的回頂部")
        if far:
            page.click(".up")
            page.wait_for_function("scrollY === 0", timeout=5000)
            page.wait_for_timeout(500)
            r.check(not page.is_visible(".up"), f"/{path} 回到最上面後要收起來")


def category_links(r, page):
    """場館、作品頁下方只放同類的連結，不放月份"""
    for path, kind in (("venues/songshan/", "venue"), ("ip/pokemon/", "ip"), ("month/2027-01/", "month")):
        page.goto(BASE + path)
        got = page.eval_on_selector_all(
            "main .stack .chip[data-g]", "l => [...new Set(l.map(x => x.dataset.g))]"
        )
        r.check(got == [kind], f"/{path} 下方連結 {got}")
    for path, kind in (("venues/songshan/", "venue"), ("ip/pokemon/", "ip")):
        page.goto(BASE + path)
        page.click(f'main [data-open="{kind}"]')
        page.wait_for_timeout(400)
        first = page.locator(f'#drawer [data-g="{kind}"]').first
        r.check(first.is_visible() and first.bounding_box()["y"] < 900, f"/{path} 打開全部分類")
        n = page.locator(f'#drawer [data-g="{kind}"]').count()
        r.check(str(n) in page.inner_text(f'main [data-open="{kind}"]'), f"/{path} 按鈕上的數字 {n}")


def board(r, page):
    page.goto(BASE)
    names = {e["slug"]: e for e in EVENTS}
    for i, slug in enumerate(FEATURED):
        page.hover(f'[data-pick="{slug}"]')
        page.wait_for_timeout(1900)
        word = page.evaluate(
            "[...document.querySelectorAll('.word3 .fl')].map(x=>x.children[0].textContent).join('').trim()"
        )
        r.check(word == names[slug]["word"], f"翻牌 {word}")
        r.check(page.locator(".big.now").get_attribute("data-slug") == slug, f"精選 {slug}")
        days = page.evaluate(
            "[...document.querySelectorAll('.num .fl')].map(x=>x.children[0].textContent).join('')"
        )
        r.check(days.isdigit() and int(days) > 0, f"倒數 {days}")
    page.mouse.move(5, 5)
    page.wait_for_timeout(5600)
    r.check(page.locator(".big.now").get_attribute("data-slug") != FEATURED[-1], "自動輪播")


def motion(r, page):
    page.goto(BASE)
    x = lambda: page.evaluate("document.querySelector('.mq div').style.transform")
    a = x()
    page.wait_for_timeout(200)
    r.check(a != x(), "跑馬燈會動")
    page.mouse.move(300, 300)
    page.mouse.move(700, 330, steps=8)
    page.wait_for_timeout(500)
    r.check("off" not in page.get_attribute("#ring", "class"), "外圈游標")
    card = page.locator(".card:visible").nth(4)
    card.scroll_into_view_if_needed()
    card.hover()
    page.wait_for_timeout(1000)
    r.check(page.locator(".pop.in").count() == 3, "貼紙")
    near = page.evaluate(
        "c => {const p=document.querySelector('#pin').getBoundingClientRect(),b=c.getBoundingClientRect();"
        "return p.left>b.left&&p.right<b.right&&Math.abs(p.bottom-b.top)<12}",
        card.element_handle(),
    )
    r.check(near, "圖釘跳到這張票上")
    # 沒有東西在動時要停下來
    page.evaluate("scrollTo(0, document.body.scrollHeight)")
    page.mouse.move(400, 860)
    page.wait_for_timeout(1500)
    count = page.evaluate(
        "() => new Promise(done => {let n=0;const f=requestAnimationFrame;"
        "window.requestAnimationFrame=c=>{n++;return f(c)};setTimeout(()=>done(n),600)})"
    )
    r.check(count == 0, f"閒置時還在跑動畫 {count} 次")


def check_page(r, page):
    page.goto(BASE + "check/")
    page.click("text=載入範例清單")
    r.check(page.locator(".chk").count() == 4, "範例清單")
    r.check(page.locator('#days [aria-pressed="true"]').count() == 1, "只亮一顆日期")
    for t in ("今天", "下週末", "這週末"):
        page.click(f"#days >> text={t}")
        r.check(t in page.inner_text('#days [aria-pressed="true"]'), f"選 {t}")
    page.click(".chip.cal")
    page.click('[aria-label="下個月"]')
    page.click('[aria-label="下個月"]')
    page.click('button[data-d="2027-02-05"]')
    page.click('button[data-d="2027-02-08"]')
    r.check("2/5–2/8" in page.inner_text(".day"), "日曆選期間")
    page.click(".done")
    r.check(not page.is_visible("#cal"), "選好了要收起日曆")
    page.reload()
    r.check("2/5–2/8" in page.inner_text(".day"), "重新整理後還記得")
    ready = lambda: page.locator(".chk.ok").count()
    before = ready()
    page.locator(".chip.act", has_text="我買好票了").first.click()
    r.check(ready() == before + 1, "標記買好票後變成可以直接去")
    page.locator("text=取消標記").first.click()
    r.check(ready() == before, "取消標記")
    page.click("text=複製清單分享給朋友")
    page.wait_for_selector("text=已複製，貼給朋友吧")
    text = page.evaluate("navigator.clipboard.readText()")
    r.check("2/5（五）–2/8（一） 想去" in text and "events=" in text, "分享文字")
    page.evaluate("localStorage.clear()")
    page.goto(text.split("\n")[-1])
    r.check(page.locator(".chk").count() == 4 and "2/5–2/8" in page.inner_text(".day"), "朋友打開分享連結")
    page.locator(".chk >> text=移出清單").first.click()
    r.check(page.locator(".chk").count() == 3, "移出清單")
    arrow = page.locator(".chk .vr i").first.bounding_box()
    page.mouse.click(arrow["x"] + 10, arrow["y"] + 10)
    page.wait_for_url("**/events/**")
    # 休館日和已結束
    page.goto(BASE + f"check/?date=2027-02-05&events={SLUG},haikyu-10th-exhibition-songshan-2026")
    text = page.inner_text("#out")
    r.check("還沒開始" in text and "這天休館" in text, "還沒開始、休館日")
    page.goto(BASE + "check/?date=2027-04-01&events=chiikawa-clinic-huashan-2026")
    r.check("已經在 1/10 結束" in page.inner_text("#out"), "已結束")
    page.goto(BASE + "check/?date=亂打&to=x&events=沒有這個")
    r.check(page.is_visible("text=清單還是空的"), "亂打的網址")


def list_flow(r, page):
    page.goto(BASE)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.locator(".stub:visible").nth(0).click()
    page.locator(".stub:visible").nth(1).click()
    r.check(page.inner_text("[data-count]") == "2", "首頁加入清單")
    page.click("nav .hot")
    page.wait_for_url("**/check/")
    r.check(page.locator(".chk").count() == 2, "清單帶到我的清單頁")
    page.locator(".chk h3 a").first.click()
    page.wait_for_url("**/events/**")
    r.check(page.inner_text("aside [data-add]") == "已加入 ✓", "活動頁知道已加入")
    page.locator(".crumb a").nth(1).click()
    page.wait_for_url("**/type/**")
    page.locator(".crumb a").first.click()
    page.wait_for_url(BASE)


def phone(r, b, errors):
    c = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    page = c.new_page()
    page.on("pageerror", lambda e: errors.append("手機 " + str(e)))
    page.goto(BASE)
    r.check(page.locator("#ring").count() == 0, "手機不該有滑鼠游標")
    pick = page.locator("[data-pick]").nth(1)
    pick.tap()
    page.wait_for_timeout(1500)
    r.check(page.url == BASE and "now" in pick.get_attribute("class"), "手機點精選先翻牌")
    page.locator(".big.now a").tap()
    page.wait_for_url("**/events/**")
    page.goto(BASE)
    page.tap(".tab")
    page.wait_for_timeout(350)
    page.tap('#drawer [data-v="cafe"]')
    page.tap(".go2")
    page.wait_for_timeout(350)
    r.check(shown(page) == sum(e["type"] == "cafe" for e in EVENTS), "手機篩選")
    page.locator(".card:visible .stub").first.tap()
    r.check(page.inner_text("[data-count]") == "1", "手機加入清單")
    page.locator(".card:visible .go").first.tap()
    page.wait_for_url("**/events/**")
    c.close()


def special(r, b, errors):
    # 關掉 JavaScript：活動、連結、內容都還在
    c = b.new_context(java_script_enabled=False)
    page = c.new_page()
    page.goto(BASE)
    r.check(page.locator(".card a.go").count() == len(EVENTS), "沒有 JS 也看得到全部活動")
    page.goto(BASE + f"events/{SLUG}/")
    r.check(page.is_visible(".info") and page.is_visible(".qa"), "沒有 JS 也看得到活動內容")
    c.close()
    # 減少動態
    c = b.new_context(reduced_motion="reduce")
    page = c.new_page()
    page.on("pageerror", lambda e: errors.append("減少動態 " + str(e)))
    page.goto(BASE)
    r.check(page.locator("#ring").count() == 0, "減少動態時不跑滑鼠特效")
    c.close()
    # 瀏覽器不給存資料
    c = b.new_context()
    c.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})")
    page = c.new_page()
    page.on("pageerror", lambda e: errors.append("不能存資料 " + str(e)))
    page.goto(BASE)
    page.locator(".stub").first.click()
    r.check(page.inner_text("[data-count]") == "1", "不能存資料時還是能用")
    c.close()
    # 單檔預覽
    c = b.new_context()
    c.route("https://**", lambda x: x.abort())
    page = c.new_page()
    page.on("pageerror", lambda e: errors.append("預覽 " + str(e)))
    page.goto((ROOT / "preview/index.html").as_uri())
    page.locator(".card:visible a").first.click()
    page.wait_for_timeout(300)
    r.check("#events-" in page.url and page.is_visible(".info"), "預覽換頁")
    c.close()


def transitions(r, page):
    page.add_init_script("addEventListener('pagereveal',e=>{window.VT=!!e.viewTransition})")
    page.goto(BASE)
    page.wait_for_timeout(400)
    for s in (".card .go", ".near", ".logo"):
        page.locator(s).first.click()
        page.wait_for_timeout(1300)
        r.check(page.evaluate("window.VT") is True, f"換頁動畫 {s}")


def main():
    r, errors = Report(), []
    with browser() as b:
        for job in (
            home_filters,
            drawer,
            back_to_top,
            category_links,
            board,
            motion,
            check_page,
            list_flow,
            transitions,
        ):
            c = b.new_context(
                viewport={"width": 1440, "height": 900}, permissions=["clipboard-read", "clipboard-write"]
            )
            page = c.new_page()
            page.on("pageerror", lambda e: errors.append(f"{job.__name__} {e}"))
            try:
                job(r, page)
            except Exception as e:  # 一項壞掉不影響其他項
                r.check(False, f"{job.__name__} 中斷：{str(e)[:300]}")
            c.close()
        phone(r, b, errors)
        special(r, b, errors)
    r.check(not errors, f"程式錯誤 {errors}")
    return r.done("功能")


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
