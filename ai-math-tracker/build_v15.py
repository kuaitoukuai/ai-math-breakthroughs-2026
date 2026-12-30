# -*- coding: utf-8 -*-
"""
build_v15.py — 2026-12-30 口径拍板与「发展曲线」标签页（v14 → v15）：
  - 强 BSD T2.6 → T3（大罗 12-30 拍板）：OpenAI 22.7 → 23.2（指数 94）
  - #85 匿名 constantterm/gln 单列「不明确（匿名主体）」进入主榜（H/T2.6 = 2.1，第 5）
  - 新增第 9 个标签页「发展曲线」：按天间隔累计总分 + 6 种拟合（线性/指数/幂律/二次/Logistic/分段线性）
输入：frontend/index_v14.html、data/top-claims-86.json、data/scorecard-2026-12-23.json、
      data/unsolved-problems-62.json、data/news-sources-32.json、data/growth-curve-2026-12-30.json、
      growth_render.js
输出：frontend/index_v15.html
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
growth = load("data/growth-curve-2026-12-30.json")
assert len(claims) == 86 and len(unsolved) == 62 and len(news) == 32
assert len(score["events"]) == 33 and len(score["companies"]) == 5
assert abs(score["companies"][1]["score"] - 23.2) < 1e-6
assert score["companies"][4]["name"] == "不明确（匿名主体）"
assert score["events"][-1]["tier"] == "T2.6" and score["events"][-1]["company"] == "unspecified"
assert abs(score["events"][4]["points"] - 4.0) < 1e-6

html = io.open(os.path.join(BASE, "frontend", "index_v14.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news), ("scorecardData", score)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

# 文案同步
reps = [
    ("顶级问题库 86 条 / 未解问题分级 62 条 / 消息来源 32 条 / 能力榜 · 数据截止 2026-12-30（朗兰兹批次）",
     "顶级问题库 86 条 / 未解问题分级 62 条 / 消息来源 32 条 / 能力榜 / 发展曲线 · 数据截止 2026-12-30（强 BSD T3 · 匿名主体单列）"),
    ('<span class="pill">2026-12-30 · 编辑部侧写（v2.9.0 · 朗兰兹批次）</span>',
     '<span class="pill">2026-12-30 · 编辑部侧写（v2.10.0 · 强 BSD T3 / 匿名主体单列）</span>'),
    ('<button class="tab" data-tab="score">能力榜</button>',
     '<button class="tab" data-tab="score">能力榜</button>\n    <button class="tab" data-tab="growth">发展曲线</button>'),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:60]
    html = html.replace(old, new, 1)

# 新增第 9 个标签页面板 + 数据 + 渲染代码
render = io.open(os.path.join(BASE, "growth_render.js"), encoding="utf-8").read()
growth_section = """
  <!-- 发展曲线 -->
  <section class="panel" id="growth">
    <div class="card v5-intro">
      <h2>发展曲线 · 按天间隔与多种拟合 <span class="pill">2026-05-01 ~ 2026-12-30 · 244 天</span></h2>
      <p>以主榜 33 条计分事件的<b>日期</b>为横轴（<b>t = 距 2026-05-01 的天数</b>），逐日叠加 M/H 级净得分（得分 − 撤回扣分），形成累计总分阶梯曲线；仅到月份的日期取该月 1 日。用 <b>线性、指数、幂律、二次多项式、Logistic（S 曲线）、分段线性（自动断点）</b> 六种方法拟合，并给出 R² / RMSE / MAE 与 +30 天描述性外推，另附各主体累计曲线与 7 日移动平均增量。</p>
      <p><b>读法提醒</b>：这是按事件日期叠加的累计阶梯，不是连续物理过程；样本集中爆发于 11–12 月，最佳拟合为分段线性（断点 2026-11-20），指数/Logistic 外推不确定性极大，不构成预测。</p>
    </div>
    <div class="card"><div class="footnote" id="gcMeta" style="margin:0"></div></div>
    <div class="card"><h2>① 主榜累计总分（实际阶梯） vs 6 种拟合曲线</h2>
      <div style="height:360px;position:relative"><canvas id="gcMainChart"></canvas></div></div>
    <div class="card"><h2>② 各主体累计得分（按天）</h2>
      <div style="height:340px;position:relative"><canvas id="gcCompanyChart"></canvas></div></div>
    <div class="card"><h2>③ 当日新增分与 7 日移动平均（平滑）</h2>
      <div style="height:300px;position:relative"><canvas id="gcIncChart"></canvas></div></div>
    <div class="card" style="overflow-x:auto"><h2>④ 拟合方法与精度对比</h2>
      <table><thead><tr><th>方法</th><th>公式 / 断点</th><th>R²</th><th>RMSE</th><th>MAE</th><th>12-30 拟合值</th><th>+30 天外推</th></tr></thead>
      <tbody id="gcFitBody"></tbody></table>
      <div class="footnote">外推仅作描述性参考；主榜累计总分 59.05 分（含强 BSD T3 与匿名主体 T2.6）。</div></div>
    <div class="card" style="overflow-x:auto"><h2>⑤ 各主体线性日均增速</h2>
      <table><thead><tr><th>主体</th><th>主榜得分</th><th>占比</th><th>线性日均斜率（分/天）</th><th>线性拟合 R²</th></tr></thead>
      <tbody id="gcSlopeBody"></tbody></table></div>
  </section>
"""

assert html.count("</body>") == 1
html = html.replace("</body>", growth_section + "</body>", 1)
growth_js = ('<script type="application/json" id="growthData">' + js_json(growth) + '</script>\n'
             '<script>\n' + render + '\n'
             'document.querySelector(\'.tab[data-tab="growth"]\').addEventListener(\'click\',renderGrowthPage);\n'
             '</script>\n')
html = html.replace("</body>", growth_js + "</body>", 1)

out = os.path.join(BASE, "frontend", "index_v15.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html), "| tabs 9 | growth fits", len(growth["fits"]))
