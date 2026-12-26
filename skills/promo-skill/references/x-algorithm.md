# X For You 演算法（開源程式對照）

查證日期：2026-12-26。主來源是當時 `xai-org/x-algorithm` 的 `main`（HEAD `303c941ad2758d42e51c1224782d25782e9dcdb6`，2026-12-24）。權重檔註明由 production feature-switch 預設值同步，最後同步時間 `2026-12-23T16:00:33Z`。

這份文件服務 promo-skill 的既有目的：幫獨立開發者把研究、開源專案與 app 寫成可核准的短貼文，並用自己的數據驗證。它描述的是 **X 的 For You 排序與過濾**，不是 Threads、Facebook、Instagram、GitHub 或 App Store 的程式。

## 使用前先讀

- 公開程式可能落後、超前或不同於線上 production。README 寫明：實驗流量、未公開的 Grox prompts、部分 botmaker 規則，以及 cron 同步的預設值，都可能讓某位讀者看到的排序與這裡不同。
- 權重乘的是**預測機率或預測連續值**，不是原始讚數、回覆數。官方註解明確禁止「1 次檢舉抵 468 個讚」這類換算。
- 下面分成 **程式可直接支持** 與 **推論（給寫稿用，須用自己帳號數據驗證）**。推論不是權重，也不是保證觸及。
- 不提供刷互動、互讚、協調檢舉或規避過濾的做法。`scoring.rs` 寫明：要被推薦系統計入的互動，須發生在 Home Timeline 送達的貼文上；直接打開貼文的協調互動不計入排序。

## 來源

最新公開版本：

- 倉庫與總覽：https://github.com/xai-org/x-algorithm
- README（For You 流程、48 小時過濾、權重誤解說明）：https://github.com/xai-org/x-algorithm/blob/main/README.md
- 排序權重預設：https://github.com/xai-org/x-algorithm/blob/main/vm-ranker/params.rs 與 https://github.com/xai-org/x-algorithm/blob/main/home-mixer/params/param.rs
- 加權與後續調整：https://github.com/xai-org/x-algorithm/blob/main/xai-value-model/scoring.rs
- 年齡過濾：https://github.com/xai-org/x-algorithm/blob/main/home-mixer/filters/age_filter.rs 、`MAX_POST_AGE` 在 https://github.com/xai-org/x-algorithm/blob/main/home-mixer/params/config.rs
- 圈外回覆／轉發過濾：https://github.com/xai-org/x-algorithm/blob/main/home-mixer/filters/oon_retweet_reply_filter.rs
- 新作者冷啟動：https://github.com/xai-org/x-algorithm/blob/main/home-mixer/scorers/author_cold_start.rs
- 雙向追蹤回覆權重：https://github.com/xai-org/x-algorithm/blob/main/docs/BIDIRECTIONAL_BOOST_CHANGE.md
- Phoenix 檢索與排序：https://github.com/xai-org/x-algorithm/blob/main/phoenix/README.md
- 熱門貼文候選：https://github.com/xai-org/x-algorithm/blob/main/home-mixer/util/popular_posts.rs
- Thunder 預設保留時間：https://github.com/xai-org/x-algorithm/blob/main/thunder/args.rs

較早的公開版本，只用來對照，不當成現行權重：

- https://github.com/twitter/the-algorithm （2023 起公開的 Scala 系統；README 仍描述 For You、Search、Explore、Notifications）
- Heavy Ranker 說明與 2023-04-05 權重：https://github.com/twitter/the-algorithm-ml/blob/main/projects/home/recap/README.md

## 程式可直接支持的事實

### For You 怎麼組出來

README 描述每次請求大致是：

1. 圈內：`thunder/` 保存追蹤帳號的近期貼文。`thunder/args.rs` 的預設 `post_retention_seconds` 是 172800（48 小時）；這是命令列預設，線上實際值未在該檔保證。
2. 圈外：Phoenix retrieval、SimClusters，以及一份近期熱門貼文。
3. 同一套模型一起排序。Phoenix 讀讀者近期互動史，預測這位讀者對每則貼文採取各動作的可能性。
4. 排序決定順序；能不能顯示另由 visibility filtering 決定。

