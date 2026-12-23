# -*- coding: utf-8 -*-
"""
build_v5.py — 把「顶级问题库(46)」「未解问题分级(62)」「消息来源(20)」并入追踪台前端。
输入：frontend/index_merged.html（v4，4 标签）
输出：frontend/index_v5.html（7 标签，含内嵌静态数据）
用法：python build_v5.py
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)

# ---------- 1. 读数据（优先仓库 data/ 导出；缺失时回退到本地素材目录） ----------
def load_json(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)

DATA = os.path.join(ROOT, "data")
import glob
_cands = sorted(glob.glob(os.path.join(DATA, "top-claims-*.json")))
if _cands:
    claims = load_json(os.path.relpath(_cands[-1], ROOT).replace(os.sep, "/"))
    unsolved = load_json("data/unsolved-problems-62.json")
    _n = sorted(glob.glob(os.path.join(DATA, "news-sources-*.json")))[-1]
    news = load_json(os.path.relpath(_n, ROOT).replace(os.sep, "/"))
    src_legend = load_json("data/source-codes.json")
else:
    # 回退：从原始素材解析（需先运行 export_data.py 生成 data/）
    claims = load_json(".sheet-materials/20261221_111500/data.json")
    unsolved = load_json(".sheet-materials/20261221_120000/data.json")
    spec_txt = io.open(os.path.join(ROOT, ".未解数学问题分级库_2026-12-21.ref", "spec.mjs"), encoding="utf-8").read()
    m = re.search(r"const SRC = \{(.*?)\n\};", spec_txt, re.S)
    src_legend = []
    for line in m.group(1).splitlines():
        mm = re.search(r'"([A-Z0-9]+)":"([^"]+)"', line)
        if mm:
            code, val = mm.groups()
            name, url = val.split("|", 1)
            src_legend.append({"code": code, "name": name, "url": url})
    md_txt = io.open(os.path.join(ROOT, "AIHOT数学经济新闻搜索清单_2026-12-21.md"), encoding="utf-8").read()
    parsed_txt = io.open(os.path.join(ROOT, ".aihot-search", "parsed.txt"), encoding="utf-8").read()
    meta_by_page = {}
    for b in parsed_txt.split("---"):
        t = re.search(r"^T: (.+)$", b, re.M)
        d = re.search(r"^D: (\S+ \S+) \| S:\s*(.*?)\s*\| C:\s*(.*?)\s*\| KW:", b, re.M)
        p = re.search(r"^PAGE: (https://\S+)", b, re.M)
        o = re.search(r"^ORIG: (\S*)", b, re.M)
        if t and p:
            meta_by_page[p.group(1)] = {
                "title": t.group(1).strip(),
                "datetime": d.group(1) if d else "",
                "source": d.group(2).strip() if d else "",
                "cat": d.group(3).strip() if d else "",
                "orig": o.group(1).strip() if o else "",
            }
    row_re = re.compile(
        r"^\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(https://aihot\.news/items/[a-z0-9]+)\s*\|\s*(https?://[^|\s]+)\s*\|",
        re.M,
    )
    def parse_news(section, cat):
        out = []
        for mm in row_re.finditer(section):
            date, subject, summary, page, orig = mm.groups()
            meta = meta_by_page.get(page, {})
            out.append({
                "cat": cat,
                "date": date.strip(),
                "subject": "" if subject.strip() in ("—", "-") else subject.strip(),
                "summary": summary.replace("**", "").strip(),
                "title": meta.get("title") or summary.replace("**", "").strip(),
                "source": meta.get("source", ""),
                "page": page,
                "orig": orig.strip(),
            })
        return out
    math_sec = md_txt.split("### 数学类新闻")[1].split("### 经济/金融类新闻")[0]
    econ_sec = md_txt.split("### 经济/金融类新闻")[1].split("### 噪声条目")[0]
    news = parse_news(math_sec, "数学") + parse_news(econ_sec, "经济")

assert len(claims) >= 46 and len(unsolved) == 62 and len(news) >= 20 and len(src_legend) >= 20, (len(claims), len(unsolved), len(news), len(src_legend))
print("claims=%d unsolved=%d news=%d legend=%d" % (len(claims), len(unsolved), len(news), len(src_legend)))

# ---------- 2. 读 v4 前端 ----------
html = io.open(os.path.join(BASE, "frontend", "index_merged.html"), encoding="utf-8").read()

# ---------- 3. 头部小改 ----------
old_sub = "研究级未解问题 · 国内外 AI 公司「宣称证明」与「被否定」持续追踪 · 数据截止 2026-12-20"
new_sub = "研究级未解问题 · 国内外 AI 公司「宣称证明」与「被否定」持续追踪 · 顶级问题库 46 条 / 未解问题分级 62 条 / 消息来源 20 条 · 数据截止 2026-12-21"
assert old_sub in html
html = html.replace(old_sub, new_sub)

# ---------- 4. 标签按钮 ----------
old_tabs = '    <button class="tab" data-tab="special">722 专题</button>'
new_tabs = old_tabs + (
    '\n    <button class="tab" data-tab="claims">顶级问题库</button>'
    '\n    <button class="tab" data-tab="unsolved">未解问题分级</button>'
    '\n    <button class="tab" data-tab="sources">消息来源</button>'
)
assert old_tabs in html
html = html.replace(old_tabs, new_tabs, 1)

# ---------- 5. 新增三个面板 ----------
PANELS = r'''
  <!-- 顶级问题库 -->
  <section class="panel" id="claims">
    <div class="card v5-intro">
      <h2>顶级数学问题 · 宣称事件库 <span class="pill">46 条 · 2024-01 ~ 2026-12</span></h2>
      <p><b>口径</b>：顶级数学问题 = 千禧年大奖难题级、希尔伯特问题级、或悬置数十年的中心猜想；<b>剔除</b>竞赛题、常规 Erdős 清扫、OEIS 猜想、基准测试题。主口径 = 计入「公司宣称 / 被否定」两条线的记录，其余以「旁证 / 批量层 / 社区背景」保留并标注。</p>
      <p>本页与 Excel 库《AI顶级数学宣称事件数据库_2026-12-21》逐条一致；每行带「是否计入主口径」原始判定与来源。</p>
    </div>
    <div class="kpis" id="claimsKpis"></div>
    <div class="toolbar">
      <select id="cYear"><option value="">全部年份</option></select>
      <select id="cRegion"><option value="">全部地区</option></select>
      <select id="cType"><option value="">全部数据类型</option></select>
      <select id="cMain"><option value="">主口径：全部</option><option value="yes">仅主口径</option><option value="no">仅非主口径</option></select>
      <input id="cSearch" type="search" placeholder="搜索主体 / 问题 / 说明…">
      <button class="btn ghost" id="cReset">重置</button>
      <span class="pill" id="cCount">—</span>
    </div>
    <div class="card" style="overflow-x:auto">
      <table id="claimsTable">
        <thead><tr>
          <th>月份</th><th>地区</th><th>主体 / 机构</th><th>公开未证明问题</th><th>宣称数</th><th>状态</th><th>否定 / 撤回</th><th>口径与证据说明</th><th>来源</th>
        </tr></thead>
        <tbody id="claimsBody"></tbody>
      </table>
    </div>
    <div class="footnote">状态标记：S1 已核验 / S2 待核验 / S3 被否定（含争议标注）/ 批量层单列 / 旁证 / 社区事件。「被否定」含明确驳回、撤回、降级；「争议中」指数学界尚无共识。官方宣称 ≠ 学术成立。</div>
  </section>

  <!-- 未解问题分级 -->
  <section class="panel" id="unsolved">
    <div class="card v5-intro">
      <h2>未解数学问题 · 五级难度库 <span class="pill">62 条</span></h2>
      <p>按「为什么还没被解决」分级：<b>L0</b> 原理上不可解（算力再大也无解）· <b>L1</b> 千禧年大奖难题（Clay 七题）· <b>L2</b> 世纪中心猜想（悬置数十年至数百年）· <b>L3</b> Erdős 有奖开放问题（悬赏 $500–$10,000）· <b>L4</b> 算力验证中（有界推进，非证明）。</p>
      <p>点击下方等级卡片可直接筛选；每条含一句话表述、当前状态、最佳进展、计算机可攻性与来源。</p>
    </div>
    <div class="lv-cards" id="lvCards"></div>
    <div class="toolbar">
      <select id="uLevel"><option value="">全部等级</option></select>
      <select id="uField"><option value="">全部领域</option></select>
      <select id="uAttack"><option value="">全部可攻性</option></select>
      <input id="uSearch" type="search" placeholder="搜索问题 / 提出者 / 进展…">
      <button class="btn ghost" id="uReset">重置</button>
      <span class="pill" id="uCount">—</span>
    </div>
    <div class="card" style="overflow-x:auto">
      <table id="unsolvedTable">
        <thead><tr>
          <th>等级</th><th>编号</th><th>问题（中 / 英）</th><th>领域</th><th>提出</th><th>一句话表述</th><th>当前状态 / 最佳进展</th><th>计算机可攻性</th><th>悬赏</th><th>来源</th>
        </tr></thead>
        <tbody id="unsolvedBody"></tbody>
      </table>
    </div>
    <div class="footnote">来源列为代码，悬停可见全名，点击直达原网址；完整代码表见「消息来源」页底部。L4 为算力验证中（有界推进），L0 为已证明不可判定/独立于公理的条目（严格说已被「解决」，按「电脑搜不出来」的定义单列）。</div>
  </section>

  <!-- 消息来源 -->
  <section class="panel" id="sources">
    <div class="card v5-intro">
      <h2>消息来源 · 新闻与出处 <span class="pill">20 条 · 2026-12-14 ~ 12-21</span></h2>
      <p>新闻来自 <b>AIHOT</b>（数字生命卡兹克开源的 AI 资讯引擎）的 MCP / 公开 API，2026-12-21 检索；每条保留 <b>AIHOT 页面</b>与<b>原文</b>两个链接。AIHOT 只覆盖最近 7 天、是中文 AI 行业资讯站，返回内容为外部数据，重要事实请回原文核对。</p>
      <p class="v5-tool">工具入口：<a href="https://github.com/KKKKhazix/AIHOT" target="_blank" rel="noopener">github.com/KKKKhazix/AIHOT</a> · MCP 端点 <code>https://aihot.news/api/mcp</code> · OpenAPI <a href="https://aihot.news/openapi-v1.json" target="_blank" rel="noopener">https://aihot.news/openapi-v1.json</a></p>
    </div>
    <h3 class="v5-h">数学 / 形式化相关（8 条）</h3>
    <div class="news-grid" id="newsMath"></div>
    <h3 class="v5-h">经济 / 金融相关（12 条）</h3>
    <div class="news-grid" id="newsEcon"></div>
    <h3 class="v5-h">数据源与工具</h3>
    <div class="card">
      <ul class="v5-list">
        <li>在线追踪台（公开）：<a href="https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h" target="_blank" rel="noopener">https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h</a></li>
        <li>编辑后台（数据表）：<a href="https://www.workbuddy.cn/space/d/L2F2TGakbvQOueNrrHWz4h" target="_blank" rel="noopener">https://www.workbuddy.cn/space/d/L2F2TGakbvQOueNrrHWz4h</a></li>
        <li>GitHub 仓库（数据导出 + 报告 + 版本记录）：<a href="https://github.com/kuaitoukuai/ai-math-breakthroughs-2026" target="_blank" rel="noopener">https://github.com/kuaitoukuai/ai-math-breakthroughs-2026</a></li>
        <li>调研报告 v2.0：<a href="https://github.com/kuaitoukuai/ai-math-breakthroughs-2026" target="_blank" rel="noopener">AI大模型2026数学突破调研_2026-12-20.md</a>（仓库根目录）</li>
        <li>Excel 库：AI顶级数学宣称事件数据库（46 条）、未解数学问题分级库（62 条）——仓库 <code>output/</code> 目录</li>
        <li>AIHOT 仓库：<a href="https://github.com/KKKKhazix/AIHOT" target="_blank" rel="noopener">https://github.com/KKKKhazix/AIHOT</a> · MCP：<a href="https://aihot.news/api/mcp" target="_blank" rel="noopener">https://aihot.news/api/mcp</a></li>
      </ul>
    </div>
    <details class="card v5-details">
      <summary>未解问题库 · 来源代码表（<span id="legendCount">—</span> 个来源，点击展开）</summary>
      <div style="overflow-x:auto;margin-top:12px">
        <table id="legendTable">
          <thead><tr><th>代码</th><th>来源名称</th><th>网址</th></tr></thead>
          <tbody id="legendBody"></tbody>
        </table>
      </div>
    </details>
    <div class="footnote">访问日期：2026-12-21。新闻清单原始文件：AIHOT数学经济新闻搜索清单_2026-12-21.md（含 31 条去重结果与 11 条噪声说明）。</div>
  </section>
'''

anchor = "\n<script>\n(function(){\n  var smart = window.__SMART_PAGE__;"
assert anchor in html
html = html.replace(anchor, PANELS + anchor, 1)

# ---------- 6. 追加样式 ----------
V5_CSS = r'''
<style>
  /* ===== v5：顶级问题库 / 未解问题分级 / 消息来源 ===== */
  .v5-intro{margin-bottom:16px}
  .v5-intro h2{font-size:16px;margin:0 0 8px}
  .v5-intro p{margin:4px 0;font-size:13px;color:#374151}
  .v5-tool{font-size:12px!important;color:var(--muted)!important;word-break:break-all}
  .v5-h{font-size:15px;margin:22px 0 12px;font-weight:600}
  #claims td,#unsolved td{font-size:12.5px}
  #claims td.v5-q{min-width:200px;max-width:280px;font-weight:500}
  #claims td.v5-note{min-width:260px;max-width:360px;color:#4b5563}
  #unsolved td.v5-q{min-width:170px;max-width:230px;font-weight:600}
  #unsolved td.v5-stmt{min-width:200px;max-width:270px;color:#374151}
  #unsolved td.v5-prog{min-width:240px;max-width:340px}
  .v5-en{display:block;font-weight:400;color:var(--muted);font-size:11px;margin-top:2px}
  .v5-sub{display:block;color:var(--muted);font-size:11px;margin-top:3px}
  .v5-src{min-width:140px;max-width:230px;font-size:11.5px;word-break:break-all}
  .v5-src a{margin-right:2px}
  .v5-num{font-weight:700;text-align:center;white-space:nowrap}
  .v5-num.zero{color:#9ca3af;font-weight:400}
  .v5-neg{color:var(--red);font-weight:700}
  .tag.l0{background:#ede9fe;color:#6d28d9}.tag.l1{background:#fee2e2;color:#b91c1c}
  .tag.l2{background:#fef3c7;color:#b45309}.tag.l3{background:#dcfce7;color:#15803d}
  .tag.l4{background:#dbeafe;color:#1d4ed8}.tag.gray{background:#f3f4f6;color:#6b7280}
  .lv-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:18px}
  .lv-card{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--line);border-radius:10px;padding:14px 16px;cursor:pointer;box-shadow:var(--shadow);transition:box-shadow .15s}
  .lv-card:hover{box-shadow:0 4px 14px rgba(16,24,40,.1)}
  .lv-card.active{outline:2px solid var(--ink);outline-offset:-1px}
  .lv-card .lv-k{font-size:12px;font-weight:800;letter-spacing:.5px}
  .lv-card .lv-n{font-size:26px;font-weight:800;line-height:1.1;margin:4px 0 2px}
  .lv-card .lv-name{font-size:13px;font-weight:600}
  .lv-card .lv-desc{font-size:11px;color:var(--muted);margin-top:2px}
  .lv-card.l0{border-left-color:#7c3aed}.lv-card.l0 .lv-k,.lv-card.l0 .lv-n{color:#7c3aed}
  .lv-card.l1{border-left-color:#dc2626}.lv-card.l1 .lv-k,.lv-card.l1 .lv-n{color:#dc2626}
  .lv-card.l2{border-left-color:#d97706}.lv-card.l2 .lv-k,.lv-card.l2 .lv-n{color:#d97706}
  .lv-card.l3{border-left-color:#16a34a}.lv-card.l3 .lv-k,.lv-card.l3 .lv-n{color:#16a34a}
  .lv-card.l4{border-left-color:#2563eb}.lv-card.l4 .lv-k,.lv-card.l4 .lv-n{color:#2563eb}
  .news-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:12px;margin-bottom:8px}
  .news-card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;box-shadow:var(--shadow);display:flex;flex-direction:column;gap:6px}
  .news-card .nt{font-size:14px;font-weight:600;line-height:1.45}
  .news-card .nt a{color:var(--ink)}
  .news-card .nt a:hover{color:var(--blue)}
  .news-card .nm{font-size:11.5px;color:var(--muted)}
  .news-card .ns{font-size:12.5px;color:#374151;margin:0}
  .news-card .nl{font-size:11.5px;margin-top:auto;display:flex;flex-wrap:wrap;gap:10px;word-break:break-all}
  .v5-list{margin:0;padding-left:18px;font-size:13px}
  .v5-list li{margin-bottom:6px;word-break:break-all}
  .v5-details{margin-top:14px}
  .v5-details summary{cursor:pointer;font-weight:600;font-size:14px}
  @media(max-width:700px){.news-grid{grid-template-columns:1fr}}
</style>
'''
html = html.replace("</head>", V5_CSS + "</head>", 1)

# ---------- 7. 内嵌数据 + 渲染脚本 ----------
def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

DATA_BLOCKS = (
    '<script type="application/json" id="claimsData">' + js_json(claims) + "</script>\n"
    '<script type="application/json" id="unsolvedData">' + js_json(unsolved) + "</script>\n"
    '<script type="application/json" id="newsData">' + js_json(news) + "</script>\n"
    '<script type="application/json" id="srcLegendData">' + js_json(src_legend) + "</script>\n"
)

V5_JS = r'''
<script>
(function(){
  function byId(id){return document.getElementById(id);}
  function el(tag,cls,text){var n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=String(text);return n;}
  function tag(cls,text){return el('span','tag '+cls,text);}
  function loadJson(id){try{return JSON.parse(byId(id).textContent);}catch(e){return [];}}

  var CLAIMS=loadJson('claimsData');
  var UNSOLVED=loadJson('unsolvedData');
  var NEWS=loadJson('newsData');
  var SRCLEGEND=loadJson('srcLegendData');
  var LEG={}; SRCLEGEND.forEach(function(s){LEG[s.code]=s;});

  /* ---------- 来源文本 → 可点击链接（无 innerHTML） ---------- */
  function isDomain(tok){return /^[a-z0-9][a-z0-9.-]*\.[a-z]{2,}(\/\S*)?$/i.test(tok);}
  function sourceNode(text){
    var wrap=el('span');
    String(text||'').split(/[；;]/).forEach(function(part,idx){
      part=part.trim(); if(!part) return;
      if(idx>0) wrap.appendChild(document.createTextNode('；'));
      var sp=part.indexOf(' ');
      var first=sp>0?part.slice(0,sp):part;
      var rest=sp>0?part.slice(sp):'';
      var a=null;
      if(/^https?:\/\//i.test(first)) a=el('a',null,first.replace(/^https?:\/\//i,''));
      else if(isDomain(first)) a=el('a',null,first);
      if(a){
        a.href=/^https?:\/\//i.test(first)?first:('https://'+first);
        a.target='_blank'; a.rel='noopener';
        wrap.appendChild(a);
        if(rest) wrap.appendChild(document.createTextNode(rest));
      } else {
        wrap.appendChild(document.createTextNode(part));
      }
    });
    return wrap;
  }

  /* ---------- 顶级问题库 ---------- */
  function isMain(r){return String(r['是否计入主口径']||'').charAt(0)==='是';}
  function claimStatusCls(s){
    s=String(s||'');
    if(s.indexOf('被否定')>=0) return 'refute';
    if(s.indexOf('已核验')>=0) return 'verify';
    if(s.indexOf('待核验')>=0||s.indexOf('待核实')>=0) return 'dispute';
    if(s.indexOf('批量')>=0) return 'claim';
    if(s.indexOf('旁证')>=0||s.indexOf('社区')>=0) return 'gray';
    return 'claim';
  }
  function typeCls(t){
    if(t==='主口径'||t==='主口径+否定线'||t==='主口径+争议') return 'cn';
    if(t==='否定线') return 'refute';
    if(t==='批量层') return 'claim';
    return 'gray';
  }
  function kpiCard(label,num,hint,cls){
    var d=el('div','kpi'+(cls?' '+cls:''));
    d.appendChild(el('div','label',label));
    d.appendChild(el('div','num',num));
    if(hint) d.appendChild(el('div','hint',hint));
    return d;
  }
  function fillSelect(id,values,keepFirst){
    var sel=byId(id); if(!sel) return;
    values.forEach(function(v){
      var o=document.createElement('option'); o.value=v; o.textContent=v; sel.appendChild(o);
    });
  }
  function renderClaimsKpis(){
    var box=byId('claimsKpis'); if(!box) return;
    box.textContent='';
    var total=CLAIMS.length, main=0, ref=0, foreign=0, months={};
    CLAIMS.forEach(function(r){
      if(isMain(r)) main++;
      ref+=Number(r['否定撤回数(件)'])||0;
      if(r['国内外']==='国外') foreign++;
      months[String(r['月份']).slice(0,7)]=1;
    });
    box.appendChild(kpiCard('收录事件', total, '2024-01 ~ 2026-12 · 去重后', ''));
    box.appendChild(kpiCard('计入主口径', main, '千禧年级 / 希尔伯特级 / 中心悬案', ''));
    box.appendChild(kpiCard('被否定 / 撤回', ref, '件 · 含 Hodge 撤回 3 篇与逐案驳回', 'danger'));
    box.appendChild(kpiCard('国外 / 国内', foreign+' / '+(total-foreign), '海外机构 : 中国机构', ''));
    box.appendChild(kpiCard('覆盖月份', Object.keys(months).length, '有记录的月份数', ''));
  }
  function renderClaims(){
    var body=byId('claimsBody'); if(!body) return;
    body.textContent='';
    var y=byId('cYear').value, rg=byId('cRegion').value, ty=byId('cType').value, mn=byId('cMain').value;
    var q=byId('cSearch').value.trim().toLowerCase();
    var rows=CLAIMS.filter(function(r){
      if(y && String(r['月份']).slice(0,4)!==y) return false;
      if(rg && r['国内外']!==rg) return false;
      if(ty && r['数据类型']!==ty) return false;
      if(mn==='yes' && !isMain(r)) return false;
      if(mn==='no' && isMain(r)) return false;
      if(q){
        var hay=[r['主体/机构'],r['公开未证明问题'],r['口径与证据说明'],r['状态'],r['否定方'],r['来源'],r['是否计入主口径']].join(' ').toLowerCase();
        if(hay.indexOf(q)<0) return false;
      }
      return true;
    });
    byId('cCount').textContent='显示 '+rows.length+' / '+CLAIMS.length+' 条';
    if(!rows.length){
      var tr0=el('tr'); var td0=el('td','empty','没有符合条件的记录'); td0.colSpan=9; tr0.appendChild(td0); body.appendChild(tr0); return;
    }
    rows.forEach(function(r){
      var tr=el('tr');
      tr.appendChild(el('td',null,r['月份']));
      var tdR=el('td'); tdR.appendChild(tag(r['国内外']==='国内'?'cn':'foreign',r['国内外'])); tr.appendChild(tdR);
      tr.appendChild(el('td',null,r['主体/机构']));
      tr.appendChild(el('td','v5-q',r['公开未证明问题']));
      var nClaim=Number(r['宣称数量(题)'])||0;
      tr.appendChild(el('td','v5-num'+(nClaim?'':' zero'),nClaim?String(nClaim):'—'));
      var tdS=el('td');
      tdS.appendChild(tag(claimStatusCls(r['状态']),r['状态']));
      tdS.appendChild(el('span','v5-sub',(isMain(r)?'计入主口径：':'不计入：')+r['是否计入主口径']));
      tr.appendChild(tdS);
      var tdF=el('td');
      var nRef=Number(r['否定撤回数(件)'])||0;
      if(nRef){
        tdF.appendChild(el('span','v5-neg','−'+nRef+' 件'));
        if(r['否定方']) tdF.appendChild(el('span','v5-sub',r['否定方']));
        if(Number(r['宣称到否定间隔(天)'])) tdF.appendChild(el('span','v5-sub','间隔 '+r['宣称到否定间隔(天)']+' 天'));
      } else tdF.appendChild(el('span',null,'—'));
      tr.appendChild(tdF);
      tr.appendChild(el('td','v5-note',r['口径与证据说明']));
      var tdSrc=el('td','v5-src'); tdSrc.appendChild(sourceNode(r['来源'])); tr.appendChild(tdSrc);
      body.appendChild(tr);
    });
  }

  /* ---------- 未解问题分级 ---------- */
  var LV=[
    {k:'L0',name:'原理不可解',desc:'算力再大也无解'},
    {k:'L1',name:'千禧年大奖',desc:'Clay 七题'},
    {k:'L2',name:'世纪中心猜想',desc:'悬置数十年至数百年'},
    {k:'L3',name:'Erdős 有奖开放',desc:'悬赏 $500–$10,000'},
    {k:'L4',name:'算力验证中',desc:'有界推进，非证明'}
  ];
  function lvCls(l){return l==='L0'?'l0':l==='L1'?'l1':l==='L2'?'l2':l==='L3'?'l3':'l4';}
  function uStatusCls(s){
    s=String(s||'');
    if(s.indexOf('不可判定')>=0||s.indexOf('不可解')>=0||s.indexOf('独立')>=0) return 'l0';
    if(s.indexOf('已解决')>=0||s.indexOf('已证明')>=0) return 'verify';
    if(s.indexOf('宣称')>=0) return 'claim';
    if(s.indexOf('争议')>=0) return 'refute';
    if(s.indexOf('部分')>=0) return 'partial';
    if(s.indexOf('推进')>=0||s.indexOf('数值')>=0) return 'dispute';
    return 'dispute';
  }
  function uAtkCls(a){
    a=String(a||'');
    if(a.indexOf('原理上不可解')>=0||a.indexOf('独立于公理')>=0) return 'l0';
    if(a.indexOf('需全新')>=0) return 'refute';
    if(a.indexOf('已解决')>=0) return 'verify';
    if(a.indexOf('宣称')>=0) return 'claim';
    if(a.indexOf('有限验证')>=0||a.indexOf('有界推进')>=0) return 'dispute';
    if(a.indexOf('形式化')>=0) return 'cn';
    return 'gray';
  }
  function legendNode(code){
    var wrap=el('span');
    String(code||'').split(/[\/、;；,，]/).forEach(function(c,i){
      c=c.trim(); if(!c) return;
      if(i>0) wrap.appendChild(document.createTextNode(' · '));
      var s=LEG[c];
      if(s&&/^https?:\/\//i.test(s.url)){
        var a=el('a',null,c); a.href=s.url; a.target='_blank'; a.rel='noopener'; a.title=s.name; wrap.appendChild(a);
      } else wrap.appendChild(document.createTextNode(c));
    });
    return wrap;
  }
  function renderLvCards(){
    var box=byId('lvCards'); if(!box) return;
    box.textContent='';
    var cur=byId('uLevel').value;
    LV.forEach(function(lv){
      var n=0; UNSOLVED.forEach(function(r){if(r['等级']===lv.k)n++;});
      var c=el('div','lv-card '+lvCls(lv.k)+(cur===lv.k?' active':''));
      c.setAttribute('role','button'); c.setAttribute('tabindex','0');
      c.appendChild(el('div','lv-k',lv.k));
      c.appendChild(el('div','lv-n',String(n)));
      c.appendChild(el('div','lv-name',lv.name));
      c.appendChild(el('div','lv-desc',lv.desc));
      function pick(){ var sel=byId('uLevel'); sel.value=(sel.value===lv.k?'':lv.k); renderUnsolved(); }
      c.addEventListener('click',pick);
      c.addEventListener('keydown',function(ev){if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();pick();}});
      box.appendChild(c);
    });
  }
  function renderUnsolved(){
    var body=byId('unsolvedBody'); if(!body) return;
    body.textContent='';
    var lv=byId('uLevel').value, fd=byId('uField').value, at=byId('uAttack').value;
    var q=byId('uSearch').value.trim().toLowerCase();
    var rows=UNSOLVED.filter(function(r){
      if(lv && r['等级']!==lv) return false;
      if(fd && r['领域']!==fd) return false;
      if(at && r['计算机可攻性']!==at) return false;
      if(q){
        var hay=[r['编号'],r['问题名称'],r['英文名'],r['领域'],r['提出者'],r['一句话表述'],r['当前状态'],r['最佳进展与难点'],r['计算机可攻性'],r['悬赏'],r['AI介入情况']].join(' ').toLowerCase();
        if(hay.indexOf(q)<0) return false;
      }
      return true;
    });
    byId('uCount').textContent='显示 '+rows.length+' / '+UNSOLVED.length+' 条';
    renderLvCards();
    if(!rows.length){
      var tr0=el('tr'); var td0=el('td','empty','没有符合条件的问题'); td0.colSpan=10; tr0.appendChild(td0); body.appendChild(tr0); return;
    }
    rows.forEach(function(r){
      var tr=el('tr');
      var tdL=el('td'); tdL.appendChild(tag(lvCls(r['等级']),r['等级'])); tr.appendChild(tdL);
      tr.appendChild(el('td',null,r['编号']));
      var qd=el('td','v5-q'); qd.appendChild(document.createTextNode(r['问题名称'])); qd.appendChild(el('span','v5-en',r['英文名'])); tr.appendChild(qd);
      tr.appendChild(el('td',null,r['领域']));
      var yr=el('td'); yr.appendChild(document.createTextNode(r['提出年份'])); if(r['提出者']) yr.appendChild(el('span','v5-sub',r['提出者'])); tr.appendChild(yr);
      tr.appendChild(el('td','v5-stmt',r['一句话表述']));
      var st=el('td','v5-prog'); st.appendChild(tag(uStatusCls(r['当前状态']),r['当前状态'])); st.appendChild(el('span','v5-sub',r['最佳进展与难点'])); tr.appendChild(st);
      var ad=el('td'); ad.appendChild(tag(uAtkCls(r['计算机可攻性']),r['计算机可攻性'])); tr.appendChild(ad);
      tr.appendChild(el('td',null,r['悬赏']));
      var sc=el('td','v5-src'); sc.appendChild(legendNode(r['来源代码'])); tr.appendChild(sc);
      body.appendChild(tr);
    });
  }

  /* ---------- 消息来源 ---------- */
  function newsCard(n){
    var c=el('div','news-card');
    var t=el('div','nt');
    var a=el('a',null,n.title); a.href=n.page; a.target='_blank'; a.rel='noopener'; t.appendChild(a); c.appendChild(t);
    var meta=[n.date,n.subject,n.source].filter(Boolean).join(' · ');
    c.appendChild(el('div','nm',meta));
    if(n.summary) c.appendChild(el('p','ns',n.summary));
    var links=el('div','nl');
    var l1=el('a',null,'AIHOT 页面 ↗'); l1.href=n.page; l1.target='_blank'; l1.rel='noopener'; links.appendChild(l1);
    if(n.orig){var l2=el('a',null,'原文 ↗'); l2.href=n.orig; l2.target='_blank'; l2.rel='noopener'; links.appendChild(l2);}
    c.appendChild(links);
    return c;
  }
  function renderNews(){
    var m=byId('newsMath'), e=byId('newsEcon'); if(!m||!e) return;
    m.textContent=''; e.textContent='';
    NEWS.forEach(function(n){ (n.cat==='数学'?m:e).appendChild(newsCard(n)); });
  }
  function renderLegend(){
    var body=byId('legendBody'); if(!body) return;
    body.textContent='';
    byId('legendCount').textContent=String(SRCLEGEND.length);
    SRCLEGEND.forEach(function(s){
      var tr=el('tr');
      tr.appendChild(el('td',null,s.code));
      tr.appendChild(el('td',null,s.name));
      var td=el('td','v5-src');
      if(/^https?:\/\//i.test(s.url)){
        var a=el('a',null,s.url); a.href=s.url; a.target='_blank'; a.rel='noopener'; td.appendChild(a);
      } else td.appendChild(document.createTextNode(s.url));
      tr.appendChild(td);
      body.appendChild(tr);
    });
  }

  /* ---------- 初始化 ---------- */
  function initClaims(){
    var years={}; CLAIMS.forEach(function(r){years[String(r['月份']).slice(0,4)]=1;});
    fillSelect('cYear',Object.keys(years).sort());
    fillSelect('cRegion',['国外','国内']);
    var types={}; CLAIMS.forEach(function(r){types[r['数据类型']]=1;});
    fillSelect('cType',Object.keys(types));
    ['cYear','cRegion','cType','cMain'].forEach(function(id){byId(id).addEventListener('change',renderClaims);});
    byId('cSearch').addEventListener('input',renderClaims);
    byId('cReset').addEventListener('click',function(){
      ['cYear','cRegion','cType','cMain'].forEach(function(id){byId(id).value='';});
      byId('cSearch').value=''; renderClaims();
    });
    renderClaimsKpis(); renderClaims();
  }
  function initUnsolved(){
    fillSelect('uLevel',['L0','L1','L2','L3','L4']);
    var fields={}; UNSOLVED.forEach(function(r){fields[r['领域']]=1;});
    fillSelect('uField',Object.keys(fields).sort());
    var atks={}; UNSOLVED.forEach(function(r){atks[r['计算机可攻性']]=1;});
    fillSelect('uAttack',Object.keys(atks));
    ['uLevel','uField','uAttack'].forEach(function(id){byId(id).addEventListener('change',renderUnsolved);});
    byId('uSearch').addEventListener('input',renderUnsolved);
    byId('uReset').addEventListener('click',function(){
      ['uLevel','uField','uAttack'].forEach(function(id){byId(id).value='';});
      byId('uSearch').value=''; renderUnsolved();
    });
    renderLvCards(); renderUnsolved();
  }
  initClaims();
  initUnsolved();
  renderNews();
  renderLegend();
})();
</script>
'''

html = html.replace("</body>", DATA_BLOCKS + V5_JS + "\n</body>", 1)

out = os.path.join(BASE, "frontend", "index_v5.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
print("tabs:", re.findall(r'data-tab="([a-z]+)"', html))
