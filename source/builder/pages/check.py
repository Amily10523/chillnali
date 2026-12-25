"""我的清單。結果依每個人的清單產生，所以這頁不給搜尋引擎收錄"""

from ..link import link
from ..parts import band
from ..settings import NAME


def check():
    main = (
        band("我的清單", "<p>選一天或一段期間，看清單裡哪些活動能去。</p>")
        + '<section class="stack" id="check"><h2>哪天有空？</h2><div class="row" id="days"></div>'
        '<div id="cal" hidden></div><div class="stack" id="out"></div>'
        f'<p><a class="btn" href="{link("")}">再去挑活動</a></p></section>'
    )
    return f"我的清單｜{NAME}", "選一天，看清單裡哪些活動能去、哪些要先預約。", main, []
