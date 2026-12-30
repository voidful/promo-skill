# promo-skill skill

把獨立開發者的產品推廣系統化：先展示、後解釋；痛點開場、數字證據、成效閉環。

靈感來自公開案例研究（Hao0321 的 social-post / Editkin / Myriakin 生態），
但公式、聲線與數據皆為本專案原創，私人成效數據只存本機、不進 repo。

[技能目錄](skills) · [使用範例](examples) · [授權條款](LICENSE)

## 安裝

Claude Code：
```sh
cp -r skills/promo-skill ~/.claude/skills/
```
Codex：
```sh
cp -r skills/promo-skill ~/.codex/skills/
```

## 使用

對 agent 說：「幫我宣傳 InkLayer」「寫一篇 Threads 推廣文」「記錄這篇成效」
「比較最近幾篇哪篇最好」即可觸發對應模式。

## 結構

- `skills/promo-skill/SKILL.md` — 主流程（七模式）
- `skills/promo-skill/references/formulas.md` — 貼文公式庫
- `skills/promo-skill/references/projects.md` — 專案資料卡（填自己的）
- `skills/promo-skill/scripts/log_outcome.py` — 成效記錄（本機 JSONL）
- `skills/promo-skill/references/media.md` — 圖文影音 demo 製作
- `skills/promo-skill/references/x-algorithm.md` — X For You 開源演算法：程式事實、推論、來源與限制
- `skills/promo-skill/references/audience-test.md` — 模擬受眾測試
- `skills/promo-skill/data/` — 私人成效數據（gitignore，不公開）
- `examples/examples.md` — 貼文範例

## 致謝
機制參考 Hao0321/claude-skill-social-post（MIT）公開方法與 voidful/sims 模擬使用者方法論；
X 段落對照 xai-org/x-algorithm（查證 2026-12-26）與較早的 twitter/the-algorithm、twitter/the-algorithm-ml。
公開演算法可能與線上 production 不同；權重是預測機率的乘數，不是互動次數。
公式骨架、聲線與成效數據為本專案原創/私人。

## License
MIT
