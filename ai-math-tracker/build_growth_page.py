# -*- coding: utf-8 -*-
"""生成独立发展曲线页 frontend/growth_curve.html（与网站第 9 标签页共用数据/渲染代码）。"""
import io, os, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
data = io.open(os.path.join(ROOT, "data", "growth-curve-2026-12-30.json"), encoding="utf-8").read()
render = io.open(os.path.join(BASE, "growth_render.js"), encoding="utf-8").read()

html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI 顶级数学能力发展曲线 · 按天间隔与多种拟合</title>
<script src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<style>
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
 margin:0;padding:24px;background:#f6f8fb;color:#1f2937;line-height:1.65}
.wrap{max-width:1220px;margin:0 auto}
h1{font-size:24px;margin:0 0 6px}h2{font-size:17px;margin:0 0 10px}
.sub{color:#6b7280;font-size:13px;margin-bottom:18px}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:18px 20px;margin-bottom:16px}
.chart{height:360px;position:relative}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:8px 10px;border-bottom:1px solid #e5e7eb;text-align:left}
th{background:#f9fafb;font-weight:600;color:#374151}
.note{font-size:12px;color:#6b7280;margin-top:10px}
</style></head><body><div class="wrap">
<h1>AI 顶级数学能力发展曲线 · 按天间隔与多种拟合</h1>
<div class="sub">数据截止 2026-12-30 · 主榜累计总分（含强 BSD T3 与「不明确（匿名主体）」）· 6 种拟合方法</div>
<div class="card"><div class="note" id="gcMeta"></div></div>
<div class="card"><h2>① 主榜累计总分（实际阶梯） vs 6 种拟合曲线</h2><div class="chart"><canvas id="gcMainChart"></canvas></div></div>
<div class="card"><h2>② 各主体累计得分（按天）</h2><div class="chart"><canvas id="gcCompanyChart"></canvas></div></div>
<div class="card"><h2>③ 当日新增分与 7 日移动平均（平滑）</h2><div class="chart"><canvas id="gcIncChart"></canvas></div></div>
<div class="card"><h2>④ 拟合方法与精度对比（R² / RMSE / MAE；+30 天外推仅作描述性参考）</h2>
<table><thead><tr><th>方法</th><th>公式 / 断点</th><th>R²</th><th>RMSE</th><th>MAE</th><th>12-30 拟合值</th><th>+30 天外推</th></tr></thead>
<tbody id="gcFitBody"></tbody></table></div>
<div class="card"><h2>⑤ 各主体线性日均增速</h2>
<table><thead><tr><th>主体</th><th>主榜得分</th><th>占比</th><th>线性日均斜率（分/天）</th><th>线性拟合 R²</th></tr></thead>
<tbody id="gcSlopeBody"></tbody></table></div>
</div>
<script type="application/json" id="growthData">__DATA__</script>
<script>__RENDER__</script>
</body></html>""".replace("__DATA__", data).replace("__RENDER__", render)

out = os.path.join(BASE, "frontend", "growth_curve.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
