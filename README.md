# Chill Nali 趣哪裡

台北角色 IP 展覽、快閃店與聯名咖啡廳整理網站：https://amily10523.github.io/chillnali/

最外層是網站本身（自動產生，不要直接改）。要改內容，改 `source/`。

## 檔案在哪裡

| 位置 | 內容 |
| --- | --- |
| `source/data/` | 活動、場館、作品、首頁精選 |
| `source/builder/` | 把資料變成網頁：每種頁面一個檔案 |
| `source/src/css/` | 樣式，一個區塊一個檔案 |
| `source/src/js/` | 互動：篩選、翻牌、這天想去哪、滑鼠特效 |
| `source/tests/` | 測試：搜尋架構、每一頁、功能 |
| `source/fonts/` | 只留網站用到的字的字型，和授權（SIL OFL） |

## 改活動

哪些活動可以放、哪些先待定，看 [收錄規範](source/RULES.md)。

在 `source/data/events_*.py` 新增或修改一段，並更新 `source/data/__init__.py` 的最後整理日。封面大字沒用過的，再到 `source/data/intros.py` 加一句介紹。

| 欄位 | 說明 |
| --- | --- |
| `slug` | 網址，上線後不要改 |
| `word` | 票券上的大字 |
| `type` | `exhibition` 展覽、`popup` 快閃店、`cafe` 聯名咖啡廳、`convention` 動漫展會 |
| `start`、`end` | `2026-12-25` 這種格式；結束日還沒公布就留空 |
| `rule` | `free` 免費、`ticket` 要買票、`book` 要預約、`unknown` 還沒確認 |
| `age` | 年齡提醒，例如現場有 18 禁刊物；沒有就不用寫 |
| `hold` | 先不上架的原因；有寫就不會出現在網站 |
| `src` | 來源，至少一個。來源沒寫的就寫「來源未寫」，不要猜 |

## 更新網站

```bash
cd source
npm install                                  # 第一次才需要
pip install fonttools brotli playwright      # 第一次才需要
python3 build.py
python3 tests/test_search.py && python3 tests/test_pages.py && python3 tests/test_features.py
python3 publish.py
```

測試都通過再 commit、push。多了新的字時，`build.py` 會提醒要先下載完整字型。
