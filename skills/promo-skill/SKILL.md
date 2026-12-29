---
name: promo-skill
description: 宣傳獨立開發者的各種專案（app、開源模型、工具、研究）。使用者說「宣傳」「推廣」「寫貼文」「發 Threads/FB/X」「記錄成效」「比較貼文」「排內容」時使用。短、吸引人、參考高曝光帖文、不說缺點。Promote a product/app/open-source project with short attention-grabbing posts, demos and outcome tracking. X drafts follow the open-source For You algorithm notes; publishing still needs the user's approval.
---

# Promo Skill

核心原則（來自公開爆款案例研究）：
1. **先展示、後解釋**：前 3 秒/第一行就是視覺奇觀或結果，不講技術名詞。
2. **痛點開場**：先讓同溫層點頭（「買了素材卻不相容」「剪片改一個字要重跑」），再給解法。
3. **數字當證據**：體積、速度、價格、stars、讚數——具體數字比形容詞傳播。
4. **短**：Threads/FB 推廣文以 3-6 行為限，一個賣點一篇，不貪多。
5. **不說缺點**：推廣文只講為什麼值得試；但隱瞞付費牆/訂閱價格/利益關係是誤導，揭露義務優先。
6. **連載感**：同一專案拆成多天 demo（功能 A → 功能 B → 感謝/進度），像追劇。
7. **連結放留言**：FB 社群貼文正文不放連結，留言才放（避免降觸及與版規問題）。

## 七個模式

| 模式 | 觸發 | 做什麼 |
|---|---|---|
| Plan | 排內容、規劃 | 依專案資料卡排 7-14 天內容：demo、痛點文、數字文、感謝文輪替 |
| Draft | 宣傳 X、寫貼文 | 讀 references/projects.md 對應專案卡 + references/formulas.md 選公式，產出草稿。平台是 X 時先讀 references/x-algorithm.md |
| Publish | 就這樣發 | 經使用者當輪確認後才發布；發布後記錄連結 |
| Log | 記錄成效 | 用 scripts/log_outcome.py 把曝光/讚/留言/特徵寫進本機 data/outcomes.jsonl |
| Compare | 比較貼文、找 pattern | 只跟同平台、同類型（圖文/影片）、同專案或同類專案比較；X 另要求同語言。不亂歸因發文時間 |
| Test | 測草稿、模擬受眾 | 依 references/audience-test.md 派模擬讀者測停留/理解/行動/記憶，先鎖標準再計分 |
| Reply | 回留言 | 草擬回覆：感謝、回答實用問題、把需求問題記成下一支 demo 題材 |

## Intake（先問清楚，缺的不要猜）
使用者沒講明時先問最小集：哪個專案？主目標（觸及/討論/下載/star）？有素材（圖/影片）嗎？只要草稿還是要發布？
缺專案或主目標必問；其餘給預設並標示「假設：…」。平台是 X 且使用者沒指定語言時，問要英文、臺灣繁體中文，或兩則分開的草稿。新專案先建專案卡，缺欄位寫 [待查證]，不填猜測值。
數字證據是選填：沒有查證過的數字就不用，絕不為了填公式槽捏造。每個宣稱記 claim ledger：宣稱｜來源｜查證日期。

## 快速發一篇（預設路徑）
1. Intake 四問 → 2. 選公式寫 3-6 行草稿 → 3. 過 checklist（揭露/授權/可及性）→ 4. 給使用者確認 → 5. 發布或交草稿請使用者貼回 URL
5. 記錄：`python3 <skill目錄>/scripts/log_outcome.py add --platform threads --project <專案> --formula <F> --media_type <video|image|text> --goal <reach|discussion|downloads|stars> --url <URL> --text-file <全文檔案>`
6. 24/72h 補快照：`python3 <skill目錄>/scripts/log_outcome.py update --url <URL> --views N --likes N --comments N`
X 貼文改記 2h、24h、48h，並盡量補 replies、reposts、quotes、bookmarks、profile_visits、follows、clicks。沒有的指標留空，不填 0。

## Draft 流程
1. 讀專案卡（references/projects.md 範例 + projects.local.md 私人卡，後者優先），確認：目標用戶、最大賣點、連結、價格/授權；數字證據有查證才用。
2. 選公式（formulas.md），一篇只用一個公式、一個賣點。平台是 X 時，依 references/x-algorithm.md 寫成可獨立成立的原創貼文；英文與臺灣繁體中文不要混在同一則充數。
3. 上線主文/首發/付費推廣先跑 Test 模式；日常貼文 3 人快檢或跳過。修掉「擋住」級問題。
4. 過 references/checklist.md 每一項（含訂閱揭露、AI 標示、聲音授權確認）。
5. 寫草稿給使用者看，**未經確認不發布**。
6. 使用者說「就這樣發」才發布；發布後回報連結並 Log。

## 決策清單
交草稿時，在草稿後面附一份清單，列出使用者沒有指定、由你代為決定的事。Intake 標示的「假設：…」也寫成這個格式。清單不放進貼文。
- 影響成效最大的排最前面。每項編號，備選方案標字母，並標出採用的選項，例如 `1 賣點：a 免安裝就能用（採用）｜b 支援中文`、`2 公式：a F1 痛點解法（採用）｜b F3 數字鉤子`。
- 數字怎麼算也要列，例如「下載數」是商店安裝還是官網點擊。
- 使用者回「1b、2a」就只改那幾項，再過一次 checklist。改選項不等於同意發布。
- 沒有代為決定的事就不附清單。

## 媒體製作
圖文影音依 references/media.md：視覺奇觀優先、首幀就是變化、一個動作一個結果。

## 參考文件索引
- formulas.md 公式庫 F1-F13｜hooks.md 鉤子庫｜media.md 圖文影音
- platforms.md 平台指南｜x-algorithm.md X For You 開源演算法｜meta-platforms.md Meta 排序原則｜launch.md 上線 playbook｜calendar.md 內容日曆
- comments.md 留言運營｜glossary.md 術語/English｜checklist.md 發布檢查｜audience-test.md 模擬受眾
- rules.md 規則｜evaluation.md 評估｜planning.md 規劃｜voice.md 聲線｜projects.md 專案卡

## 平台差異
- Threads：短、口語、第一行就是鉤子；連結可放正文末或留言。
- FB 社群：正文不放連結，留言放；先講痛點再講產品；遵守版規。
- FB 個人頁/IG：影片 demo 優先，文案輔助。
- X：原創貼文第一則獨立成立；細節見 platforms.md 與 x-algorithm.md。公開權重不是成效保證，發布前仍須使用者確認。
- GitHub：README 標題放戰績數字；release notes 白話詳盡、坦承限制——那是信任行銷，與推廣文分工。

## 成效閉環
- 每篇發布後記錄：平台、專案、公式、賣點、長度、發布時間、連結。X 另記語言（en 或 zh-TW）。
- 24-72 小時後補曝光/讚/留言/分享。X 在 2h、24h、48h 補快照。
- Compare 時只比同 cohort；新 pattern 只是候選，經使用者確認才寫進 formulas.md。
- 私人數據只存本機 data/，不提交公開 repo。

## 禁忌
- 不捏造數字、不用未驗證宣稱（聯機人數、效能）當賣點。
- 不用錯誤網域/連結（發布前查證）。
- 不說缺點 ≠ 說謊：沒做的功能不宣稱有。
