"""只留下網站真的用到的字，把字型從 50 MB 縮到幾百 KB。

完整字型（SIL OFL 授權）太大，不放進專案。要重新縮字型時，從這裡下載：
  https://github.com/chiron-fonts/chiron-go-round-tc  → fonts-full/ChironGoRoundTC.ttf
  https://github.com/hafontia/Fredoka-One             → fonts-full/Fredoka.ttf
"""

import hashlib
import re
import subprocess
from pathlib import Path

from .settings import ROOT

FULL = [ROOT / "fonts-full", ROOT.parent / "fonts-full"]
CACHE = ROOT / "fonts"
SAY = re.compile(r'(<span class="say"><b>.*?</b>)(.*?)</span>')
NUMBERS = "0123456789/–-QA. "


def _face(family, weight, file, chars=None):
    limit = ""
    if chars:
        limit = "unicode-range:" + ",".join(f"U+{ord(c):X}" for c in sorted(chars)) + ";"
    return (
        f'@font-face{{font-family:"{family}";font-weight:{weight};font-display:swap;'
        f'src:url("{file}") format("woff2");{limit}}}'
    )


def _subset(source, chars, name, weight=None):
    """相同的字就用上次的結果；檔名帶內容代號，換了字瀏覽器才會重新下載。
    給 weight 就只留一種粗細，檔案大約剩一半
    """
    text = "".join(sorted(chars))
    code = hashlib.sha256(text.encode()).hexdigest()[:8]
    out = CACHE / f"{name}-{code}.woff2"
    if out.exists():
        return out
    full = next((d / source for d in FULL if (d / source).exists()), None)
    if not full:
        raise SystemExit(f"網站多了新的字，需要完整字型 {source}。下載位置寫在 builder/fonts.py 最上面。")
    for old in CACHE.glob(f"{name}-*.woff2"):
        old.unlink()
    listing = Path(CACHE / "chars.txt")
    listing.write_text(text, encoding="utf-8")
    if weight:
        one = CACHE / "one-weight.ttf"
        subprocess.run(["pyftsubset", full, f"--text-file={listing}", f"--output-file={one}"], check=True)
        subprocess.run(["fonttools", "varLib.instancer", one, f"wght={weight}", "-q", "-o", one], check=True)
        full = one
    subprocess.run(
        ["pyftsubset", full, f"--text-file={listing}", "--flavor=woff2", f"--output-file={out}"], check=True
    )
    listing.unlink()
    if weight:
        full.unlink()
    return out


def make_fonts(home_text, all_text):
    """首頁用到的字一個檔、其他頁才有的字另一個檔，第一次打開首頁更快。回傳（檔案, @font-face）

    只有小卡介紹用到的字再拆一個小檔，只留一般粗細，不拖慢首頁
    """
    clean = lambda s: {c for c in s if ord(c) > 32}
    said = "".join(m[1] for m in SAY.findall(home_text))
    home_text, all_text = (SAY.sub(r"\1", t) for t in (home_text, all_text))
    core = clean(home_text) | {chr(i) for i in range(32, 127)}
    more = clean(all_text) - core
    a = _subset("ChironGoRoundTC.ttf", core, "chiron-core")
    b = _subset("ChironGoRoundTC.ttf", more, "chiron-more")
    say = clean(said) - core
    d = _subset("ChironGoRoundTC.ttf", say, "chiron-say", 400)
    c = _subset("Fredoka.ttf", set(NUMBERS), "fredoka")
    css = _face("Chiron GoRound TC", "200 900", a.name, core)
    css += _face("Chiron GoRound TC", "200 900", b.name, more) + _face("Fredoka", "300 700", c.name)
    css += _face("Chiron Say", "400", d.name, say)
    return [a, b, c, d], css
