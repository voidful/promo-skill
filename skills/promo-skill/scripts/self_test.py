#!/usr/bin/env python3
"""回歸測試：add/update/list/compare 基本路徑 + 驗證守衛。"""
import subprocess, sys, tempfile, shutil, pathlib
src = pathlib.Path(__file__).parent
tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(src, tmp/"scripts")
(tmp/"data").mkdir()
def run(*a):
    return subprocess.run([sys.executable, str(tmp/"scripts"/a[0]), *a[1:]], capture_output=True, text=True)
r = run("log_outcome.py","add","--platform","threads","--project","test","--formula","F2","--media_type","video","--goal","trials","--url","https://www.threads.net/@a/post/ABC/?x=1","--text","hi NT$150")
assert r.returncode == 0, r.stderr
r = run("log_outcome.py","update","--url","https://threads.com/@a/post/ABC","--likes","10","--trial_starts","3","--paid_conversions","1")
assert r.returncode == 0, r.stderr
r = run("log_outcome.py","add","--platform","x","--project","test","--formula","F9","--media_type","text","--goal","stars","--language","zh-TW","--url","https://twitter.com/a/status/123?s=20","--text","公開 demo")
assert r.returncode == 0, r.stderr
r = run("log_outcome.py","update","--url","https://x.com/a/status/123","--views","40","--likes","3","--replies","2","--quotes","1","--bookmarks","4")
assert r.returncode == 0, r.stderr
r = run("log_outcome.py","add","--platform","x","--project","test","--formula","F9","--media_type","text","--goal","stars","--language","zh-CN","--url","https://x.com/a/status/456","--text","bad lang")
assert r.returncode != 0
r = run("log_outcome.py","add","--platform","bad","--project","t","--url","https://x.com/1","--text","x")
assert r.returncode != 0
r = run("compare.py")
assert r.returncode == 0, r.stderr
print("self_test PASS")
