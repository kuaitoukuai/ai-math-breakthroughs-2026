# -*- coding: utf-8 -*-
"""
build_v8.py — 2026-12-23 二次更新网站前端（v7 → v8）：
  - 顶级问题库 67 → 76 条（+ Anthropic crypto-notes 批量行 + 8 条数学成果）
  - 能力榜计分卡重算（Anthropic 19.95 反超 OpenAI 18.0；R 副榜 Anthropic 6）
  - 未解问题库 L1-03 补注
输入：frontend/index_v7.html、data/top-claims-76.json、data/scorecard-2026-12-23.json、
      data/unsolved-problems-62.json、data/news-sources-25.json
输出：frontend/index_v8.html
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
assert score["meta"]["date"] == "2026-12-23" and len(score["companies"]) == 4

html = io.open(os.path.join(BASE, "frontend", "index_v7.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news), ("scorecardData", score)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

old_page_note = "本页 67 条 = v2.1 的 53 条 + 12-23 增补 14 条（Anthropic 无外力 NS、双方 Valiant VP≠VNP、Anthropic ETH、OpenAI 霍奇 CM 特殊情形、人类 940 页 GRH 草稿、AGMAI 声明、424 人联署、Sutherland 48 项 BSD 终检、数学家要求公开解释、Science 年度突破、密码学联合声明等）；"
new_page_note = "本页 76 条 = v2.2 的 67 条 + 12-23 二次增补 9 条（Anthropic crypto-notes 12-22 批量行 + 柯尔莫哥洛夫猜想反例、四维球面识别不可判定、加法基猜想、非 sofic 双曲群、Aaronson–Ambainis 猜想、超立方体切割下界、List 1-2-3 猜想、量子熵不等式）；"

reps = [
    ("顶级问题库 67 条 / 未解问题分级 62 条 / 消息来源 25 条 / 能力榜 · 数据截止 2026-12-23",
     "顶级问题库 76 条 / 未解问题分级 62 条 / 消息来源 25 条 / 能力榜 · 数据截止 2026-12-23"),
    ('<h2>顶级数学问题 · 宣称事件库 <span class="pill">67 条 · 2024-01 ~ 2026-12</span></h2>',
     '<h2>顶级数学问题 · 宣称事件库 <span class="pill">76 条 · 2024-01 ~ 2026-12</span></h2>'),
    (old_page_note, new_page_note),
    ('<h2>AI 公司顶级数学能力计分卡 <span class="pill">2026-12-23 · 编辑部侧写（v2.2 更新）</span></h2>',
     '<h2>AI 公司顶级数学能力计分卡 <span class="pill">2026-12-23 · 编辑部侧写（v2.3 更新）</span></h2>'),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:60]
    html = html.replace(old, new)

out = os.path.join(BASE, "frontend", "index_v8.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
print("tabs:", re.findall(r'data-tab="([a-z]+)"', html)[:10])
print("claims rows:", html.count('"序号":'))
