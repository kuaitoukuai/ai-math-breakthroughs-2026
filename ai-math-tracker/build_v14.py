# -*- coding: utf-8 -*-
"""
build_v14.py — 2026-12-30 巡检迭代（v13 → v14）：
  - 顶级问题库 84 → 86 条（+匿名 constantterm/gln 朗兰兹 29 项、+北大刘济豪函数域朗兰兹）
  - #79/#49 补入 Rubinstein 12-30 强 BSD 独立核验全部完成
  - 榜单不变：Anthropic 24.6（100）/ OpenAI 22.7（92），匿名与个人主体不入公司榜
输入：frontend/index_v13.html、data/top-claims-86.json、data/scorecard-2026-12-23.json、
      data/unsolved-problems-62.json、data/news-sources-32.json
输出：frontend/index_v14.html
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def load(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


claims = load("data/top-claims-86.json")
score = load("data/scorecard-2026-12-23.json")
unsolved = load("data/unsolved-problems-62.json")
news = load("data/news-sources-32.json")
assert len(claims) == 86 and len(unsolved) == 62 and len(news) == 32
assert abs(score["companies"][0]["score"] - 24.6) < 1e-6
assert abs(score["companies"][1]["score"] - 22.7) < 1e-6
assert len(score["events"]) == 32
assert "constantterm" in json.dumps(claims, ensure_ascii=False)
assert "2-patch" in json.dumps(score, ensure_ascii=False)

html = io.open(os.path.join(BASE, "frontend", "index_v13.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news), ("scorecardData", score)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

old_claim_note = "Sutherland 62 条未公布定理 480 项检查）；"
new_claim_note = ("Sutherland 62 条未公布定理 480 项检查）+ 12-30 巡检增补 2 条"
                  "（匿名 constantterm/gln 数域 GL_n 朗兰兹互反等 29 项、北大刘济豪函数域朗兰兹函子性；"
                  "均不入公司能力榜）；Rubinstein 强 BSD 核验 12-30 全部完成；")
assert old_claim_note in html
html = html.replace(old_claim_note, new_claim_note, 1)

reps = [
    ("顶级问题库 84 条 / 未解问题分级 62 条 / 消息来源 32 条 / 能力榜 · 数据截止 2026-12-28（Rubinstein 独立核验）",
     "顶级问题库 86 条 / 未解问题分级 62 条 / 消息来源 32 条 / 能力榜 · 数据截止 2026-12-30（朗兰兹批次）"),
    ('<span class="pill">84 条 · 2024-01 ~ 2026-12</span>', '<span class="pill">86 条 · 2024-01 ~ 2026-12</span>'),
    ("本页 84 条 =", "本页 86 条 ="),
    ('<span class="pill">2026-12-28 · 编辑部侧写（v2.8.1 · 强 BSD 独立核验）</span>',
     '<span class="pill">2026-12-30 · 编辑部侧写（v2.9.0 · 朗兰兹批次）</span>'),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:60]
    html = html.replace(old, new)

out = os.path.join(BASE, "frontend", "index_v14.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
