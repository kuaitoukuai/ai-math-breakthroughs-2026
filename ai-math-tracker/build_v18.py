# -*- coding: utf-8 -*-
"""
build_v18.py — 顶级数学问题「解决个数」多方法预测页上线（v17 → v18，版本标记 v2.13.0）：
  - 新增第 12 个标签页「解题数预测」（#forecast）：按个数（非分数）拟合 5 家公司与总体
  - 6 种互补方法（线性 / 泊松窗口速率 / 近 30 天动量 / 幂律 / 二次 / Logistic 饱和），稀疏主体自动剔除不可识别模型
  - 预测未来 7 天、1 个月(30天)、1 季度(90天)、半年(180天)、1 年(365天)：期望新增、95% 泊松概率区间、到期累计总数
  - 支持三种计数口径切换（净宣称 / 全部宣称 / 高置信核验 ≥T2.5）与拟合窗口切换，实时重算
输入：frontend/index_v17.html + data/solved-forecast-2026-12-30.json + forecast_engine.js + forecast_ui.js
输出：frontend/index_v18.html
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
forecast = load("data/solved-forecast-2026-12-30.json")

assert len(claims) == 86 and len(score["events"]) == 33
assert forecast["meta"]["current_totals"] == {"net": 30, "all": 33, "high": 21}

html = io.open(os.path.join(FRONT, "index_v17.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news),
                 ("scorecardData", score), ("growthData", growth), ("llmNewsData", llmnews)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

css_all = io.open(os.path.join(BASE, "site_v16.css"), encoding="utf-8").read()
html = html.replace("</head>", '<style id="v18Css">\n' + css_all + "\n</style>\n</head>", 1)

reps = [
    ("<span>v2.12.0 · 网站 v17</span>", "<span>v2.13.0 · 网站 v18</span>"),
    ("全公司数学动态（21 家 · 42 条防漏记录） · 数据截止 2026-12-30",
     "全公司数学动态 / 解题数预测（1 个月 · 1 季度多模型外推） · 数据截止 2026-12-30"),
    ("AI 数学进展追踪台 · v2.12.0（前端 v17）", "AI 数学进展追踪台 · v2.13.0（前端 v18）"),
    ('<button class="tab tab-hl" data-tab="llmnews">全公司数学动态 <span class="cnt">21 家</span></button>',
     '<button class="tab tab-hl" data-tab="llmnews">全公司数学动态 <span class="cnt">21 家</span></button>\n    <button class="tab tab-hl" data-tab="forecast">解题数预测 <span class="cnt">NEW</span></button>'),
    ('<button type="button" class="hero-btn" id="themeToggle">',
     '<button type="button" class="hero-btn" data-v16-tab="forecast">解题数预测</button>\n          <button type="button" class="hero-btn" id="themeToggle">'),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:50]
    html = html.replace(old, new, 1)

# 在发展曲线与能力榜挂入口横幅（data-goto 由主脚本原生绑定）
g_old = '合并了 <b>线性、指数、幂律、二次多项式、Logistic、分段线性</b> 六种模型，可直接在页面内切换时间窗口即时重算。</p>'
g_new = (g_old + '\n      '
         '<p><a href="#forecast" data-goto="forecast" class="fc-banner-link">'
         '→ 前往「解题数预测」：按个数拟合各公司与总体，外推未来 1 个月 / 1 季度 / 半年 / 1 年</a></p>')
assert g_old in html
html = html.replace(g_old, g_new, 1)

s_old = '<p><b>声明</b>：这是依据公开报道做的<b>能力侧写</b>'
s_new = ('<p><a href="#forecast" data-goto="forecast" class="fc-banner-link">'
         '→ 按「解题个数」预测未来 1 个月 / 1 个季度各公司能解决多少（6 种模型外推）</a></p>\n      '
         '<p><b>声明</b>：这是依据公开报道做的<b>能力侧写</b>')
assert s_old in html
html = html.replace(s_old, s_new, 1)

panel_html = """
  <!-- 第 12 标签页：解题数预测 -->
  <section class="panel" id="forecast">
    <div class="card v5-intro">
      <h2>顶级数学问题「解决个数」预测 <span class="pill">按个数拟合 · 6 种模型 · 多时间尺度外推</span></h2>
      <p>之前「发展曲线 / 拟合实验室」拟合的是<b>加权分数</b>，本页直接拟合<b>个数（件数）</b>：统计各公司与总体在主榜 M（千禧年难题）/ H（世纪级名题）级问题上的事件个数，用 <b>线性趋势、泊松速率、近 30 天动量速率、幂律、二次趋势、Logistic 饱和</b> 六种模型分别外推未来 <b>1 个月（30 天）、1 个季度（90 天）、半年（180 天）、1 年（365 天）</b> 及 7 天的个数。</p>
      <div class="fc-warn-box">
        <b>必读事实边界</b>：① 本页默认「个数」= 主榜 <b>净宣称数（剔除已被人类否定/撤回的 T0 事件）</b>，<b>不等于数学界认证已解决的定理数</b>——克雷研究所至今仍认定 0 道千禧年难题被解决，命题定义保真仍在人类审计中；② 打包成果（如 Astra 十项）按主榜计分口径以 <b>1 条主榜事件</b> 计；③ 期望值可以是小数（表示概率加权平均，非承诺整数），并同时给出 <b>95% 泊松概率区间</b>（整数个数的最可能范围）。
      </div>
    </div>

    <div class="card">
      <h2>预测条件控制 <span class="pill">改动即时全页重算</span></h2>
      <div class="lab-controls">
        <label class="lab-field">计数口径（决定「算多少个」）
          <select id="fcScope">
            <option value="net" selected>净宣称数（剔除已被否定/撤回，默认）</option>
            <option value="all">全部宣称数（含被否定/撤回 T0）</option>
            <option value="high">高置信核验数（≥T2.5 独立编译/形式化核验）</option>
          </select>
        </label>
        <label class="lab-field">拟合时间窗口
          <select id="fcWindow">
            <option value="0" selected>全部观测期（2026-05-01 ~ 12-30 · 244 天）</option>
            <option value="120">近 120 天</option>
            <option value="90">近 90 天（更多计入 12 月爆发）</option>
            <option value="60">近 60 天（爆发动量主导）</option>
          </select>
        </label>
        <label class="lab-field">曲线/明细查看主体
          <select id="fcDetailSubject"></select>
        </label>
      </div>
      <div class="lab-field" style="margin-top:4px">计入主体（勾选变化时，「总体合计」与「各公司之和」同步重算）
        <div class="fc-co-chips" id="fcCoChips"></div>
      </div>
      <div class="footnote" id="fcWindowInfo" style="margin-top:12px"></div>
    </div>

    <div class="card">
      <h2>各主体与总体预测一览 <span class="pill">总体 = 各公司自下而上加总（严格可加）</span></h2>
      <div class="table-scroll"><table>
        <thead><tr>
          <th>主体</th><th>当前累计</th>
          <th>未来 1 个月（30 天）新增</th><th>1 个月末累计</th>
          <th>未来 1 季度（90 天）新增</th><th>1 季度末累计</th>
          <th>未来半年（180 天）新增</th><th>未来 1 年（365 天）新增</th>
        </tr></thead>
        <tbody id="fcSummaryBody"></tbody>
      </table></div>
      <div class="footnote">每格上方粗体为<b>综合期望新增个数</b>（单主体取有效模型中位数；总体取各公司综合期望之和）；下方依次列出「模型极值范围」与「95% 泊松概率区间（整数范围）」。点击行上方「计入主体」勾选可剔除某家公司重新汇总。</div>
    </div>

    <div class="card">
      <h2>核心结论卡片（按当前所选口径与窗口实时计算）</h2>
      <div class="fc-headline-grid" id="fcHeadline"></div>
      <div class="footnote" id="fcAutoNote" style="font-size:12.5px;color:var(--ink)"></div>
    </div>

    <div class="card">
      <h2>6 种拟合方法逐项外推明细 <span class="pill">蓝色切换上方「曲线/明细查看主体」</span></h2>
      <div class="table-scroll"><table>
        <thead><tr>
          <th>拟合方法</th><th>拟合参数 / 含义</th><th>历史拟合 R²</th>
          <th>30 天新增 / 累计</th><th>90 天新增 / 累计</th><th>180 天新增 / 累计</th><th>365 天新增 / 累计</th>
        </tr></thead>
        <tbody id="fcDetailBody"></tbody>
      </table></div>
      <div class="footnote">稀疏主体（如仅有 1 个事件的主体）跃迁次数不足时，自动停用 Logistic / 幂律模型并在表中注明原因，避免极小样本拟合出不可信的极端值。</div>
    </div>

    <div class="grid2">
      <div class="card"><h2>① 各主体未来 1 个月 vs 1 季度新增期望</h2><div class="chart-h-sm"><canvas id="fcBarChart"></canvas></div></div>
      <div class="card"><h2>② 历史累计与 6 模型未来 90 天外推（所选主体）</h2><div class="chart-h-sm"><canvas id="fcCurveChart"></canvas></div></div>
      <div class="card"><h2>③ 外推跨度拉长时各模型预测分化（7~365 天）</h2><div class="chart-h-sm"><canvas id="fcHorizonChart"></canvas></div></div>
      <div class="card"><h2>④ 不同计数口径下预测对比（净宣称 vs 含被否 vs 高置信）</h2><div class="chart-h-sm"><canvas id="fcScopeCompareChart"></canvas></div></div>
    </div>

    <div class="card">
      <h2>模型局限与解读须知</h2>
      <ul class="v5-list">
        <li><b>窗口高度敏感（最重要）</b>：2026 年 11–12 月是史无前例的集中爆发期。用「全部 244 天」拟合会把 5–10 月的低产摊薄进来（如总体 30 天约 5 个）；切到「近 60/90 天」会把 12 月节奏当作常态延续（30 天预测可翻倍至 12~14 个）。两个数字代表「保守常态」与「爆发延续」两种情景，建议同时参考。</li>
        <li><b>6 种模型的角色互补</b>：泊松全窗口速率代表「长期平均产出率」；近 30 天动量代表「当前节奏延续」；线性与二次代表趋势外推（二次允许增速放缓或加快，负增长截断为 0）；幂律与 Logistic 代表「增长受难度递增约束逐渐饱和」。</li>
        <li><b>「不明确（匿名主体）」与撤回风险</b>：匿名 constantterm 若确认归属某公司，未来模型口径可并入该公司；同时历史 OpenAI 撤回率较高，「净宣称」未额外扣除未来可能被驳回的比例（可在「全部宣称」口径对照中感知风险规模）。</li>
        <li><b>不能等同于真实数学突破速度</b>：本页预测的是「公开宣称事件发生的速率」，真正人类可理解、同行评审通过的定理产出速度远慢于此。</li>
      </ul>
    </div>
  </section>
"""

anchor = "</div><!-- /.wrap -->"
assert anchor in html
html = html.replace(anchor, panel_html + "\n" + anchor, 1)

engine_js = io.open(os.path.join(BASE, "forecast_engine.js"), encoding="utf-8").read().replace("</", "<\\/")
ui_js = io.open(os.path.join(BASE, "forecast_ui.js"), encoding="utf-8").read().replace("</", "<\\/")
extra = ('<script type="application/json" id="forecastData">' + js_json(forecast) + '</script>\n'
         '<script>\n' + engine_js + '\n</script>\n'
         '<script>\n' + ui_js + '\n</script>\n')
assert html.count("</body>") == 1
html = html.replace("</body>", extra + "</body>", 1)

out = os.path.join(FRONT, "index_v18.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html), "| 12 tabs | forecast data embedded")
