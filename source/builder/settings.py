"""網站設定"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

SITE = "https://amily10523.github.io/chillnali/"
NAME = "Chill Nali 趣哪裡"
GA4 = ""  # 例：G-XXXXXXX，填了就會啟用追蹤
GSC = "7WVrC1oSPEBXoX6bMmPfwAvnGxzr_Jntc6givSBO_yA"  # Search Console 驗證碼

MONTHS = [
    ("2026-12", "2026 年 12 月"),
    ("2027-01", "2027 年 1 月"),
    ("2027-02", "2027 年 2 月"),
    ("2027-03", "2027 年 3 月"),
]
