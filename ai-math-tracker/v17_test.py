# -*- coding: utf-8 -*-
"""生成 v17 本地测试页：mock SDK + 自动化探针（含第 11 标签页全公司数学动态筛选测试）。"""
import json, io, os

BASE = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(BASE, "records_raw.json"), encoding="utf-8") as f:
    rows = json.load(f)["results"]
rows_js = json.dumps(rows, ensure_ascii=False)

with io.open(os.path.join(BASE, "frontend", "index_v17.html"), encoding="utf-8") as f:
    html = f.read()

mock = """<script>
window.__ERRS__ = [];
window.addEventListener('error', function(e){ window.__ERRS__.push(String(e.message)); });
(function(){
  var ROWS = __ROWS__;
  var SCHEMA = {"properties":[
    {"name":"公司","type":"select","config":{"options":[{"id":"openai","text":"OpenAI"},{"id":"anthropic","text":"Anthropic"}]}},
    {"name":"地区","type":"select","config":{"options":[{"id":"foreign","text":"国外"},{"id":"china","text":"国内"}]}},
    {"name":"问题类别","type":"select","config":{"options":[{"id":"millennium","text":"千禧年大奖"}]}},
    {"name":"宣称类型","type":"select","config":{"options":[{"id":"proof","text":"宣称证明"}]}},
    {"name":"验证状态","type":"select","config":{"options":[{"id":"claim","text":"官方宣称"}]}}
  ]};
  window.__SMART_PAGE__ = { database: {
    getSchema: function(){ return Promise.resolve(SCHEMA); },
    query: function(){ return Promise.resolve({results: ROWS, hasMore:false, nextCursor:null}); },
    addRecord: function(args){ return Promise.resolve({id:'mock'}); }
  }};
})();
</script>""".replace("__ROWS__", rows_js)

probe = """<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var out = {errs: window.__ERRS__.slice(), checks: {}};
    try {
      var tabs = document.querySelectorAll('.tab');
      out.checks.tabCount = tabs.length;
      var visited = [];
      tabs.forEach(function(t){
        t.click();
        var k = t.getAttribute('data-tab');
        var p = document.getElementById(k);
        visited.push(k + ':' + (p && p.classList.contains('active') ? 'ok' : 'FAIL'));
      });
      out.checks.visited = visited.join(',');
      out.checks.llmnewsInWrap = document.getElementById('llmnews').parentElement.classList.contains('wrap');
      out.checks.llmnewsInWrapForAll = Array.from(document.querySelectorAll('.wrap > section.panel')).length;

      document.querySelector('.tab[data-tab="llmnews"]').click();
      out.checks.defaultCards = document.querySelectorAll('#lnCards .ln-card').length;
      out.checks.companyRows = document.querySelectorAll('#lnCompanyBody tr').length;
      out.checks.kpiText = document.getElementById('lnKpis').textContent.slice(0, 40);
      out.checks.t4ChartOk = !!(document.getElementById('lnT4Chart') && document.getElementById('lnT4Chart')._chart);

      // 公司筛选 DeepSeek
      var cs = document.getElementById('lnCompany');
      cs.value = 'DeepSeek';
      cs.dispatchEvent(new Event('change'));
      out.checks.dsCards = document.querySelectorAll('#lnCards .ln-card').length;
      out.checks.dsCountText = document.getElementById('lnCount').textContent;

      // 重置后分类筛选竞赛成绩
      document.getElementById('lnReset').click();
      var cat = document.getElementById('lnCat');
      cat.value = '竞赛成绩（口径剔除）';
      cat.dispatchEvent(new Event('change'));
      out.checks.compCards = document.querySelectorAll('#lnCards .ln-card').length;

      // 表格视图
      document.getElementById('lnViewTable').click();
      out.checks.tableRows = document.querySelectorAll('#lnTableBody tr').length;
      document.getElementById('lnViewCards').click();

      // 关键词搜索 Leanstral
      document.getElementById('lnReset').click();
      var s = document.getElementById('lnSearch');
      s.value = 'Leanstral';
      s.dispatchEvent(new Event('input'));
      out.checks.leanstralHits = document.querySelectorAll('#lnCards .ln-card').length;

      // 矩阵按钮点击筛选 MiniMax
      document.getElementById('lnReset').click();
      document.querySelector('.tab[data-tab="score"]').click();
      out.checks.scoreHasNotes = document.getElementById('score').textContent.indexOf('全公司数学动态') !== -1;
      out.checks.scoreUnchanged = document.getElementById('score').textContent.indexOf('23.2') !== -1;
    } catch (e) {
      out.fatal = String(e && e.stack || e);
    }
    var pre = document.createElement('pre');
    pre.id = 'probeResult';
    pre.style.display = 'none';
    pre.textContent = JSON.stringify(out);
    document.body.appendChild(pre);
  }, 1200);
});
</script>"""

html = html.replace("<head>", "<head>\n" + mock, 1)
html = html.replace(
    '<script defer src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
    '<script src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
)
html = html.replace("</body>", probe + "\n</body>", 1)

out = os.path.join(BASE, "frontend", "v17_test.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