`AgeFilter` 丟掉年齡大於 `MAX_POST_AGE`（`48 * 60 * 60` 秒）的候選。年齡讀不出來的候選也會被丟掉。這個過濾在計分前，對進入該 pipeline 的來源一體適用。

熱門貼文候選的預設視窗是 24 小時，品質分數用觀看數，並以 8 小時半衰期折算；同一作者最多留 5 則。這只是候選來源之一，不是最終排序分數。

Phoenix README 寫明：檢索用雙塔模型，以讀者互動史（加上國家、語言等粗特徵）對候選做相似度搜尋；排序 transformer 裡候選不能互相注意，單則分數不依賴同批其他貼文。README 也寫檢索以 favorite 為正例訓練。倉庫 2026-10-13 的更新註記則說 Phoenix retrieval「現在也訓練來找出人們讀完的貼文」。兩處都要保留：favorite 仍是公開說明裡的檢索正例，讀完是後續加註的訓練目標。

### 排序分數

Phoenix 預測的動作，README 列為：

- 互動：favorite、reply、repost、quote、share、share via DM、share via copy link
- 點擊：貼文、個人頁、連結、展開照片、打開影片、被引用貼文
- 注意力：影片品質觀看、dwell、dwell time、click dwell time、影片續看秒數、個人頁停留秒數
- 作者：follow author
- 負向：not interested、mute、block、report、not dwelled

`RankingScorer` / `xai-value-model/scoring.rs` 把各項加成：

```
Final Score = Σ (weight_i × P(action_i))
```

連續值（例如 dwell time）同樣是權重乘預測值。之後還有：

- 作者多樣性：同一作者第 2 則起乘上衰減，降到地板為止。預設 decay `0.5`、floor `0.25`。
- 圈外折扣：讀者未追蹤的作者，分數乘上小於 1 的因子。預設 `OonWeightFactor = 0.75`。已追蹤作者的回覆與轉發，在 `EnableOonRescoreForInNetworkRepliesRetweets = true` 時也套用這個折扣。
- 新作者提升：見下一節。
- `VMRanker` 可再做使用者去偏，並用 DPP 重排。預設 DPP 開啟。

2026-12-23 同步的預設權重（`vm-ranker/params.rs` 與 `home-mixer/params/param.rs` 一致）如下。只列與寫稿、互動、衡量較相關的項目：

| 預測項 | 預設權重 |
|---|---|
| favorite | 0.708 |
| reply | 5.0 |
| 雙向追蹤且為原創貼文時，reply 權重再加 | 15.0 |
| repost | 1.0 |
| quote | 7.0 |
| share | 2.118 |
| share via DM | 5.0 |
| share via copy link | 20.0 |
| follow author | 4.0 |
| click（點進貼文） | 0.274 |
| open link | 0.2 |
| photo expand | 0.05 |
| dwell | 0.05 |
| dwell time | 0.0075 |
| click dwell time | 0.385 |
| post video | 25.0 |
| video continuation | 0.005 |
| profile visit seconds | 0.01 |
| video open / profile click / VQV / completion / grok analyze | 0.0 |
| not dwelled | -0.02 |
| not interested | -61.8 |
| mute author | -58.8 |
| block author | -31.2 |
| report | -234.0 |

`post_video_score` 在 `phoenix_scores.rs` 有欄位，`scoring.rs` 會乘上 `post_video` 權重。這次查到的檔案沒有用一句話定義這個分數對應哪個使用者動作，所以不能把它讀成「只要附影片就加 25 分」。

雙向追蹤加成只作用在**原創貼文**（不是回覆、不是轉發），且讀者與作者互相追蹤。文件寫明 2026-07-24 起預設加成是 15，不是 20。dwell 的雙向加成預設是 0。

