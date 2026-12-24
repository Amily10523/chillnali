#!/usr/bin/env python3
"""python3 publish.py [專案資料夾] → 把 dist/ 換到專案最外層，GitHub Pages 會直接用它"""

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEEP = {".git", "source", "README.md"}


def main():
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent
    if not (target / ".git").exists():
        raise SystemExit(f"{target} 不是專案資料夾")
    for old in target.iterdir():
        if old.name not in KEEP:
            shutil.rmtree(old) if old.is_dir() else old.unlink()
    shutil.copytree(HERE / "dist", target, dirs_exist_ok=True)
    print("已更新", target)


if __name__ == "__main__":
    main()
