# -*- coding: utf-8 -*-
"""
build_v16.py — 2026-12-30 大幅度前端迭代（v15 → v16，网站版本标记 v2.11.0）：
  1. 全新设计系统：渐变 Hero、玻璃拟态吸顶标签栏、卡片/表格/KPI 精修、深色模式（记忆偏好）
  2. 发展曲线（按天间隔 + 6 种拟合）深度合并进第 9 标签页：窗口切换实时前端重拟合、模型开关、
     +30 天外推与 95% 残差波动带、事件散点、R² 对比、动态精度表
  3. 新增第 10 个标签页「拟合实验室」：可选序列（总分 / 各主体 / 事件数 / 日增量）、自定义日期区间、
     外推天数滑块（0–60 天）、AIC/BIC 排序、残差诊断图、模型 R² 排行
  4. 生成独立新页面 frontend/growth-fit-lab.html（由 build_lab_page.py 同步产出）
输入：frontend/index_v15.html + data/*.json + 前端资源文件
输出：frontend/index_v16.html
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
FRONT = os.path.join(BASE, "frontend")


def load(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def read_txt(name):
    with io.open(os.path.join(BASE, name), encoding="utf-8") as f:
        return f.read()


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


claims = load("data/top-claims-86.json")
score = load("data/scorecard-2026-12-23.json")
unsolved = load("data/unsolved-problems-62.json")
news = load("data/news-sources-32.json")
growth = load("data/growth-curve-2026-12-30.json")
assert len(claims) == 86 and len(unsolved) == 62 and len(news) == 32
assert len(score["events"]) == 33 and len(score["companies"]) == 5
assert abs(score["companies"][1]["score"] - 23.2) < 1e-6

css_v16 = read_txt("site_v16.css")
engine_js = read_txt("growth_engine.js").replace("</", "<\\/")
ui_js = read_txt("growth_ui_v16.js").replace("</", "<\\/")
site_js = read_txt("site_ui_v16.js").replace("</", "<\\/")

html = io.open(os.path.join(FRONT, "index_v15.html"), encoding="utf-8").read()

# 1) 注入最新 4 份内嵌 JSON
for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news), ("scorecardData", score)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

# 2) 追加新版 CSS（放在所有原 <style> 之后以稳定覆盖）
assert html.count("</head>") == 1
html = html.replace("</head>", "<style>\n" + css_v16 + "\n</style>\n</head>", 1)

# 3) 替换头部为渐变 Hero + 吸顶标签栏（10 个标签）
m_head = re.search(r"  <header class=\"top\">.*?  </header>\n\n  <div class=\"tabs\">.*?\n  </div>\n", html, flags=re.S)
assert m_head, "header/tabs block not found"

tabs_bar = """  <div class="tabs-sticky">
  <div class="tabs">
    <button class="tab active" data-tab="dash">总览看板</button>
    <button class="tab" data-tab="list">全部记录</button>
    <button class="tab" data-tab="entry">录入新进展</button>
    <button class="tab" data-tab="special">722 专题</button>
    <button class="tab" data-tab="claims">顶级问题库 <span class="cnt">86</span></button>
    <button class="tab" data-tab="unsolved">未解问题分级 <span class="cnt">62</span></button>
    <button class="tab" data-tab="sources">消息来源 <span class="cnt">32</span></button>
    <button class="tab" data-tab="score">能力榜 <span class="cnt">5</span></button>
    <button class="tab tab-hl" data-tab="growth">发展曲线 <span class="cnt">6 拟合</span></button>
    <button class="tab tab-hl" data-tab="lab">拟合实验室 <span class="cnt">NEW</span></button>
  </div>
  </div>
