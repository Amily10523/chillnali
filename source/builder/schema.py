"""結構化資料（JSON-LD），給 Google、Bing 和 AI 搜尋讀。只寫頁面上看得到的內容"""

from .facts import venue
from .settings import NAME, SITE

ORG = {
    "@type": "Organization",
    "@id": SITE + "#org",
    "name": NAME,
    "url": SITE,
    "logo": SITE + "assets/share.png",
}


def _ld(kind, **data):
    return {"@context": "https://schema.org", "@type": kind, **data}


def website():
    return _ld(
        "WebSite",
        name=NAME,
        alternateName=["chillnali", "Chill Nali", "趣哪裡"],
        description="台北角色 IP 展覽、快閃店與聯名咖啡廳整理網站",
        url=SITE,
        inLanguage="zh-Hant-TW",
        publisher=ORG,
    )


def breadcrumb(items):
    out = []
    for i, (name, path) in enumerate(items, 1):
        x = {"@type": "ListItem", "position": i, "name": name}
        if path is not None:
            x["item"] = SITE + path
        out.append(x)
    return _ld("BreadcrumbList", itemListElement=out)


def item_list(name, events):
    return _ld(
        "ItemList",
        name=name,
        numberOfItems=len(events),
        itemListElement=[
            {"@type": "ListItem", "position": i, "name": e["name"], "url": f"{SITE}events/{e['slug']}/"}
            for i, e in enumerate(events, 1)
        ],
    )


def faq(pairs):
    return _ld(
        "FAQPage",
        mainEntity=[
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in pairs
        ],
    )


def event(e, description):
    v = venue(e)
    url = f"{SITE}events/{e['slug']}/"
    address = {
        "@type": "PostalAddress",
        "streetAddress": v[3],
        "addressLocality": "台北市",
        "addressCountry": "TW",
    }
    x = _ld(
        "Event",
        name=e["name"],
        url=url,
        image=SITE + "assets/share.png",
        startDate=e["start"],
        eventStatus="https://schema.org/EventScheduled",
        eventAttendanceMode="https://schema.org/OfflineEventAttendanceMode",
        location={"@type": "Place", "name": f"{v[0]} {e['spot']}", "address": address},
        description=description,
    )
    if e["end"]:
        x["endDate"] = e["end"]
    if e["rule"] == "free":
        x["isAccessibleForFree"] = True
        x["offers"] = {"@type": "Offer", "price": 0, "priceCurrency": "TWD", "url": url}
    return x