負向權重的絕對值比較大，是因為這些動作的基準機率遠低於按讚；官方註解要求不要把權重比讀成次數比。

### 過濾與可見性

計分前，`OONRetweetReplyFilter` 在預設 `EnablePhoenixOonReplies = false` 時，會丟掉讀者未追蹤作者的轉發與回覆，以及缺少上文的回覆。已追蹤作者的回覆可以留下。

其他計分前過濾包括：重複候選、超過 48 小時、讀者自己的貼文、已看過或本輪已送出、封鎖／靜音、靜音關鍵字、讀者無權看的訂閱限定貼文。

排序之後，visibility filtering 依標籤決定 ALLOW、NOTICE、INTERSTITIAL 或 DROP。README 寫明：有些規則只在「推薦未追蹤帳號」時丟棄，例如高召回的垃圾訊息；同一則貼文對追蹤者仍可顯示。排名與可見性是分開的服務。

### 新作者冷啟動（預設開啟）

`author_cold_start.rs` 與 `home-mixer/params/param.rs` 的預設：

- 只考慮原創貼文（非回覆、非轉發）
- 作者追蹤數 ≤ 50000
- 該貼文在 Home 的曝光 < 200
- 貼文年齡 ≤ 7200 秒（2 小時）
- 若系統知道讀者理解的語言，貼文語言須可讀；`zh-tw` 與 `zh-cn` 都會正規化成 `zh`
- 通過條件的候選裡選一則，提升到大約第 16 個位置（slot min 15、max 16）
- 主題請求不做這項提升

這是把少數合格貼文抬到一個位置，不是保證曝光，也不是對所有新帳號生效。

### 和 2023 公開版的差別

2023-04-05 的 Heavy Ranker 說明同樣是「權重 × 預測機率」，當時列出的權重包括 reply 13.5、retweet 1.0、favorite 0.5，以及 reply engaged by author 75.0、good profile click 12.0、good click 11.0。那些數字屬於舊模型與舊特徵，**不能**拿來當 2026 Phoenix 的現行權重。現行公開 heads 裡沒有名為「作者回覆了這則留言」的排序項。

舊倉庫仍提醒：公開版可能與當時 production 有小差異，訓練資料未公開。這個限制對新舊兩版都成立。

## 推論：寫稿、發布、互動、衡量

以下是把上面的程式事實轉成 promo-skill 的操作建議。每一條都標成推論。

### 寫貼文

- **先做能獨立成立的原創貼文。** 圈外讀者的 For You 預設會丟掉未追蹤作者的回覆與轉發，所以論文、repo、demo 的主宣布應是原創貼文，不是只靠去別人貼文下留言。
- **第一屏就要讓人停下來讀。** 排序含 dwell、dwell time、click dwell time，以及 not dwelled 的負向項；檢索更新也提到讀完。推論：開頭寫結果或可核對的數字，細節與限制放後面。這與本 skill 既有的「先展示、後解釋」一致。
- **讓對的人有理由回覆、引用、分享、追蹤。** 在已公開的預設裡，reply、quote、share、follow 的權重高於 favorite。這不表示一則回覆等於固定幾個讚。推論：CTA 用一個具體問題、一個可重現步驟，或一個值得轉給同事的結果，比「請按讚」更對得上這些預測項。
- **連結可以放，但貼文本身要能看懂。** 公開權重裡 open link 是小的正值（0.2），這次沒有查到「正文有連結就降權」的計分項。推論：論文、GitHub、demo 連結可以放在 X 正文；不要只丟連結。若自己的數據顯示帶連結的貼文較弱，再依 R9 調整，不要先寫成定律。
- **影片要讓人看下去，不是為了權重數字。** video open、VQV、completion 的預設權重是 0；仍在計分的是 dwell、click dwell、video continuation。`post_video` 權重雖高，定義未在這次查到的檔案裡寫明。推論：有 demo 就附上，前幾秒出現結果，並加字幕；沒有 demo 就不要為了「影片加權」硬做。
- **英文與臺灣繁體中文分開寫。** 冷啟動在知道讀者語言時會要求可讀；Phoenix 使用者也帶語言特徵。推論：同一成果寫兩則，各自完整，不要中英夾雜到其中一群讀者讀不完。專有名詞、模型名、數字可保留原文。
- **一則一個成果。** 作者多樣性會壓低同一作者在同一輪候選裡的後續貼文。推論：同一天連發多則近似宣傳，後面幾則較難同時排在前面。連載可以，但每則要有新結果。

