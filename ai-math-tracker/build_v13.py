# -*- coding: utf-8 -*-
"""
build_v13.py — 2026-12-28 午间一手核验增补（v12 → v13）：
  - #79/#49 补入 Michael Rubinstein 强 BSD 独立核验一手证据（18,108 模块 0 报错编译）
  - #61 补入 Sutherland 62 条未公布定理 / 480 项机器检查一手细节
  - 榜单不变：Anthropic 24.6（100）/ OpenAI 22.7（92），T2.6 口径不擅改
输入：frontend/index_v12.html、data/top-claims-84.json、data/scorecard-2026-12-23.json、
      data/unsolved-problems-62.json、data/news-sources-32.json
输出：frontend/index_v13.html
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def load(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


claims = load("data/top-claims-84.json")
score = load("data/scorecard-2026-12-23.json")
unsolved = load("data/unsolved-problems-62.json")
news = load("data/news-sources-32.json")
assert len(claims) == 84 and len(unsolved) == 62 and len(news) == 32
assert abs(score["companies"][0]["score"] - 24.6) < 1e-6
assert abs(score["companies"][1]["score"] - 22.7) < 1e-6
assert len(score["events"]) == 32
assert "mrubinst.github.io/openai-bsd-lean-check" in json.dumps(score, ensure_ascii=False)

html = io.open(os.path.join(BASE, "frontend", "index_v12.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news), ("scorecardData", score)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

old_claim_note = "张量框架质疑）；"
new_claim_note = "张量框架质疑）+ 12-28 午间一手核验增补（Rubinstein 强 BSD 独立编译 18,108/18,108 模块、Sutherland 62 条未公布定理 480 项检查）；"
assert old_claim_note in html
html = html.replace(old_claim_note, new_claim_note, 1)

reps = [
    ("顶级问题库 84 条 / 未解问题分级 62 条 / 消息来源 32 条 / 能力榜 · 数据截止 2026-12-28",
     "顶级问题库 84 条 / 未解问题分级 62 条 / 消息来源 32 条 / 能力榜 · 数据截止 2026-12-28（Rubinstein 独立核验）"),
    ('<span class="pill">2026-12-28 · 编辑部侧写（v2.7 · 强 BSD 更新）</span>',
     '<span class="pill">2026-12-28 · 编辑部侧写（v2.8.1 · 强 BSD 独立核验）</span>'),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:60]
    html = html.replace(old, new)

out = os.path.join(BASE, "frontend", "index_v13.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
