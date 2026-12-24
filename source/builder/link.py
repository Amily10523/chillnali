"""站內連結。正式網站用相對路徑；單檔預覽用 #"""

preview = False
current = ""  # 正在產生的頁面，例如 events/xxx/


def link(path):
    if preview:
        return "#" + (path.strip("/").replace("/", "-") or "home")
    return "../" * current.count("/") + path or "./"
