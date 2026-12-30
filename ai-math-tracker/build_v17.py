# -*- coding: utf-8 -*-
"""
build_v17.py — 大模型公司数学动态防漏库上线（v16 → v17，版本标记 v2.12.0）：
  - 新增第 11 个标签页「全公司数学动态」（#llmnews）：21 家公司、42 条核实记录，未达顶级口径者逐条标记原因
  - 公司覆盖矩阵 + FrontierMath T4 研究级基准官方分数对比图（标注「基准非突破」）
  - 计分卡 others 说明同步更新（主榜分数与主库条数完全不变）
输入：frontend/index_v16.html + data/*.json + llm_news_ui.js + site_v16.css
输出：frontend/index_v17.html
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
news = load("data/news-sources-32.json")
growth = load("data/growth-curve-2026-12-30.json")
llmnews = load("data/llm-company-math-news.json")

assert len(claims) == 86 and len(unsolved) == 62 and len(news) == 32
assert len(score["events"]) == 33 and len(score["companies"]) == 5
assert abs(score["companies"][1]["score"] - 23.2) < 1e-6
assert llmnews["meta"]["company_count"] == 21 and llmnews["meta"]["record_count"] == 42

html = io.open(os.path.join(FRONT, "index_v16.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news),
                 ("scorecardData", score), ("growthData", growth)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

# 补充最新 CSS（含 ln-* 卡片样式）
css_all = io.open(os.path.join(BASE, "site_v16.css"), encoding="utf-8").read()
html = html.replace("</head>", '<style id="v17Css">\n' + css_all + "\n</style>\n</head>", 1)

# 版本徽标与副标题
reps = [
    ("<span>v2.11.0 · 网站 v16</span>", "<span>v2.12.0 · 网站 v17</span>"),
    ("顶级问题库 86 条 / 未解问题分级 62 条 / 消息来源 32 条 / 能力榜（含不明确主体） / 发展曲线（按天间隔 · 6 种拟合） / 拟合实验室 · 数据截止 2026-12-30（强 BSD T3 · 匿名主体单列）",
     "顶级问题库 86 条 / 未解 62 条 / 消息 32 条 / 能力榜（含不明确主体） / 发展曲线 / 拟合实验室 / 全公司数学动态（21 家 · 42 条防漏记录） · 数据截止 2026-12-30"),
    ('AI 数学进展追踪台 · v2.11.0（前端 v16）', 'AI 数学进展追踪台 · v2.12.0（前端 v17）'),
    ('<button class="tab tab-hl" data-tab="lab">拟合实验室 <span class="cnt">NEW</span></button>',
     '<button class="tab tab-hl" data-tab="lab">拟合实验室</button>\n    <button class="tab tab-hl" data-tab="llmnews">全公司数学动态 <span class="cnt">21 家</span></button>'),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:50]
    html = html.replace(old, new, 1)

# Hero 增加「全公司数学动态」按钮（site_ui_v16.js 自动绑定 data-v16-tab）
old_btn = '<button type="button" class="hero-btn" data-v16-tab="score">'
hero_ln_btn = ('<button type="button" class="hero-btn" data-v16-tab="llmnews">'
               '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" style="vertical-align:-2px;margin-right:5px"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 4v16"/></svg>全公司数学动态</button>\n          ')
assert old_btn in html
html = html.replace(old_btn, hero_ln_btn + old_btn, 1)

panel_html = """
  <!-- 第 11 标签页：全公司数学动态（防漏补充层） -->
  <section class="panel" id="llmnews">
    <div class="card v5-intro">
      <h2>全公司数学动态 · 防漏补充层 <span class="pill">21 家公司 · 42 条核实记录</span></h2>
      <p><b>回答「Google、Kimi、GLM、DeepSeek 等公司是不是没有数学突破？」</b>：不是！它们在数学上投入很大——有开源 Lean 证明模型（DeepSeek-Prover-V2、Kimi×Numina Kimina-Prover、Mistral Leanstral、字节 Seed-Prover）、奥数金牌系统（Gemini、AlphaProof、面壁端侧模型）、以及很高的研究级基准分（Kimi K3.1 Pro 65.9%、Qwen4 Max 53.7% 等）。<b>它们主榜为 0 或分数低，是因为手册口径主动剔除了竞赛题、基准测试与已证定理形式化</b>，且不少公司（如 DeepMind）自己也不宣称「解决千年难题」。</p>
      <p><b>本页规则</b>：把未达顶级数学问题主口径的数学相关成果全部记录，并用<span class="pill">分类标签</span>和黄色「为何未进顶级主榜」框逐条写明原因。<b>本页为补充层，不修改主榜分数与主库主口径</b>。已在主库/R 副榜存在的条目以「交叉引用」方式标明，不重复计分。</p>
    </div>

    <div class="gc-kpi-grid" id="lnKpis"></div>

    <div class="card">
      <h2>研究级数学基准参考：Epoch FrontierMath Tier 4 官方得分 <span class="pill">测试集成绩 · 非开放问题 · 不计主榜</span></h2>
      <p class="footnote" style="margin-top:0;margin-bottom:10px">FrontierMath Tier 4 v2 为 Epoch AI 官方运行（43 道有答案的研究级难题，允许 Python 与最多 100 万 token 预算），中等分数段标准误约 ±7–8 分。仅列出该表有官方分数的模型（按公司最佳型号）；字节、百度、星火等未出现在该官方表，不代表没有数学能力。</p>
      <div style="height:390px;position:relative"><canvas id="lnT4Chart"></canvas></div>
    </div>

    <div class="card">
      <h2>21 家公司数学动态一览矩阵 <span class="pill">点击「看 N 条」筛选下方明细</span></h2>
      <div class="table-scroll"><table>
        <thead><tr><th>公司 / 机构</th><th>一句话判断</th><th>代表项目 / 模型</th><th>开放问题 / 主口径状态</th><th>为什么主榜为 0 或很少</th><th>明细</th></tr></thead>
        <tbody id="lnCompanyBody"></tbody>
      </table></div>
    </div>

    <div class="card" id="lnFilterCard">
      <h2>逐条防漏明细与筛选</h2>
      <div class="lab-controls" style="margin-bottom:10px">
        <label class="lab-field">公司
          <select id="lnCompany"><option value="">全部公司（21 家）</option></select>
        </label>
        <label class="lab-field">分类标记
          <select id="lnCat"><option value="">全部分类（7 类）</option></select>
        </label>
        <label class="lab-field">地区
          <select id="lnRegion"><option value="">全部地区</option><option value="国外">国外</option><option value="国内">国内</option></select>
        </label>
        <label class="lab-field">关键词搜索
          <input type="search" id="lnSearch" placeholder="Lean / Kimi / IMO / 开源…" style="min-width:180px">
        </label>
        <div style="padding-bottom:8px">
          <label class="check-inline"><input type="checkbox" id="lnOnlyOpen"> 只看开放问题相关</label>
          <label class="check-inline"><input type="checkbox" id="lnOnlyOss"> 只看含开源</label>
        </div>
        <div style="padding-bottom:4px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
          <button type="button" class="btn" id="lnReset">重置筛选</button>
          <button type="button" class="btn primary" id="lnViewCards">卡片</button>
          <button type="button" class="btn" id="lnViewTable">表格</button>
          <span class="pill" id="lnCount">—</span>
        </div>
      </div>
      <div id="lnCards" class="ln-grid"></div>
      <div id="lnTableWrap" style="display:none"><table>
        <thead><tr><th>日期</th><th>公司</th><th>分类标记</th><th>事件与摘要</th><th>为何未进顶级主榜</th><th>来源链接</th></tr></thead>
        <tbody id="lnTableBody"></tbody>
      </table></div>
    </div>
  </section>
"""

anchor = "</div><!-- /.wrap -->"
assert anchor in html, "wrap close anchor missing"
html = html.replace(anchor, panel_html + "\n" + anchor, 1)

ln_js = io.open(os.path.join(BASE, "llm_news_ui.js"), encoding="utf-8").read().replace("</", "<\\/")
extra = ('<script type="application/json" id="llmNewsData">' + js_json(llmnews) + '</script>\n'
         '<script>\n' + ln_js + '\n</script>\n')
assert html.count("</body>") == 1
html = html.replace("</body>", extra + "</body>", 1)

out = os.path.join(FRONT, "index_v17.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html), "| 11 tabs | llmnews items", llmnews["meta"]["record_count"])
