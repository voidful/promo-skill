#!/usr/bin/env python3
"""同 cohort 成效比較：platform+project+media_type+goal+formula+language 分組，快照逐指標合併。
用法: compare.py [--platform threads]"""
import argparse, json, statistics
from pathlib import Path
DATA = Path(__file__).resolve().parent.parent / "data" / "outcomes.jsonl"
p = argparse.ArgumentParser(); p.add_argument("--platform")
a = p.parse_args()
rows = []
if DATA.exists():
    for i,l in enumerate(DATA.read_text(encoding="utf-8",errors="replace").splitlines(),1):
        if not l.strip(): continue
        try: rows.append(json.loads(l))
        except Exception: print(f"警告：第{i}行損壞，已跳過")
posts = {r["url"]: r for r in rows if r["type"] == "post"}
snaps = {}
for r in rows:
    if r["type"] == "snapshot":
        cur = snaps.setdefault(r["url"], {})
        for k, v in r.items():
            if v is not None and k not in ("type", "url"):
                cur[k] = v
groups = {}
for url, post in posts.items():
    if a.platform and post["platform"] != a.platform: continue
    s = snaps.get(url, {})
    if not any(s.get(k) is not None for k in ("likes","views","downloads","stars","comments","follows","clicks","replies","reposts","quotes")): continue
    language = post.get("language") or "-"
    key = (post["platform"], post.get("project") or "?", post.get("media_type") or "?", post.get("goal") or "?", post.get("formula") or "?", language)
    groups.setdefault(key, []).append(s)
if not groups:
    print("無可比案例（需要同 cohort 且有成效快照）"); raise SystemExit
for key, ss in sorted(groups.items()):
    if "?" in key:
        print(key, "cohort 欄位缺失，不比較"); continue
    out = []
    for metric in ("likes","views","replies","reposts","quotes","bookmarks","profile_visits","clicks","downloads","stars","comments","follows","trial_starts","paid_conversions","purchases","wishlists","listens","citations"):
        vals = [s[metric] for s in ss if s.get(metric) is not None]
        if len(vals) >= 3:
            out.append(f"{metric}_median={statistics.median(vals)}(n={len(vals)})")
        elif vals:
            out.append(f"{metric}={vals}(n={len(vals)},樣本太少)")
    print(key, "posts=", len(ss), " ".join(out))
print("注意：小樣本只當 hypothesis，不升級規則；檢查 confound（主題/時段/媒體類型）。")