"""

hero = """  <header class="hero-v16">
    <div class="hero-v16-in">
      <div class="hero-badges">
        <span><i class="live-dot"></i>持续追踪 · 公开数据源核验</span>
        <span>v2.11.0 · 网站 v16</span>
        <span>数据截止 2026-12-30</span>
      </div>
      <h1>AI 数学进展追踪台</h1>
      <div class="sub">顶级问题库 86 条 / 未解问题分级 62 条 / 消息来源 32 条 / 能力榜（含不明确主体） / 发展曲线（按天间隔 · 6 种拟合） / 拟合实验室 · 数据截止 2026-12-30（强 BSD T3 · 匿名主体单列）</div>
      <div class="hero-bottom">
        <div class="hero-scope"><b>口径</b>：只统计公开未证明的研究级难题（千禧年七题、著名猜想等），<b>不含</b>竞赛题与已证定理形式化。强 BSD 经 Rubinstein 独立核验升 T3；匿名 constantterm 单列「不明确」。</div>
        <div class="hero-actions">
          <button type="button" class="hero-btn solid" data-v16-tab="growth"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" style="vertical-align:-2px;margin-right:5px"><path d="M3 17l6-6 4 4 8-8"/><path d="M14 7h7v7"/></svg>发展曲线</button>
          <button type="button" class="hero-btn" data-v16-tab="lab"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" style="vertical-align:-2px;margin-right:5px"><path d="M9 3h6M10 3v6l-6 9a2 2 0 002 3h12a2 2 0 002-3l-6-9V3"/></svg>拟合实验室</button>
          <button type="button" class="hero-btn" data-v16-tab="score"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" style="vertical-align:-2px;margin-right:5px"><path d="M8 21h8M12 17v4M7 4h10v6a5 5 0 01-10 0V4zM7 6H4v2a3 3 0 003 3M17 6h3v2a3 3 0 01-3 3"/></svg>能力榜</button>
          <button type="button" class="hero-btn" id="themeToggle">☾ 深色模式</button>
        </div>
      </div>
    </div>
  </header>
