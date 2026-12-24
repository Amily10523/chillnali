"""網站的每一頁：[(路徑, 產生函式)]"""

from data import EVENTS, IP_SLUG, IPS, TYPES, VENUES

from ..facts import in_month
from ..settings import MONTHS
from .about import about
from .check import check
from .event import event
from .home import home
from .hub import hub


def all_pages():
    def only(test):
        return [e for e in EVENTS if test(e)]

    out = [("", home), ("check/", check), ("about/", about)]
    for k, v in VENUES.items():
        l, station = only(lambda e: e["venue"] == k), f"，捷運{v[4]}" if v[4] else ""
        out.append(
            (
                f"venues/{v[5]}/",
                hub(f"{v[1]}近期展覽、快閃店", v[1], l, f"{v[0]}（{v[2]}{station}）", "venue", k),
            )
        )
    for k, v in TYPES.items():
        l = only(lambda e: e["type"] == k)
        out.append(
            (
                f"type/{k}/",
                hub(f"{v[1]}：2026 年 12 月到 2027 年 3 月", v[0], l, f"台北市的{v[0]}", "type", k),
            )
        )
    for k, n in MONTHS:
        l = only(lambda e: in_month(e, k))
        out.append(
            (f"month/{k}/", hub(f"台北 {n}展覽、快閃店", f"{int(k[5:])} 月", l, f"台北市 {n}", "month", k))
        )
    for k, n in IPS.items():
        l = only(lambda e: e["ip"] == k)
        out.append((f"ip/{IP_SLUG[k]}/", hub(f"{n} 台北展覽、快閃店", n, l, f"{n}在台北", "ip", k)))
    out += [(f"events/{e['slug']}/", event(e)) for e in EVENTS]
    return out
