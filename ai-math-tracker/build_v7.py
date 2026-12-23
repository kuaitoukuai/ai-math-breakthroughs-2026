# -*- coding: utf-8 -*-
"""
build_v7.py — 2026-12-23 更新网站前端（v6 → v7）：
  - 顶级问题库 53 → 67 条（claimsData）
  - 能力榜计分卡 2026-12-21 → 2026-12-23（scorecardData：新增 NS/Valiant/ETH/Hodge；分数更新）
  - 未解问题分级 L1 状态更新（unsolvedData）
  - 消息来源 20 → 25 条（newsData）
  - 相关计数/日期文案同步
输入：frontend/index_v6.html、data/top-claims-67.json、data/scorecard-2026-12-23.json、
      data/unsolved-problems-62.json、data/news-sources-25.json
输出：frontend/index_v7.html
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def load(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


claims = load("data/top-claims-67.json")
score = load("data/scorecard-2026-12-23.json")
unsolved = load("data/unsolved-problems-62.json")
news = load("data/news-sources-25.json")
assert len(claims) == 67 and len(unsolved) == 62 and len(news) == 25
assert score["meta"]["date"] == "2026-12-23" and len(score["companies"]) == 4

html = io.open(os.path.join(BASE, "frontend", "index_v6.html"), encoding="utf-8").read()

# 1) 替换 4 个内嵌 JSON
for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news), ("scorecardData", score)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

# 2) 文案与计数
reps = [
    ("顶级问题库 53 条 / 未解问题分级 62 条 / 消息来源 20 条 / 能力榜 · 数据截止 2026-12-21",
     "顶级问题库 67 条 / 未解问题分级 62 条 / 消息来源 25 条 / 能力榜 · 数据截止 2026-12-23"),
    ('<h2>顶级数学问题 · 宣称事件库 <span class="pill">53 条 · 2024-01 ~ 2026-12</span></h2>',
     '<h2>顶级数学问题 · 宣称事件库 <span class="pill">67 条 · 2024-01 ~ 2026-12</span></h2>'),
    ("本页 53 条 = v2.0 的 46 条 + 12-21 增补 7 条（4D 光滑庞加莱×2、BSD、Rubinstein 核验、Sutherland 41 项核验、FLT 新证法、Clay 声明）；每行带「是否计入主口径」原始判定与来源。",
     "本页 67 条 = v2.1 的 53 条 + 12-23 增补 14 条（Anthropic 无外力 NS、双方 Valiant VP≠VNP、Anthropic ETH、OpenAI 霍奇 CM 特殊情形、人类 940 页 GRH 草稿、AGMAI 声明、424 人联署、Sutherland 48 项 BSD 终检、数学家要求公开解释、Science 年度突破、密码学联合声明等）；每行带「是否计入主口径」原始判定与来源。"),
    ('<h2>消息来源 · 新闻与出处 <span class="pill">20 条 · 2026-12-14 ~ 12-21</span></h2>',
     '<h2>消息来源 · 新闻与出处 <span class="pill">25 条 · 2026-12-14 ~ 12-23</span></h2>'),
    ("数学 / 形式化相关（8 条）", "数学 / 形式化相关（11 条）"),
    ("经济 / 金融相关（12 条）", "经济 / 金融相关（14 条）"),
    ("MCP / 公开 API，2026-12-21 检索；每条保留", "MCP / 公开 API，2026-12-21 与 12-23 两轮检索；每条保留"),
    ("访问日期：2026-12-21。新闻清单原始文件：AIHOT数学经济新闻搜索清单_2026-12-21.md（含 31 条去重结果与 11 条噪声说明）。",
     "访问日期：2026-12-23（12-23 增补 5 条：BSD 预印本、密码学联合声明争议、Mistral Discovery、数学家要求公开解释×2）。新闻清单原始文件：AIHOT数学经济新闻搜索清单_2026-12-21.md（含 31 条去重结果与 11 条噪声说明）。"),
    ('<h2>AI 公司顶级数学能力计分卡 <span class="pill">2026-12-21 · 编辑部侧写</span></h2>',
     '<h2>AI 公司顶级数学能力计分卡 <span class="pill">2026-12-23 · 编辑部侧写（v2.2 更新）</span></h2>'),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:50]
    html = html.replace(old, new)

out = os.path.join(BASE, "frontend", "index_v7.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
print("tabs:", re.findall(r'data-tab="([a-z]+)"', html)[:10])
print("claims rows:", html.count('"序号":'))
