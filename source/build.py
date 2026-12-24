#!/usr/bin/env python3
"""python3 build.py → dist/（正式網站）和 preview/index.html（單檔預覽）"""

from data import EVENTS
from builder.preview import build_preview
from builder.site import build_site

if __name__ == "__main__":
    total, index = build_site()
    build_preview()
    print(f"{total} 頁，可被搜尋 {index} 頁，活動 {len(EVENTS)} 檔")
