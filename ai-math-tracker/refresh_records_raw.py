# -*- coding: utf-8 -*-
"""从托管原生表拉取最新记录刷新本地 records_raw.json（gitignore，不入库，供所有 v*_test.py mock 使用）。"""
import io, json, subprocess, os

DB_ID = os.environ.get("AIMATH_DB_ID", "").strip()
if not DB_ID:
    raise SystemExit("请先设置环境变量 AIMATH_DB_ID（真实 databaseId 不入仓库）")
S = r"C:\Users\admin\AppData\Local\Programs\WorkBuddy\versions\5.14.2\resources\app.asar.unpacked\resources\plugins\workbuddy-builtin\skills\workbuddy-html\scripts\database\query_database_record.py"
PY = r"C:/Users/admin/.workbuddy/binaries/python/versions/3.13.12/python.exe"

rows, cursor = [], None
while True:
    payload = {"database_id": DB_ID, "page_size": 100}
    if cursor:
        payload["start_cursor"] = cursor
    r = subprocess.run([PY, S, "--stdin"], input=json.dumps(payload), text=True,
                       capture_output=True, encoding="utf-8", errors="replace", check=True)
    d = json.loads(r.stdout)
    rows.extend(d.get("results", []))
    if d.get("has_more") and d.get("next_cursor"):
        cursor = d["next_cursor"]
    else:
        break

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "records_raw.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump({"results": rows}, f, ensure_ascii=False, indent=1)
dates = sorted([str(x.get("日期", ""))[:10] for x in rows])
print("refreshed records_raw.json:", len(rows), "max date:", dates[-1] if dates else None)
