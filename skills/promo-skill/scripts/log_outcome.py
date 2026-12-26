#!/usr/bin/env python3
"""記錄貼文成效到本機 data/outcomes.jsonl（append-only，不覆蓋）。
用法：
  log_outcome.py add --platform threads --project inklayer --formula F4 \
      --url https://... --text "貼文全文"
  log_outcome.py update --url https://... --views 1234 --likes 56 --comments 7
  log_outcome.py list [--platform threads] [--project inklayer]
"""
import argparse, hashlib, json, sys
from urllib.parse import urlparse
def canonical_url(u):
    u = u.strip()
    p = urlparse(u)
    host = (p.hostname or "").lower()
    if host.startswith("www."): host = host[4:]
    if host == "threads.net": host = "threads.com"
    if host in ("twitter.com", "mobile.twitter.com", "mobile.x.com"): host = "x.com"
    path = p.path.rstrip("/")
    from urllib.parse import parse_qs
    q = parse_qs(p.query)
    keep = {k: q[k][0] for k in ("fbid","v","id") if k in q}
    qs = ("?" + "&".join(f"{k}={v}" for k,v in keep.items())) if keep else ""
    return f"https://{host}{path}{qs}"
from datetime import datetime, timezone
from pathlib import Path
import pathlib

DATA = Path(__file__).resolve().parent.parent / "data" / "outcomes.jsonl"

def load():
    if not DATA.exists():
        return []
    rows=[]
    for i,l in enumerate(DATA.read_text(encoding="utf-8",errors="replace").splitlines(),1):
        if not l.strip(): continue
        try: rows.append(json.loads(l))
        except Exception: print(f"警告：第{i}行損壞，已跳過")
    return rows

def append(row):
    DATA.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with DATA.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    for k in ("platform", "project", "formula", "url", "text", "media_type", "goal", "hook", "cta", "published_at", "language"):
        a.add_argument(f"--{k}", required=(k in ("platform", "project", "url")))
    a.add_argument("--text-file")
    u = sub.add_parser("update")
    u.add_argument("--url", required=True)
    u.add_argument("--observed_at")
    for k in ("views", "likes", "comments", "shares", "replies", "reposts", "quotes", "bookmarks", "profile_visits", "follows", "clicks", "downloads", "stars", "trial_starts", "paid_conversions", "purchases", "wishlists", "listens", "citations"):
        u.add_argument(f"--{k}", type=int)
    l = sub.add_parser("list")
    l.add_argument("--platform"); l.add_argument("--project")
    args = p.parse_args()
    now = datetime.now(timezone.utc).isoformat()

    if args.cmd == "add":
        args.platform = (args.platform or "").strip().lower()
        if args.media_type: args.media_type = args.media_type.strip().lower()
        if args.goal: args.goal = args.goal.strip().lower()
        if args.project: args.project = args.project.strip().lower()
        if args.language:
            lang = args.language.strip()
            if lang.lower() == "zh-tw": lang = "zh-TW"
            elif lang.lower() == "en": lang = "en"
            args.language = lang
        args.url = canonical_url(args.url)
        if args.formula: args.formula = args.formula.strip().upper()
        if args.platform not in ("threads","facebook","instagram","x","github","appstore"):
            print("platform 必須是 threads/facebook/instagram/x/github/appstore"); raise SystemExit(1)
        if args.media_type and args.media_type not in ("video","image","text","audio","gif"):
            print("media_type 必須是 video/image/text/audio/gif"); raise SystemExit(1)
        if args.goal and args.goal not in ("reach","discussion","downloads","stars","trust","followers","sales","trials","subscriptions","wishlist","listens","citations","leads"):
            print("goal 必須是 reach/discussion/downloads/stars/trust/followers/sales/trials/subscriptions/wishlist/listens/citations/leads"); raise SystemExit(1)
        if args.formula and args.formula not in [f"F{i}" for i in range(1,14)]:
            print("formula 必須是 F1-F13"); raise SystemExit(1)
        if args.language and args.language not in ("en", "zh-TW"):
            print("language 必須是 en 或 zh-TW"); raise SystemExit(1)
        args.url = canonical_url(args.url)
        if args.media_type: args.media_type = args.media_type.strip().lower()
        if args.goal: args.goal = args.goal.strip().lower()
        if args.project: args.project = args.project.strip().lower()
        if not args.url.startswith("https://") or "." not in args.url[8:].split("/")[0]:
            print("URL 必須是 https:// 開頭"); raise SystemExit(1)
        if not args.url.startswith("http"):
            print("URL 格式錯誤"); raise SystemExit(1)
        if any(r["type"]=="post" and r["url"]==args.url for r in load()):
            print("重複 URL，拒絕覆蓋"); raise SystemExit(1)
        text = pathlib.Path(args.text_file).read_text(encoding="utf-8") if args.text_file else (args.text or "")
        append({"type": "post", "ts": now, "platform": args.platform,
                "project": args.project, "formula": args.formula, "url": args.url,
                "media_type": args.media_type, "goal": args.goal,
                "hook": args.hook, "cta": args.cta, "language": args.language,
                "published_at": args.published_at or now,
                "text": text, "text_len": len(text),
                "text_sha256": hashlib.sha256(text.encode()).hexdigest() if text else None})
        print("logged", args.url)
    elif args.cmd == "update":
        args.url = canonical_url(args.url)
        if not any(r["type"]=="post" and r["url"]==args.url for r in load()):
            print("找不到這篇貼文，先 add 再 update"); raise SystemExit(1)
        row = {"type": "snapshot", "ts": now, "url": args.url, "observed_at": args.observed_at or now}
        row.update({k: getattr(args, k) for k in ("views", "likes", "comments", "shares", "replies", "reposts", "quotes", "bookmarks", "profile_visits", "follows", "clicks", "downloads", "stars", "trial_starts", "paid_conversions", "purchases", "wishlists", "listens", "citations")
                    if getattr(args, k) is not None})
        if any(v is not None and v < 0 for v in row.values() if isinstance(v, int)):
            print("指標不可為負數"); raise SystemExit(1)
        if not any(isinstance(v,int) for k,v in row.items() if k not in ("type","ts","url","observed_at")):
            print("拒絕空 update：至少給一個指標"); raise SystemExit(1)
        append(row); print("snapshot", args.url)
    else:
        posts = [r for r in load() if r["type"] == "post"
                 and (not args.platform or r["platform"] == args.platform)
                 and (not args.project or r["project"] == args.project)]
        snaps = {}
        for r in load():
            if r["type"] == "snapshot":
                cur = snaps.setdefault(r["url"], {})
                for k, v in r.items():
                    if v is not None and k not in ("type", "url"):
                        cur[k] = v
        for r in posts:
            s = snaps.get(r["url"], {})
            print(r["ts"][:10], r["platform"], r["project"], r.get("formula"),
                  "views", s.get("views"), "likes", s.get("likes"),
                  "comments", s.get("comments"), r["url"])

if __name__ == "__main__":
    main()