研究／開源／app 的草稿骨架（數字必須是已查證值，沒有就刪掉該句）：

```
[結果或可重現現象，一句]
[這是什麼：論文 / repo / app，給誰]
[一個已查證數字或限制]
[一個問題或一個下一步]
[連結]
```

### 發布

- 維持本 skill 原規則：**使用者當輪確認後才發布。** 演算法說明不構成代發授權。
- 推論：For You 候選受 48 小時年齡過濾，冷啟動又只看約 2 小時內的原創貼文。重要宣布選讀者比較可能在線、而且你發文後能回覆的時段。時段仍是假設（R6），用自己的快照驗證。
- 發布後把 URL 交給使用者確認，再 Log。X 的 `twitter.com` 與 `x.com` 視為同一則。
- 同一成果若要上 Threads／FB，依各平台 reference 改寫，不把 X 權重抄過去。

### 發布後互動

- 回覆自己貼文下的實質問題。對追蹤者來說，你的回覆可以留在圈內候選裡；對未追蹤者，你的回覆預設不會進入他們的 For You。所以回覆的主要價值是把對話留在原貼文，並服務已經看到的人。
- 2023 模型曾單獨預測「作者有回覆的留言」。現行公開 heads 沒有這一項，所以「作者回覆會直接乘上某個權重」只能當舊版對照，不能當現行規則。
- 被引用時，若引用本身是原創貼文，它走自己的排序；不要為了觸及去洗版式互引。
- 負向預測（不感興趣、靜音、封鎖、檢舉、沒停留）權重為負。推論：誇大、標題與內容不符、重複洗同一句宣傳，比較容易換來這些反應。本 skill 仍要求不捏造、該揭露的要揭露。

### 衡量

X 貼文在 2 小時、24 小時、48 小時各記一次快照，因為這三個時間點分別對上冷啟動視窗、一天，以及 For You 的 48 小時年齡過濾。之後的曝光比較可能來自個人頁、搜尋、通知或他人轉發，那些不在這份 For You 程式的同一條路徑上。

分開記，不要加成一個「演算法分數」：

- 分發：views / impressions
- 停留相關：若後台有，記影片觀看或完播；沒有就留空，不要填 0
- 公開互動：likes、replies、reposts、quotes、bookmarks
- 作者與轉換：profile visits、follows、link clicks，以及該專案的 stars、downloads、citations

Compare 只比同平台、同語言、同媒體類型、同目標、相近成熟度的貼文。單篇爆款不升級規則。權重表不能拿來解釋「為什麼這篇比較好」。

## 其他平台可以沿用什麼

可以當成**待驗證的方向**，因為它們是一般的閱讀與信任問題，不是 X 程式的輸出：

- 第一屏先給結果
- 一則一個賣點
- 不捏造數字
- 發布後回覆實質問題
- 用自己的同 cohort 數據比較

不可以沿用到 Threads、Facebook、Instagram、GitHub、App Store 的：

- 上表任何權重
- 48 小時 For You 過濾、2 小時冷啟動、圈外回覆丟棄、0.75 圈外折扣
- 「X 的程式證明其他平台也這樣排序」

那些平台仍以 `platforms.md`、`meta-platforms.md` 與自己的成效紀錄為準。Meta 文件本來就寫明是方向性整理，不是權重。
