"""把各檔案的資料合起來。活動資料改在 events_*.py，再執行 python3 build.py"""

from .categories import IPS, IP_SLUG, TYPES, VENUES
from . import events_cafe_expo, events_city, events_huashan, events_songshan

CHECKED = "2026-12-24"  # 最後整理日

# 首頁精選（翻牌看板）：放活動 slug，前面的先出現；活動結束會自動收起來
FEATURED = [
    "dandadan-animation-works-huashan-2026",
    "taipei-anime-festival-2027",
    "pokemon-craft-exhibition-songshan-2027",
]

DEFAULTS = {"bonus": "", "closed": [], "official": False, "note": ""}
EVENTS = [
    {**DEFAULTS, **e}
    for f in (events_huashan, events_songshan, events_city, events_cafe_expo)
    for e in f.EVENTS
]