"""

html = html[:m_head.start()] + hero + "\n" + tabs_bar + html[m_head.end():]

# 3.5 修复历史遗留的 .wrap 提前闭合（722 专题末尾多出一个 </div>，导致后续所有标签页掉出 1320px 容器）
old_wrap_bug = "</div>\n  </section>\n</div>\n\n  <!-- 顶级问题库 -->"
new_wrap_fix = "</div>\n  </section>\n\n  <!-- 顶级问题库 -->"
assert html.count(old_wrap_bug) == 1
html = html.replace(old_wrap_bug, new_wrap_fix, 1)

# 4) 替换第 9 标签页并新增第 10 标签页「拟合实验室」
marker = "  <!-- 发展曲线 -->"
pos = html.index(marker)
html = html[:pos]

growth_sec = """
  <!-- 发展曲线（合并入主页面，支持实时重拟合） -->
  <section class="panel" id="growth">
    <div class="card v5-intro">
      <h2>发展曲线 · 按天间隔与 6 种拟合 <span class="pill">实时前端拟合引擎</span></h2>
      <p>横轴为<b>天数间隔</b>（t = 距 2026-05-01 的天数），纵轴为主榜 M/H 级净得分按事件日期叠加的累计曲线。合并了 <b>线性、指数、幂律、二次多项式、Logistic、分段线性</b> 六种模型，可直接在页面内切换时间窗口即时重算。</p>
    </div>
    <div class="gc-kpi-grid" id="gcKpis"></div>
    <div class="card">
      <h2>窗口与模型控制</h2>
      <div class="lab-controls">
        <label class="lab-field">时间窗口
          <select id="gcWindow">
            <option value="0">全部（2026-05-01 起 · 244 天）</option>
            <option value="120">近 120 天</option>
            <option value="90">近 90 天</option>
            <option value="60">近 60 天</option>
            <option value="30">近 30 天</option>
          </select>
        </label>
        <div style="padding-bottom:8px">
          <label class="check-inline"><input type="checkbox" id="gcShowForecast" checked> +30 天外推与 95% 波动带</label>
          <label class="check-inline"><input type="checkbox" id="gcShowEvents"> 标注计分事件散点</label>
        </div>
      </div>
      <div class="model-chips" id="gcModelToggles"></div>
      <div class="chart-h"><canvas id="gcMainChart"></canvas></div>
      <div class="footnote" id="gcMeta" style="margin-top:12px"></div>
    </div>
    <div class="grid2">
      <div class="card"><h2>各主体累计得分（按天）</h2><div class="chart-h-sm"><canvas id="gcCompanyChart"></canvas></div></div>
      <div class="card"><h2>当日净增分与 7 日移动平均</h2><div class="chart-h-sm"><canvas id="gcIncChart"></canvas></div></div>
    </div>
    <div class="card">
      <h2>拟合优度对比（R² 与调整 R²）</h2>
      <div class="chart-h-sm"><canvas id="gcCompareChart"></canvas></div>
    </div>
    <div class="card">
      <h2>模型精度对比表 <span class="pill">蓝底行 = 当前窗口最佳 R²</span></h2>
      <div class="table-scroll"><table>
        <thead><tr><th>方法</th><th>公式</th><th>R²</th><th>调整 R²</th><th>RMSE</th><th>MAE</th><th>AIC</th><th>窗口末实际</th><th>+30 天外推</th></tr></thead>
        <tbody id="gcFitBody"></tbody>
      </table></div>
    </div>
    <div class="card">
      <h2>各主体线性日均增速（当前窗口）</h2>
      <div class="table-scroll"><table>
        <thead><tr><th>主体</th><th>窗口末累计得分</th><th>占比</th><th>线性日均斜率（分/天）</th><th>线性拟合 R²</th></tr></thead>
        <tbody id="gcSlopeBody"></tbody>
      </table></div>
    </div>
  </section>

  <!-- 新增第 10 标签页：拟合实验室 -->
  <section class="panel" id="lab">
    <div class="card v5-intro">
      <h2>拟合实验室 · 模型选择与残差诊断 <span class="pill">新页面 · v16</span></h2>
      <p>选择任意目标序列（主榜总分、单个公司累计得分、累计事件数或日净增分）与任意时间区间，用 6 种数学模型实时拟合，对比 <b>AIC / BIC / 调整 R² / RMSE</b>，查看残差分布与最优模型的外推波动带。</p>
    </div>
    <div class="card">
      <h2>实验参数</h2>
      <div class="lab-controls">
        <label class="lab-field">目标序列
          <select id="lbSeries"><option value="total">主榜累计总分</option></select>
        </label>
        <label class="lab-field">时间区间
          <select id="lbWindow">
            <option value="all">全部区间</option>
            <option value="120">近 120 天</option>
            <option value="90">近 90 天</option>
            <option value="60">近 60 天</option>
            <option value="30">近 30 天</option>
            <option value="custom">自定义起止日期</option>
          </select>
        </label>
        <label class="lab-field">起始日 <input type="date" id="lbStart" min="2026-05-01" max="2026-12-30" value="2026-11-01"></label>
        <label class="lab-field">截止日 <input type="date" id="lbEnd" min="2026-05-01" max="2026-12-30" value="2026-12-30"></label>
        <label class="lab-field">外推天数 <span id="lbHorizonVal" style="color:var(--blue);font-weight:700">30 天</span>
          <input type="range" id="lbHorizon" min="0" max="60" step="5" value="30">
        </label>
      </div>
      <div class="model-chips" id="lbModelToggles"></div>
      <div class="chart-h"><canvas id="lbMainChart"></canvas></div>
    </div>
    <div class="grid2">
      <div class="card"><h2>最优模型残差诊断（绿=实际高于拟合、红=实际低于拟合）</h2><div class="chart-h-sm"><canvas id="lbResidChart"></canvas></div></div>
      <div class="card"><h2>模型 R² 横向排行</h2><div class="chart-h-sm"><canvas id="lbCompareChart"></canvas></div></div>
    </div>
    <div class="card">
      <div class="best-banner" id="lbBestNote"></div>
      <h2>模型排序表（按 AIC 越小越好排序）</h2>
      <div class="table-scroll"><table>
        <thead><tr><th>排名 / 模型</th><th>R²</th><th>调整 R²</th><th>RMSE</th><th>MAE</th><th>AIC</th><th>BIC</th><th>外推末值</th><th>公式</th></tr></thead>
        <tbody id="lbTableBody"></tbody>
      </table></div>
    </div>
  </section>
"""

tail_scripts = (
    '<script type="application/json" id="growthData">' + js_json(growth) + '</script>\n'
    '<script>\n' + engine_js + '\n</script>\n'
    '<script>\n' + ui_js + '\n</script>\n'
    '<script>\n' + site_js + '\n</script>\n'
    '<button type="button" class="back-top" id="backTop" title="回到顶部" aria-label="回到顶部">↑</button>\n'
    '<footer class="footer-v16" style="max-width:1320px;margin-left:auto;margin-right:auto;padding-left:26px;padding-right:26px">'
    '<span>AI 数学进展追踪台 · v2.11.0（前端 v16）· 数据截止 2026-12-30 · 口径与局限见「能力榜」底部说明</span>'
    '<span class="kbd-hint">快捷键：Alt + 1~9 / 0 切换标签 · 支持 #growth / #lab 直达链接</span>'
    '</footer>\n'
    '</body>\n</html>'
)

out_html = html + growth_sec + "\n</div><!-- /.wrap -->\n" + tail_scripts
with io.open(os.path.join(FRONT, "index_v16.html"), "w", encoding="utf-8") as f:
    f.write(out_html)
print("wrote", os.path.join(FRONT, "index_v16.html"), "bytes", len(out_html))
