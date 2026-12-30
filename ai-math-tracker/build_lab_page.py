# -*- coding: utf-8 -*-
"""
build_lab_page.py — 生成独立新页面 frontend/growth-fit-lab.html（《AI 数学能力发展曲线与拟合实验室》）。
复用 index_v16.html 中 #growth 与 #lab 两段的内部 HTML + 同一份拟合引擎与交互脚本，单文件自包含。
需先运行 build_v16.py。
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
FRONT = os.path.join(BASE, "frontend")


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


growth = json.load(io.open(os.path.join(ROOT, "data", "growth-curve-2026-12-30.json"), encoding="utf-8"))
css = io.open(os.path.join(BASE, "site_v16.css"), encoding="utf-8").read()
v16 = io.open(os.path.join(FRONT, "index_v16.html"), encoding="utf-8").read()
engine_js = io.open(os.path.join(BASE, "growth_engine.js"), encoding="utf-8").read().replace("</", "<\\/")
ui_js = io.open(os.path.join(BASE, "growth_ui_v16.js"), encoding="utf-8").read().replace("</", "<\\/")
site_js = io.open(os.path.join(BASE, "site_ui_v16.js"), encoding="utf-8").read().replace("</", "<\\/")

m_g = re.search(r'<section class="panel" id="growth">(.*?)</section>', v16, flags=re.S)
m_l = re.search(r'<section class="panel" id="lab">(.*?)</section>', v16, flags=re.S)
assert m_g and m_l
g_inner, l_inner = m_g.group(1), m_l.group(1)

page = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI 数学能力发展曲线与拟合实验室 · 2026</title>
<script defer src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<style>
body{font-size:14px;margin:0;background:var(--bg);color:var(--ink)}
.standalone-top{position:sticky;top:0;z-index:40;backdrop-filter:blur(12px);background:rgba(255,255,255,.85);border-bottom:1px solid var(--line)}
[data-theme="dark"] .standalone-top{background:rgba(11,17,32,.88)}
.standalone-top-in{max-width:1260px;margin:0 auto;padding:10px 22px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.standalone-top a{font-size:13px;font-weight:600;color:var(--muted);margin-right:14px;text-decoration:none}
.standalone-top a:hover{color:var(--blue)}
.lab-sec{max-width:1260px;margin:0 auto;padding:18px 22px}
</style>
<style>
__CSS__
</style>
</head>
<body>
<div class="standalone-top">
  <div class="standalone-top-in">
    <div>
      <a href="#overview" style="color:var(--ink);font-weight:800">发展曲线与拟合专题</a>
      <a href="#overview">概览曲线</a>
      <a href="#labView">拟合实验室</a>
      <a href="index_v16.html#growth">返回追踪台</a>
    </div>
    <button type="button" class="hero-btn" style="background:var(--card);color:var(--ink);border-color:var(--line)" id="themeToggle">☾ 深色模式</button>
  </div>
</div>

<div class="lab-sec" id="overview">
  <div class="hero-v16">
    <div class="hero-v16-in">
      <div class="hero-badges"><span><i class="live-dot"></i>独立分析专题页</span><span>按天间隔 · 6 种拟合 · 实时重算</span><span>2026-05-01 ~ 2026-12-30</span></div>
      <h1>AI 顶级数学能力：发展曲线与模型拟合</h1>
      <div class="sub">把分散的顶级数学宣称、独立核验与撤回事件，投影到统一的天数时间轴上；用 6 种发展模型刻画其增长形态、拐点与不确定性。</div>
    </div>
  </div>
  <div id="growth">
__G_INNER__
  </div>
</div>

<div class="lab-sec" id="labView">
  <div class="card" style="background:linear-gradient(135deg,#1e3a8a,#4f46e5);color:#fff;border:none;padding:24px 28px;margin-bottom:18px">
    <h2 style="color:#fff;font-size:21px;margin-bottom:6px">拟合实验室（完整交互工作台）</h2>
    <p style="margin:0;color:#dbeafe;font-size:13.5px">切换目标序列、时间窗口与外推天数，实时比较六种模型的 AIC / BIC / R² 与残差结构。注意：本页的「最优模型」按 AIC（兼顾拟合精度与参数复杂度）评选。</p>
  </div>
  <div id="lab">
__L_INNER__
  </div>
</div>

<script type="application/json" id="growthData">__GDATA__</script>
<script>
__ENGINE__
</script>
<script>
__UI__
</script>
<script>
__SITEJS__
</script>
<button type="button" class="back-top" id="backTop" title="回到顶部">↑</button>
</body>
</html>"""
page = (page.replace("__CSS__", css).replace("__G_INNER__", g_inner).replace("__L_INNER__", l_inner)
        .replace("__GDATA__", js_json(growth)).replace("__ENGINE__", engine_js)
        .replace("__UI__", ui_js).replace("__SITEJS__", site_js))

out = os.path.join(FRONT, "growth-fit-lab.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(page)
print("wrote", out, "bytes", len(page))
