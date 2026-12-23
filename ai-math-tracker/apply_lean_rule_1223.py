# -*- coding: utf-8 -*-
"""
apply_lean_rule_1223.py — 按「Lean 完成判定规则」回写：
规则（2026-12-23 大罗定）：提及 Lean + 有 Lean 文件 + 无其他新闻明确报道 Lean 运行错误/失败 → 判「Lean 完成」。
适用新增：#13 OpenAI Astra 十项、#33 OpenAI Beal、#56 Anthropic 无外力 NS（crypto-notes #68–#76 已在 v2.4 记）。
不适用：Anthropic 黎曼（Nielsen 公开指其 Lean 证明为同义反复，属争议）→ 维持 T2.5。
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

rows = json.load(io.open(os.path.join(DATA, "top-claims-76.json"), encoding="utf-8"))
by = {r["序号"]: r for r in rows}
TAG = "；按 Lean 判定规则（提及 Lean + 有 Lean 文件 + 无公开报道 Lean 运行错误/失败）判「Lean 完成」"

for k in (13, 33, 56):
    r = by[k]
    if "Lean 完成" not in r["口径与证据说明"]:
        r["口径与证据说明"] += TAG

r68 = by[68]
if "判「Lean 完成」" not in r68["口径与证据说明"]:
    r68["口径与证据说明"] += "；按规则（提及 Lean + 有 Lean 文件 + 无公开报道 Lean 运行错误/失败）8 项点名成果均判「Lean 完成」"

with io.open(os.path.join(DATA, "top-claims-76.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
cols = list(rows[0].keys())
with io.open(os.path.join(DATA, "top-claims-76.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
print("claims updated: rows 13/33/56/68 tagged Lean 完成")
