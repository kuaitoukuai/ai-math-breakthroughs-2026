# -*- coding: utf-8 -*-
"""
build_v20.py — 序号列与表格防遮挡前端调整（v19 → v20，版本标记 v2.13.2）：
  - 「全部记录」「顶级问题库」「未解问题分级」增加序号列（全部记录同时补出备注列）
  - 取消全站表格 th 的 position:sticky（修掉表头吸顶盖住行/被导航栏遮挡的问题）与卡片 overflow 裁切
  - 默认自适应全览（table-layout:fixed + 百分比列宽 + 换行），右侧列不再被挤出屏幕；提供「自适应全览 / 宽表横滚」切换
  - 消息来源卡片加序号徽标
输入：frontend/index_v19.html + layout_fix_v20.css + layout_fix_v20.js
输出：frontend/index_v20.html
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


html = io.open(os.path.join(FRONT, "index_v19.html"), encoding="utf-8").read()
news = load("data/news-sources-43.json")
claims = load("data/top-claims-86.json")
score = load("data/scorecard-2026-12-23.json")

# 刷新内嵌 JSON（保持最新）
for sid, obj in (("claimsData", claims), ("scorecardData", score), ("newsData", news)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

reps = [
    # ---- 1. 全部记录：表头加序号与备注，共 10 列；外层用 .table-scroll 容器 ----
    ('<div class="card" style="overflow-x:auto">\n      <div id="listState" class="loading">正在加载数据…</div>\n      <table id="dataTable" style="display:none">\n        <thead><tr>\n          <th data-sort="日期">日期 ↓</th><th data-sort="公司">公司</th><th data-sort="地区">地区</th>\n          <th data-sort="问题名称">问题 / 猜想</th><th data-sort="问题类别">类别</th><th data-sort="宣称类型">类型</th>\n          <th data-sort="验证状态">验证状态</th><th>来源</th>\n        </tr></thead>\n        <tbody id="tbody"></tbody>\n      </table>',
     '<div class="card">\n      <div id="listState" class="loading">正在加载数据…</div>\n      <div class="table-scroll"><table id="dataTable" style="display:none">\n        <thead><tr>\n          <th class="seq-th" style="text-align:center">序号</th><th data-sort="日期">日期 ↓</th><th data-sort="公司">公司</th><th data-sort="地区">地区</th>\n          <th data-sort="问题名称">问题 / 猜想</th><th data-sort="问题类别">类别</th><th data-sort="宣称类型">类型</th>\n          <th data-sort="验证状态">验证状态</th><th>备注 / 说明</th><th>来源</th>\n        </tr></thead>\n        <tbody id="tbody"></tbody>\n      </table></div>'),
    ('if(!rows.length){tb.innerHTML=\'<tr><td colspan="8" class="empty">无匹配记录</td></tr>\';return;}',
     'if(!rows.length){tb.innerHTML=\'<tr><td colspan="10" class="empty">无匹配记录</td></tr>\';return;}'),
    ('    rows.forEach(function(r){\n      var tr=document.createElement(\'tr\');\n      var years=val(r,\'悬置年限\');',
     '    rows.forEach(function(r, ri){\n      var tr=document.createElement(\'tr\');\n      tr.appendChild(el(\'td\',\'seq-cell\',String(ri+1)));\n      var years=val(r,\'悬置年限\');'),
    ('      var src=val(r,\'来源链接\'); var tdSrc=el(\'td\');',
     '      var tdNote=el(\'td\'); tdNote.textContent=val(r,\'备注\')||\'—\'; tr.appendChild(tdNote);\n      var src=val(r,\'来源链接\'); var tdSrc=el(\'td\');'),

    # ---- 2. 顶级问题库：加主库序号列（#1–#86），共 10 列 ----
    ('    <div class="card" style="overflow-x:auto">\n      <table id="claimsTable">\n        <thead><tr>\n          <th>月份</th>',
     '    <div class="card">\n      <div class="table-scroll"><table id="claimsTable">\n        <thead><tr>\n          <th class="seq-th" style="text-align:center" title="主库原编号（#1–#86）">序号</th><th>月份</th>'),
    ('        <tbody id="claimsBody"></tbody>\n      </table>\n    </div>',
     '        <tbody id="claimsBody"></tbody>\n      </table></div>\n    </div>'),
    ('td0.colSpan=9;', 'td0.colSpan=10;'),
    ('    rows.forEach(function(r){\n      var tr=el(\'tr\');\n      tr.appendChild(el(\'td\',null,r[\'月份\']));',
     '    rows.forEach(function(r){\n      var tr=el(\'tr\');\n      tr.appendChild(el(\'td\',\'seq-cell\',String(r[\'序号\'])));\n      tr.appendChild(el(\'td\',null,r[\'月份\']));'),

    # ---- 3. 未解问题分级：加显示序号列，共 11 列（保留原编号如 L1-01）----
    ('    <div class="card" style="overflow-x:auto">\n      <table id="unsolvedTable">\n        <thead><tr>\n          <th>等级</th>',
     '    <div class="card">\n      <div class="table-scroll"><table id="unsolvedTable">\n        <thead><tr>\n          <th class="seq-th" style="text-align:center">序号</th><th>等级</th>'),
    ('        <tbody id="unsolvedBody"></tbody>\n      </table>\n    </div>',
     '        <tbody id="unsolvedBody"></tbody>\n      </table></div>\n    </div>'),
    ('td0.colSpan=10; tr0.appendChild(td0); body.appendChild(tr0); return;\n    }\n    rows.forEach(function(r){\n      var tr=el(\'tr\');\n      var tdL=',
     'td0.colSpan=11; tr0.appendChild(td0); body.appendChild(tr0); return;\n    }\n    rows.forEach(function(r, ri){\n      var tr=el(\'tr\');\n      tr.appendChild(el(\'td\',\'seq-cell\',String(ri+1)));\n      var tdL='),

    # ---- 4. 能力榜主表包裹 table-scroll 以便切换 ----
    ('<table id="scoreTable">', '<div class="table-scroll"><table id="scoreTable">'),
    ('        <tbody id="scoreBody"></tbody>\n      </table>', '        <tbody id="scoreBody"></tbody>\n      </table></div>'),

    # ---- 5. 版本徽标 ----
    ('<span>v2.13.1 · 网站 v19</span>', '<span>v2.13.2 · 网站 v20</span>'),
    ('AI 数学进展追踪台 · v2.13.1（前端 v19）', 'AI 数学进展追踪台 · v2.13.2（前端 v20）'),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:70]
    html = html.replace(old, new, 1)

css = io.open(os.path.join(BASE, "layout_fix_v20.css"), encoding="utf-8").read()
js = io.open(os.path.join(BASE, "layout_fix_v20.js"), encoding="utf-8").read().replace("</", "<\\/")

html = html.replace("</head>", '<style id="v20LayoutCss">\n' + css + '\n</style>\n</head>', 1)
assert html.count("</body>") == 1
html = html.replace("</body>", "<script>\n" + js + "\n</script>\n</body>", 1)

out = os.path.join(FRONT, "index_v20.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
