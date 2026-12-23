# -*- coding: utf-8 -*-
"""
build_v11.py — 2026-12-23 晚间巡检补录（v10 → v11）：
  - 顶级问题库 76 → 78 条（+2 条社区背景：独立审计初查、Vitalik 质疑与溯源）
  - #49 BSD 口径补注（40/40 checks exit 0，仅弱 BSD 秩等式，0 篇期刊评审）
输入：frontend/index_v10.html、data/top-claims-78.json、data/scorecard-2026-12-23.json、
      data/unsolved-problems-62.json、data/news-sources-25.json
输出：frontend/index_v11.html
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def load(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


claims = load("data/top-claims-78.json")
score = load("data/scorecard-2026-12-23.json")
unsolved = load("data/unsolved-problems-62.json")
news = load("data/news-sources-25.json")
assert len(claims) == 78 and len(unsolved) == 62 and len(news) == 25

html = io.open(os.path.join(BASE, "frontend", "index_v10.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news), ("scorecardData", score)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

reps = [
    ("顶级问题库 76 条 / 未解问题分级 62 条", "顶级问题库 78 条 / 未解问题分级 62 条"),
    ('<h2>顶级数学问题 · 宣称事件库 <span class="pill">76 条 · 2024-01 ~ 2026-12</span></h2>',
     '<h2>顶级数学问题 · 宣称事件库 <span class="pill">78 条 · 2024-01 ~ 2026-12</span></h2>'),
    ("本页 76 条 = v2.2 的 67 条 + 12-23 二次增补 9 条（Anthropic crypto-notes 12-22 批量行 + 柯尔莫哥洛夫猜想反例、四维球面识别不可判定、加法基猜想、非 sofic 双曲群、Aaronson–Ambainis 猜想、超立方体切割下界、List 1-2-3 猜想、量子熵不等式）；",
     "本页 78 条 = v2.2 的 67 条 + 12-23 二次增补 9 条（Anthropic crypto-notes 12-22 批量行 + 8 条数学成果）+ 12-23 晚间增补 2 条社区背景（独立审计初查 76 个 Lean 模块、Vitalik 工程质疑与 de Valence 溯源）；"),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:60]
    html = html.replace(old, new)

out = os.path.join(BASE, "frontend", "index_v11.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
