"""這天想去哪。結果依每個人的清單產生，所以這頁不給搜尋引擎收錄"""

from ..link import link
from ..settings import NAME


def check():
    main = (
        '<section class="hero"><h1>這天想去哪</h1>'
        "<p>把想去的活動加進清單，選一天或一段期間，馬上知道哪些能去。</p></section>"
        '<section class="stack" id="check"><h2>哪天有空？</h2><div class="row" id="days"></div>'
        '<div id="cal" hidden></div><div class="stack" id="out"></div>'
        f'<p><a class="btn" href="{link("")}">再去挑活動</a></p></section>'
    )
    return f"這天想去哪｜{NAME}", "選一天，看清單裡哪些活動能去、哪些要先預約。", main, []
