"""把各檔案的資料合起來。活動資料改在 events_*.py，再執行 python3 build.py"""

from .categories import IPS, IP_SLUG, TYPES, VENUES
from . import (
    events_cafe_expo,
    events_cafes,
    events_city,
    events_huashan,
    events_malls,
    events_museums,
    events_songshan,
)

CHECKED = "2026-12-25"  # 最後整理日

# 首頁精選（翻牌看板）：放活動 slug，前面的先出現；活動結束會自動收起來
FEATURED = [
    "dandadan-animation-works-huashan-2026",
    "taipei-anime-festival-2027",
    "pokemon-craft-exhibition-songshan-2027",
]

DEFAULTS = {"bonus": "", "closed": [], "official": False, "note": "", "age": "", "hold": ""}
# 每個檔案最後整理的日期；單檔活動重新核對過，就在那一檔加上 "checked"
FILES = [
    (events_huashan, "2026-12-25"),
    (events_songshan, "2026-12-25"),
    (events_city, "2026-12-25"),
    (events_cafe_expo, "2026-12-25"),
    (events_malls, "2026-12-25"),
    (events_cafes, "2026-12-25"),
    (events_museums, "2026-12-25"),
]
ALL = [{**DEFAULTS, "checked": day, **e} for f, day in FILES for e in f.EVENTS]

# 有 "hold"（原因）的活動先不上架：頁面、篩選和搜尋都不會出現
EVENTS = [e for e in ALL if not e["hold"]]
HOLD = [e for e in ALL if e["hold"]]
VENUES = {k: v for k, v in VENUES.items() if any(e["venue"] == k for e in EVENTS)}
IPS = {k: v for k, v in IPS.items() if any(e["ip"] == k for e in EVENTS)}
