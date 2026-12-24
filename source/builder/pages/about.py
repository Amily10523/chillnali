"""關於趣哪裡"""

from .. import schema
from ..parts import crumb
from ..settings import NAME

QA = [
    (
        "為什麼做這個網站？",
        "我們平常會收藏很多展覽，真的有空時卻翻不到，只好重新查展期和預約方式。所以把它們整理在一起。",
    ),
    (
        "資料從哪裡來？",
        "優先看主辦單位與場館公告，再用媒體報導補充。每頁都附來源和最後整理日。來源沒寫的，我們會寫「未公布」，不猜。",
    ),
    ("出發前要注意什麼？", "展期和入場規則可能臨時調整，請以官方公告為準。"),
    ("誰做的？", "數位行銷學生的課程作品，由兩位同學一起整理。"),
]


def about():
    path = [("首頁", ""), ("關於趣哪裡", None)]
    qa = "".join(f"<div><h2>{q}</h2><p>{a}</p></div>" for q, a in QA)
    main = (
        f'{crumb(path)}<section class="hero"><h1>關於趣哪裡</h1><p>{NAME}（chillnali）是台北角色 IP 展覽、快閃店與'
        "聯名咖啡廳的整理網站，幫你少查一點，逛得 chill 一點。</p></section>"
        f'<section class="qa">{qa}</section>'
    )
    return (
        f"關於 {NAME}",
        f"{NAME}整理台北市的角色 IP 展覽、快閃店與聯名咖啡廳。",
        main,
        [schema.breadcrumb(path), schema.faq(QA)],
    )
