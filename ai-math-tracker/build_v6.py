# -*- coding: utf-8 -*-
"""
build_v6.py — 在 v5 前端（7 标签）基础上：
  1) 顶级问题库 46 → 53 条（替换 claimsData，更新文案）
  2) 新增第 8 个标签页「能力榜」（计分卡：主榜 + 方法 + 证据卡 + 研究级副榜）
输入：frontend/index_v5.html、data/top-claims-53.json、data/scorecard-2026-12-21.json
输出：frontend/index_v6.html
用法：python build_v6.py
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def load(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


import glob as _glob
_c = sorted(_glob.glob(os.path.join(ROOT, "data", "top-claims-*.json")))[-1]
_s = sorted(_glob.glob(os.path.join(ROOT, "data", "scorecard-*.json")))[-1]
claims = json.load(io.open(_c, encoding="utf-8"))
score = json.load(io.open(_s, encoding="utf-8"))
assert len(claims) >= 53 and len(score["companies"]) == 4 and len(score["events"]) >= 20

html = io.open(os.path.join(BASE, "frontend", "index_v5.html"), encoding="utf-8").read()


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# ---------- 1. 替换 claimsData ----------
new_claims = '<script type="application/json" id="claimsData">' + js_json(claims) + "</script>"
html2, n = re.subn(r'<script type="application/json" id="claimsData">.*?</script>', lambda m: new_claims, html, count=1, flags=re.S)
assert n == 1
html = html2

# ---------- 2. 文案更新 ----------
old_sub = "顶级问题库 46 条 / 未解问题分级 62 条 / 消息来源 20 条 · 数据截止 2026-12-21"
new_sub = "顶级问题库 53 条 / 未解问题分级 62 条 / 消息来源 20 条 / 能力榜 · 数据截止 2026-12-21"
assert old_sub in html
html = html.replace(old_sub, new_sub)

old_h2 = '<h2>顶级数学问题 · 宣称事件库 <span class="pill">46 条 · 2024-01 ~ 2026-12</span></h2>'
new_h2 = '<h2>顶级数学问题 · 宣称事件库 <span class="pill">53 条 · 2024-01 ~ 2026-12</span></h2>'
assert old_h2 in html
html = html.replace(old_h2, new_h2)

old_p = "本页与 Excel 库《AI顶级数学宣称事件数据库_2026-12-21》逐条一致；每行带「是否计入主口径」原始判定与来源。"
new_p = "本页 53 条 = v2.0 的 46 条 + 12-21 增补 7 条（4D 光滑庞加莱×2、BSD、Rubinstein 核验、Sutherland 41 项核验、FLT 新证法、Clay 声明）；每行带「是否计入主口径」原始判定与来源。"
assert old_p in html
html = html.replace(old_p, new_p)

# ---------- 3. 标签按钮 ----------
old_tab = '<button class="tab" data-tab="sources">消息来源</button>'
new_tab = old_tab + '\n    <button class="tab" data-tab="score">能力榜</button>'
assert old_tab in html
html = html.replace(old_tab, new_tab, 1)

# ---------- 4. 能力榜面板 ----------
PANEL = r'''
  <!-- 能力榜 -->
  <section class="panel" id="score">
    <div class="card v5-intro">
      <h2>AI 公司顶级数学能力计分卡 <span class="pill">2026-12-21 · 编辑部侧写</span></h2>
      <p><b>为什么用顶级数学问题当尺子</b>：今天的 AI 在几乎所有「有标准答案」的考试里都接近满分，常人已无从判断谁更强——就像让一个二本学生评价清华和哈佛。但「公开未证明的顶级数学问题」是人类智识的公共标尺：没有参考答案、悬置几十年；每多走一步都要被数学界和机器（Lean 内核）同时检验。看一家 AI 公司在这些题上<b>敢碰什么、走到哪一步、被谁核验、有没有被推翻</b>，就能从侧面看出它的真实能力。</p>
      <p><b>声明</b>：这是依据公开报道做的<b>能力侧写</b>，不是权威排名。权重是主观选择，<b>硬事实（日期/事件/验证状态）与判断（权重/分数）分开标注</b>；「宣称」≠「成立」，「Lean 通过」≠「人类理解」，「独立核验」≠「同行评审」。</p>
    </div>

    <div class="card" style="overflow-x:auto">
      <h2>主榜 · 顶级数学攻坚指数 <span class="pill">千禧年 / 世纪级名题</span></h2>
      <table id="scoreTable">
        <thead><tr>
          <th>排名</th><th>公司 / 机构</th><th>地区</th><th>主榜得分</th><th>指数</th><th>千禧年级</th><th>世纪级</th><th>被否定</th><th>平均验证</th><th>流程</th><th>一句话点评</th>
        </tr></thead>
        <tbody id="scoreBody"></tbody>
      </table>
      <div class="footnote">主榜只统计 M（千禧年 7 题）与 H（世纪级名题）两级；研究级开放问题（Erdős/OEIS 等）另列副榜，避免批量刷分。指数以榜首为 100。「被否定」列含被驳回、撤回、降级。</div>
    </div>

    <div class="grid2" style="margin-top:16px">
      <div class="card">
        <h2>计分方法（透明可改）</h2>
        <p class="v6-p">单个结果得分 = <b>问题权重 W</b> × <b>验证系数 V</b>；被撤回/被驳回再扣 <b>0.3W</b>。</p>
        <table class="v6-rule">
          <thead><tr><th>问题等级</th><th>权重 W</th><th>验证等级</th><th>系数 V</th></tr></thead>
          <tbody>
            <tr><td>千禧年难题（Clay 七题）</td><td>5</td><td>T4 同行评审 / 广泛认可</td><td>1.00</td></tr>
            <tr><td>世纪级名题（悬置 ≥30 年 / 菲尔兹奖级猜想）</td><td>3</td><td>T3 独立专家核验</td><td>0.80</td></tr>
            <tr><td>研究级开放问题（Erdős / OEIS 等）</td><td>1（仅副榜）</td><td>T2.5 形式化 + 独立编译/初检（有争议）</td><td>0.65</td></tr>
            <tr><td>已证定理形式化 / 基准题</td><td>0（不计分）</td><td>T2 形式化 / 开源可复检</td><td>0.50</td></tr>
            <tr><td>—</td><td>—</td><td>T1 仅官方宣称</td><td>0.25</td></tr>
            <tr><td>—</td><td>—</td><td>T0 被否定 / 撤回</td><td>0（另扣分）</td></tr>
          </tbody>
        </table>
      </div>
      <div class="card">
        <h2>怎么读这张榜</h2>
        <ul class="v5-list">
          <li><b>看「验证等级」而不是「宣称数量」</b>：喊了 10 道题全是 T1，不如一道走到 T3。</li>
          <li><b>看扣分</b>：撤回、被驳、降级都会掉分——公开宣称有声誉成本，但批量发布风险更高。</li>
          <li><b>看流程</b>：同行评审？接受独立核验？开源可复检？还是只发 GitHub 绕过审稿？</li>
          <li><b>两条路线</b>：OpenAI / Anthropic 主攻千禧年与世纪级题；DeepMind 不碰千禧年，把 Erdős/OEIS 清扫做到 Science 同行评审——不是谁对谁错，是两种能力观。</li>
        </ul>
      </div>
    </div>

    <h3 class="v5-h">公司证据卡（主榜）</h3>
    <div id="scoreCards"></div>

    <h3 class="v5-h">主榜之外：研究级赛道产出（副榜，不并入主榜得分）</h3>
    <div class="card" style="overflow-x:auto">
      <table id="rBoardTable">
        <thead><tr><th>#</th><th>主体</th><th>地区</th><th>开放问题数</th><th>最高验证</th><th>说明 / 来源</th></tr></thead>
        <tbody id="rBoardBody"></tbody>
      </table>
      <div class="footnote">副榜衡量的是「可验证产出规模」，不是「顶级问题攻坚」：Erdős 清扫、OEIS 猜想、自建题库的题量可以很大。</div>
    </div>

    <div class="card v6-others-card">
      <h2>其余主体的位置</h2>
      <ul class="v5-list" id="othersList"></ul>
    </div>

    <div class="footnote" id="scoreCaveat"></div>
  </section>
'''

anchor = "\n<script>\n(function(){\n  var smart = window.__SMART_PAGE__;"
assert anchor in html
html = html.replace(anchor, PANEL + anchor, 1)

# ---------- 5. CSS ----------
CSS6 = r'''
<style>
  /* ===== v6：能力榜 ===== */
  .v6-p{font-size:13px;color:#374151;margin:4px 0 10px}
  .v6-rule td,.v6-rule th{font-size:12px;padding:7px 8px}
  .v6-rule th{cursor:default}
  #scoreTable td,#scoreTable th{font-size:12.5px}
  #scoreTable td.v6-verdict{min-width:240px;max-width:340px;color:#374151}
  .sc-card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 18px 10px;box-shadow:var(--shadow);margin-bottom:16px}
  .sc-head{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:6px}
  .sc-rank{font-size:20px;font-weight:800;color:var(--blue)}
  .sc-name{font-size:18px;font-weight:700}
  .sc-score{margin-left:auto;font-size:22px;font-weight:800}
  .sc-score small{font-size:12px;font-weight:500;color:var(--muted);margin-left:6px}
  .sc-verdict{font-size:14px;color:#111827;margin:4px 0 8px}
  .sc-meta{font-size:12px;color:var(--muted);margin-bottom:4px}
  .sc-process{font-size:12.5px;color:#374151;background:#f9fafb;border-left:3px solid var(--line);padding:8px 12px;border-radius:6px;margin-bottom:12px}
  .sc-ev td,.sc-ev th{font-size:12px;padding:7px 6px}
  .sc-ev th{cursor:default}
  .sc-ev td.v6-ev-note{min-width:260px;max-width:380px;color:#4b5563}
  .sc-ev td.v6-ev-prob{min-width:150px;max-width:220px;font-weight:600}
  .sc-ev td.v6-ev-src{min-width:120px;max-width:200px;font-size:11px;word-break:break-all}
  .sc-ev td.v6-ev-pts{white-space:nowrap;font-weight:600}
  .tag.t4{background:#dcfce7;color:#15803d}.tag.t3{background:#dbeafe;color:#1d4ed8}
  .tag.t25{background:#ccfbf1;color:#0f766e}.tag.t2{background:#ede9fe;color:#6d28d9}
  .tag.t1{background:#fef3c7;color:#b45309}.tag.t0{background:#fee2e2;color:#b91c1c}
  .tag.mcls{background:#fee2e2;color:#b91c1c}.tag.hcls{background:#fef3c7;color:#b45309}
  .tag.rcls{background:#e0e7ff;color:#4338ca}.tag.fcls{background:#f3f4f6;color:#6b7280}
  .v6-others-card{margin-top:16px}
</style>
'''
html = html.replace("</head>", CSS6 + "</head>", 1)

# ---------- 6. 数据 + 渲染脚本 ----------
DATA6 = '<script type="application/json" id="scorecardData">' + js_json(score) + "</script>\n"

JS6 = r'''
<script>
(function(){
  function byId(id){return document.getElementById(id);}
  function el(tag,cls,text){var n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=String(text);return n;}
  function tag(cls,text){return el('span','tag '+cls,text);}
  var SC; try{SC=JSON.parse(byId('scorecardData').textContent);}catch(e){return;}
  if(!SC) return;
  function tierCls(t){return t==='T4'?'t4':t==='T3'?'t3':t==='T2.5'?'t25':t==='T2'?'t2':t==='T1'?'t1':'t0';}
  function clsCls(c){return c==='M'?'mcls':c==='H'?'hcls':c==='R'?'rcls':'fcls';}
  var CLC={M:'M 千禧年',H:'H 世纪级',R:'R 研究级',F:'F 不计分'};

  function renderScoreTable(){
    var body=byId('scoreBody'); if(!body) return;
    body.textContent='';
    SC.companies.forEach(function(c){
      var tr=el('tr');
      tr.appendChild(el('td',null,'#'+c.rank));
      var nm=el('td'); nm.appendChild(el('strong',null,c.name)); nm.appendChild(el('span','v5-sub',c.type)); tr.appendChild(nm);
      var rg=el('td'); rg.appendChild(tag(c.region==='国内'?'cn':'foreign',c.region)); tr.appendChild(rg);
      tr.appendChild(el('td','v5-num',String(c.score)));
      tr.appendChild(el('td','v5-num',String(c.index)));
      tr.appendChild(el('td','v5-num',String(c.m_count)));
      tr.appendChild(el('td','v5-num',String(c.h_count)));
      var rf=el('td','v5-num');
      if(c.refuted_count){rf.appendChild(el('span','v5-neg',String(c.refuted_count)));}else{rf.textContent='0';}
      tr.appendChild(rf);
      tr.appendChild(el('td','v5-num',String(c.avg_v)));
      var pr=el('td'); pr.appendChild(tag('gray',c.process)); tr.appendChild(pr);
      tr.appendChild(el('td','v6-verdict',c.verdict));
      body.appendChild(tr);
    });
  }

  function renderScoreCards(){
    var box=byId('scoreCards'); if(!box) return;
    box.textContent='';
    SC.companies.forEach(function(c){
      var card=el('div','sc-card');
      var head=el('div','sc-head');
      head.appendChild(el('span','sc-rank','#'+c.rank));
      head.appendChild(el('span','sc-name',c.name));
      head.appendChild(tag(c.region==='国内'?'cn':'foreign',c.region));
      head.appendChild(tag('gray',c.type));
      var sc=el('span','sc-score',String(c.score)); sc.appendChild(el('small',null,'指数 '+c.index)); head.appendChild(sc);
      card.appendChild(head);
      card.appendChild(el('div','sc-verdict',c.verdict));
      card.appendChild(el('div','sc-meta','千禧年级 '+c.m_count+' · 世纪级 '+c.h_count+' · 被否定 '+c.refuted_count+' · 扣分 '+c.penalty+' · 平均验证 V '+c.avg_v+' · 流程可信度 '+c.process));
      card.appendChild(el('div','sc-process',c.process_note));
      var wrap=el('div'); wrap.style.overflowX='auto';
      var tb=el('table','sc-ev');
      var thead=el('thead'); var htr=el('tr');
      ['日期','等级','验证','问题','得分','依据 / 来源'].forEach(function(t){htr.appendChild(el('th',null,t));});
      thead.appendChild(htr); tb.appendChild(thead);
      var tbody=el('tbody');
      c.evidence.forEach(function(e){
        var tr=el('tr');
        tr.appendChild(el('td',null,e.date));
        var tdC=el('td'); tdC.appendChild(tag(clsCls(e.cls),CLC[e.cls])); tr.appendChild(tdC);
        var tdT=el('td'); tdT.appendChild(tag(tierCls(e.tier),e.tier)); tr.appendChild(tdT);
        tr.appendChild(el('td','v6-ev-prob',e.problem));
        var tdP=el('td','v6-ev-pts');
        if(e.tier==='T0'){ tdP.appendChild(el('span','v5-neg','0'+(e.penalty?' · −'+e.penalty:''))); } else { tdP.textContent=String(e.points); }
        tr.appendChild(tdP);
        var tdN=el('td','v6-ev-note'); tdN.appendChild(document.createTextNode(e.note));
        if(e.source){ tdN.appendChild(el('span','v5-sub','来源：'+e.source)); }
        tr.appendChild(tdN);
        tbody.appendChild(tr);
      });
      tb.appendChild(tbody); wrap.appendChild(tb); card.appendChild(wrap);
      box.appendChild(card);
    });
  }

  function renderRBoard(){
    var body=byId('rBoardBody'); if(!body) return;
    body.textContent='';
    SC.r_board.forEach(function(r,i){
      var tr=el('tr');
      tr.appendChild(el('td',null,String(i+1)));
      tr.appendChild(el('td',null,r.name));
      var rg=el('td'); rg.appendChild(tag(r.region==='国内'?'cn':'foreign',r.region)); tr.appendChild(rg);
      tr.appendChild(el('td','v5-num',String(r.count)));
      var t=el('td'); t.appendChild(tag(tierCls(r.tier),r.tier)); tr.appendChild(t);
      var td=el('td','v6-ev-note'); td.appendChild(document.createTextNode(r.note));
      if(r.source) td.appendChild(el('span','v5-sub','来源：'+r.source));
      tr.appendChild(td);
      body.appendChild(tr);
    });
  }

  function renderOthers(){
    var box=byId('othersList'); if(!box) return;
    box.textContent='';
    (SC.others||[]).forEach(function(o){
      var li=el('li');
      li.appendChild(el('strong',null,o.name+'：'));
      li.appendChild(document.createTextNode(o.note));
      box.appendChild(li);
    });
    var cav=byId('scoreCaveat');
    if(cav && SC.meta && SC.meta.rubric){ cav.textContent='口径与局限：'+SC.meta.rubric.caveat; }
  }

  renderScoreTable();
  renderScoreCards();
  renderRBoard();
  renderOthers();
})();
</script>
'''

html = html.replace("</body>", DATA6 + JS6 + "\n</body>", 1)

out = os.path.join(BASE, "frontend", "index_v6.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
print("tabs:", re.findall(r'data-tab="([a-z]+)"', html)[:10])
print("claims rows in html:", html.count('"序号":'))
