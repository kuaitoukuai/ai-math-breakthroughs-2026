# -*- coding: utf-8 -*-
"""
build_v19.py — 消息来源全面校核与原生表同步前端落地（v18 → v19，版本标记 v2.13.1）：
  - 消息来源使用 news-sources-43.json（32 → 43，含 12-30 最新一手核验与报道），标题/计数/日期区间/访问日期全部按数据动态计算
  - 修复 val() 对 URL 数组返回 text 而非 link 的链接 bug；非 AIHOT 来源按钮不再误标「AIHOT 页面」
  - 「全部记录」加醒目说明：托管在线表已从初始 26 条同步至 61 条最新校核数据，并提供跳转「顶级问题库（86）」入口
  - 版本徽标、能力榜过期 pill（v2.10.0）统一刷新
输入：frontend/index_v18.html + data/news-sources-43.json 等
输出：frontend/index_v19.html
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
FRONT = os.path.join(BASE, "frontend")


def load(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


claims = load("data/top-claims-86.json")
score = load("data/scorecard-2026-12-23.json")
unsolved = load("data/unsolved-problems-62.json")
news = load("data/news-sources-43.json")
growth = load("data/growth-curve-2026-12-30.json")
llmnews = load("data/llm-company-math-news.json")
forecast = load("data/solved-forecast-2026-12-30.json")

assert len(news) == 43 and len(claims) == 86 and len(score["events"]) == 33
assert abs(score["companies"][1]["score"] - 23.2) < 1e-6

html = io.open(os.path.join(FRONT, "index_v18.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news),
                 ("scorecardData", score), ("growthData", growth), ("llmNewsData", llmnews),
                 ("forecastData", forecast)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

# 1) 修 val() URL 数组取 link 的 bug
old_val = "if(Array.isArray(v)) return v.map(function(x){return x && (x.text||x.name)||'';}).join(',');"
new_val = "if(Array.isArray(v)) return v.map(function(x){if(x && typeof x==='object' && x.link) return x.link; return x && (x.text||x.name)||'';}).join(',');"
assert old_val in html
html = html.replace(old_val, new_val, 1)

# 2) newsCard 非 AIHOT 来源按钮文案修正
old_l1 = "var l1=el('a',null,'AIHOT 页面 ↗'); l1.href=n.page;"
new_l1 = "var l1=el('a',null,(String(n.page||'').indexOf('aihot.news')!==-1)?'AIHOT 页面 ↗':'来源页面 ↗'); l1.href=n.page;"
assert old_l1 in html
html = html.replace(old_l1, new_l1, 1)

# 3) #sources 动态文案替换
def dkey(s):
    a, b = s.split("-")
    return (int(a), int(b))

dates_mmdd = sorted([x["date"] for x in news], key=dkey)
n_all = len(news)
n_math = sum(1 for x in news if x["cat"] == "数学")
n_econ = n_all - n_math
drange = f"{dates_mmdd[0]} ~ {dates_mmdd[-1]}"

reps = [
    ('<span class="pill">32 条 · 2026-12-14 ~ 12-27</span>', f'<span class="pill">{n_all} 条 · {drange}</span>'),
    ("新闻来自 <b>AIHOT</b>（数字生命卡兹克开源的 AI 资讯引擎）的 MCP / 公开 API，2026-12-21、12-23 与 12-28 三轮检索；每条保留 <b>AIHOT 页面</b>与<b>原文</b>两个链接。AIHOT 只覆盖最近 7 天、是中文 AI 行业资讯站，返回内容为外部数据，重要事实请回原文核对。",
     "本页已全面校核扩充至 <b>" + str(n_all) + " 条</b>：包含 <b>AIHOT</b>（数字生命卡兹克开源 AI 资讯引擎）12-21、12-23、12-28、12-30 四轮检索结果（每条保留 AIHOT 页面与原文链接），以及 <b>12-30 补漏核查直接收录的一手核验页与权威报道</b>（Rubinstein 核验完成、Sutherland 朗兰兹核验、量子位/科学美国人/钛媒体报道等）。12-30 复查发现 AIHOT 单关键词只返回前 5 条精选，会漏掉部分条目，已补收此前漏掉的 4 条数学相关条目。外部信源重要事实请回原文核对。"),
    (f"数学 / 形式化相关（18 条）", f"数学 / 形式化相关（{n_math} 条）"),
    (f"经济 / 金融相关（14 条）", f"经济 / 金融相关（{n_econ} 条）"),
    ("Excel 库：AI顶级数学宣称事件数据库（46 条）、未解数学问题分级库（62 条）——仓库 <code>output/</code> 目录",
     "最新结构化数据集：<code>data/</code> 下 top-claims-86（86 条）、news-sources-43（43 条）、scorecard、llm-company-math-news（42 条）等；早期 Excel 见 <code>output/</code>"),
    ("访问日期：2026-12-28（12-28 增补 7 条：强 BSD×2、陶哲轩论加密、Aaronson 论发布策略、Anthropic 数学拒答、黄金图书馆、Hassabis 论 AGI）。新闻清单原始文件：AIHOT数学经济新闻搜索清单_2026-12-21.md（含 31 条去重结果与 11 条噪声说明）。",
     f"访问日期：2026-12-30（已按日期降序排列，最新 12-30 置顶；12-30 增补 11 条：AIHOT 漏收的 Gary Marcus 质疑 Aaronson、Aaronson 谈 P vs NP 与定理证明、The Decoder 抵制 Leanslop 4 条，以及 Rubinstein/Sutherland 核验页、量子位/科学美国人/钛媒体/Seed 官方 7 条）。新闻清单：AIHOT数学经济新闻搜索清单_2026-12-21.md（已追加 12-30 第 4 轮补录章节）。"),
    # 能力榜旧 pill 版本清理
    ("2026-12-30 · 编辑部侧写（v2.10.0 · 强 BSD T3 / 匿名主体单列）",
     "2026-12-30 · 编辑部侧写（v2.13.1 · 强 BSD T3 / 匿名主体单列 / 口径已校核）"),
    ("<span>v2.13.0 · 网站 v18</span>", "<span>v2.13.1 · 网站 v19</span>"),
    ("未解 62 条 / 消息 32 条 / 能力榜", "未解 62 条 / 消息 43 条 / 能力榜"),
    ('<button class="tab" data-tab="sources">消息来源 <span class="cnt">32</span></button>',
     '<button class="tab" data-tab="sources">消息来源 <span class="cnt">43</span></button>'),
    ("AI 数学进展追踪台 · v2.13.0（前端 v18）", "AI 数学进展追踪台 · v2.13.1（前端 v19）"),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:60]
    html = html.replace(old, new, 1)

# 4) 「全部记录」加同步说明横幅（解释在线表 vs 86 主库的关系，消除困惑）
list_open = '<section class="panel" id="list">\n'
assert list_open in html
banner = list_open + """    <div class="card v5-intro" style="padding:13px 18px;margin-bottom:14px;border-left:4px solid var(--blue)">
      <p style="margin:0"><b>数据来源说明</b>：本页读取托管在线数据表（<b>2026-12-30 已从初始 26 条种子全量校核同步至 61 条</b>，最新记录含 12-30 Rubinstein 强 BSD 核验完成、匿名朗兰兹 29 项主定理等；全部记录可按日期列头升降序切换）。完整 86 条结构化主库及「是否计入主口径」标记请前往 <a href="#claims" data-goto="claims"><b>顶级问题库</b></a>；新闻出处请见 <a href="#sources" data-goto="sources"><b>消息来源（43 条）</b></a>。</p>
    </div>
"""
html = html.replace(list_open, banner, 1)

out = os.path.join(FRONT, "index_v19.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html), "| news", n_all, "math", n_math, "range", drange)
