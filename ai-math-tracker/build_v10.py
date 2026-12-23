# -*- coding: utf-8 -*-
"""
build_v10.py — 2026-12-23 Lean 完成规则（v9 → v10）：
  - 按规则（提及 Lean + 有 Lean 文件 + 无公开报道 Lean 运行失败 → Lean 完成）
    新增 Beal / Astra 十项（OpenAI，H T2→T2.6）、无外力 NS（Anthropic，M T1→T2.6）
  - Anthropic 24.6（100）/ OpenAI 19.2（78）/ 腾讯 6.75（27）/ 上海+北大 2.4（10）
输入：frontend/index_v9.html、data/*.json
输出：frontend/index_v10.html
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def load(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


claims = load("data/top-claims-76.json")
score = load("data/scorecard-2026-12-23.json")
unsolved = load("data/unsolved-problems-62.json")
news = load("data/news-sources-25.json")
assert len(claims) == 76 and len(unsolved) == 62 and len(news) == 25
assert abs(score["companies"][0]["score"] - 24.6) < 1e-6

html = io.open(os.path.join(BASE, "frontend", "index_v9.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news), ("scorecardData", score)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

reps = [
    ('<h2>AI 公司顶级数学能力计分卡 <span class="pill">2026-12-23 · 编辑部侧写（v2.4 · Lean 核验）</span></h2>',
     '<h2>AI 公司顶级数学能力计分卡 <span class="pill">2026-12-23 · 编辑部侧写（v2.5 · Lean 完成规则）</span></h2>'),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:60]
    html = html.replace(old, new)

out = os.path.join(BASE, "frontend", "index_v10.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
