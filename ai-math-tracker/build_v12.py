# -*- coding: utf-8 -*-
"""
build_v12.py — 2026-12-28 周度新闻更新（v11 → v12）：
  - 顶级问题库 78 → 84 条（+强 BSD、黄金图书馆、数学拒答、密码防护、刘建亚条件性证明、张量框架质疑）
  - 消息来源 25 → 32 条（AIHOT 近 7 天 7 条数学相关）
  - 能力榜重算：OpenAI 22.7（92），Anthropic 24.6（100），领先 1.9 分
输入：frontend/index_v11.html、data/top-claims-84.json、data/scorecard-2026-12-23.json、
      data/unsolved-problems-62.json、data/news-sources-32.json
输出：frontend/index_v12.html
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
assert abs(score["companies"][1]["score"] - 22.7) < 1e-6

html = io.open(os.path.join(BASE, "frontend", "index_v11.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news), ("scorecardData", score)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

# dynamic note tail replacements
old_claim_note = "（独立审计初查 76 个 Lean 模块、Vitalik 工程质疑与 de Valence 溯源）；"
new_claim_note = ("（独立审计初查 76 个 Lean 模块、Vitalik 工程质疑与 de Valence 溯源）"
                  "+ 12-28 周度增补 6 条（OpenAI 强 BSD、Anthropic 黄金图书馆、数学拒答限制、"
                  "DeepMind 密码防护、刘建亚条件性哥德巴赫、张量框架质疑）；")
assert old_claim_note in html
html = html.replace(old_claim_note, new_claim_note)

reps = [
    ("顶级问题库 78 条 / 未解问题分级 62 条 / 消息来源 25 条 / 能力榜 · 数据截止 2026-12-23",
     "顶级问题库 84 条 / 未解问题分级 62 条 / 消息来源 32 条 / 能力榜 · 数据截止 2026-12-28"),
    ('<span class="pill">78 条 · 2024-01 ~ 2026-12</span>', '<span class="pill">84 条 · 2024-01 ~ 2026-12</span>'),
    ("本页 78 条 =", "本页 84 条 ="),
    ('<span class="pill">25 条 · 2026-12-14 ~ 12-23</span>', '<span class="pill">32 条 · 2026-12-14 ~ 12-27</span>'),
    ("2026-12-21 与 12-23 两轮检索", "2026-12-21、12-23 与 12-28 三轮检索"),
    ("数学 / 形式化相关（11 条）", "数学 / 形式化相关（18 条）"),
    ("访问日期：2026-12-23（12-23 增补 5 条：BSD 预印本、密码学联合声明争议、Mistral Discovery、数学家要求公开解释×2）。",
     "访问日期：2026-12-28（12-28 增补 7 条：强 BSD×2、陶哲轩论加密、Aaronson 论发布策略、Anthropic 数学拒答、黄金图书馆、Hassabis 论 AGI）。"),
    ('<span class="pill">2026-12-23 · 编辑部侧写（v2.5 · Lean 完成规则）</span>',
     '<span class="pill">2026-12-28 · 编辑部侧写（v2.7 · 强 BSD 更新）</span>'),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:60]
    html = html.replace(old, new)

out = os.path.join(BASE, "frontend", "index_v12.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
