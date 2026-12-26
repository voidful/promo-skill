#!/usr/bin/env python3
"""同 cohort 成效比較：只比同平台，依公式彙總中位數。
用法: compare.py [--platform threads]"""
import argparse, json, statistics
from pathlib import Path
DATA = Path(__file__).resolve().parent.parent / "data" / "outcomes.jsonl"
p = argparse.ArgumentParser(); p.add_argument("--platform")
a = p.parse_args()
rows = [json.loads(l) for l in DATA.read_text(encoding="utf-8").splitlines() if l.strip()] if DATA.exists() else []
posts = {r["url"]: r for r in rows if r["type"] == "post"}
snaps = {}
for r in rows:
    if r["type"] == "snapshot": snaps[r["url"]] = r
groups = {}
for url, post in posts.items():
    if a.platform and post["platform"] != a.platform: continue
    s = snaps.get(url, {})
    if s.get("likes") is None: continue
    groups.setdefault((post["platform"], post.get("formula")), []).append(s)
if not groups:
    print("無可比案例（需要同平台且有成效快照）"); raise SystemExit
for (platform, formula), ss in sorted(groups.items()):
    likes = [s["likes"] for s in ss]
    views = [s["views"] for s in ss if s.get("views") is not None]
    if len(ss) < 3:
        print(platform, formula, "n=", len(ss), "樣本太少，只列原始值:", likes); continue
    print(platform, formula, "n=", len(ss),
          "likes_median=", statistics.median(likes),
          "views_median=", statistics.median(views) if views else None)
print("注意：小樣本只當 hypothesis，不升級規則；檢查 confound（主題/時段/媒體類型）。")
