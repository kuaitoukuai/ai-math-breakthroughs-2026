# -*- coding: utf-8 -*-
"""生成 v18 本地测试页：mock SDK + 自动化探针（验证第 12 标签页解题数预测各项逻辑）。"""
import json, io, os

BASE = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(BASE, "records_raw.json"), encoding="utf-8") as f:
    rows = json.load(f)["results"]
rows_js = json.dumps(rows, ensure_ascii=False)

with io.open(os.path.join(BASE, "frontend", "index_v18.html"), encoding="utf-8") as f:
    html = f.read()

mock = """<script>
window.__ERRS__ = [];
window.addEventListener('error', function(e){ window.__ERRS__.push(String(e.message)); });
(function(){
  var ROWS = __ROWS__;
  var SCHEMA = {"properties":[
    {"name":"公司","type":"select","config":{"options":[{"id":"openai","text":"OpenAI"}]}},
    {"name":"地区","type":"select","config":{"options":[{"id":"foreign","text":"国外"}]}},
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
      out.checks.panelsInWrap = document.querySelectorAll('.wrap > section.panel').length;

      // 进入预测页
      document.querySelector('.tab[data-tab="forecast"]').click();
      function summaryRows(){
        return Array.prototype.slice.call(document.querySelectorAll('#fcSummaryBody tr')).map(function(tr){
          var tds = tr.querySelectorAll('td');
          return Array.prototype.map.call(tds, function(td){ return td.textContent; });
        });
      }
      var sr = summaryRows();
      out.checks.summaryRowCount = sr.length; // 1 总体 + 5 公司
      var totCur = parseFloat(sr[0][1]);
      var coCurSum = sr.slice(1).reduce(function(a,r){ return a + parseFloat(r[1]); }, 0);
      out.checks.totalCur = totCur;
      out.checks.curSumOk = (Math.abs(totCur - coCurSum) < 1e-6);

      // 口径切换 net(30) -> high(21) -> all(33)
      var sc = document.getElementById('fcScope');
      sc.value = 'high'; sc.dispatchEvent(new Event('change'));
      out.checks.curHigh = parseFloat(summaryRows()[0][1]);
      sc.value = 'all'; sc.dispatchEvent(new Event('change'));
      out.checks.curAll = parseFloat(summaryRows()[0][1]);
      sc.value = 'net'; sc.dispatchEvent(new Event('change'));

      // 窗口切换影响预测值
      var m30Full = parseFloat(summaryRows()[0][2].match(/^[0-9.]+/)[0]);
      var w = document.getElementById('fcWindow');
      w.value = '90'; w.dispatchEvent(new Event('change'));
      var m30W90 = parseFloat(summaryRows()[0][2].match(/^[0-9.]+/)[0]);
      out.checks.m30Full = m30Full;
      out.checks.m30W90 = m30W90;
      out.checks.windowSensitive = (m30Full !== m30W90 && m30W90 > m30Full);
      w.value = '0'; w.dispatchEvent(new Event('change'));

      // 明细表与方法行数、稀疏主体标注
      out.checks.detailRows = document.querySelectorAll('#fcDetailBody tr').length;
      var ds = document.getElementById('fcDetailSubject');
      ds.value = 'unspecified'; ds.dispatchEvent(new Event('change'));
      out.checks.unspecifiedExclText = document.getElementById('fcDetailBody').textContent.indexOf('不适用') !== -1 ||
        document.getElementById('fcDetailBody').textContent.indexOf('不足以识别') !== -1;

      // 四张图
      out.checks.chartsOk = ['fcBarChart','fcCurveChart','fcHorizonChart','fcScopeCompareChart'].every(function(id){
        var c = document.getElementById(id); return !!(c && c._chart);
      });

      // data-goto 跳转验证
      document.querySelector('.tab[data-tab="score"]').click();
      var link = document.querySelector('#score a[data-goto="forecast"]');
      link.click();
      out.checks.gotoForecastWorks = document.getElementById('forecast').classList.contains('active');
    } catch (e) {
      out.fatal = String(e && e.stack || e);
    }
    var pre = document.createElement('pre');
    pre.id = 'probeResult';
    pre.style.display = 'none';
    pre.textContent = JSON.stringify(out);
    document.body.appendChild(pre);
  }, 1300);
});
</script>"""

html = html.replace("<head>", "<head>\n" + mock, 1)
html = html.replace(
    '<script defer src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
    '<script src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
)
html = html.replace("</body>", probe + "\n</body>", 1)

out = os.path.join(BASE, "frontend", "v18_test.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
