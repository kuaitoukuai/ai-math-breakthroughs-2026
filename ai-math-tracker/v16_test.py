# -*- coding: utf-8 -*-
"""生成 v16 本地测试页：mock SDK + 自动化多标签/曲线/实验室/主题探针。"""
import json, io, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(BASE, "records_raw.json"), encoding="utf-8") as f:
    rows = json.load(f)["results"]
rows_js = json.dumps(rows, ensure_ascii=False)

with io.open(os.path.join(BASE, "frontend", "index_v16.html"), encoding="utf-8") as f:
    html = f.read()

mock = """<script>
window.__ERRS__ = [];
window.addEventListener('error', function(e){ window.__ERRS__.push(String(e.message)); });
(function(){
  var ROWS = __ROWS__;
  var SCHEMA = {"properties":[
    {"name":"公司","type":"select","config":{"options":[{"id":"openai","text":"OpenAI"},{"id":"gdm","text":"Google DeepMind"},{"id":"anthropic","text":"Anthropic"},{"id":"xai","text":"xAI"},{"id":"tencent","text":"腾讯混元"}]}},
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
        var panel = document.getElementById(k);
        visited.push(k + ':' + (panel && panel.classList.contains('active') ? 'ok' : 'FAIL'));
      });
      out.checks.visited = visited.join(',');

      // 发展曲线默认窗口行数
      var gRows = document.querySelectorAll('#gcFitBody tr').length;
      out.checks.growthFitRowsAll = gRows;
      out.checks.gcMainChartOk = !!(document.getElementById('gcMainChart') && document.getElementById('gcMainChart')._chart);
      var r2All = document.querySelector('#gcFitBody tr').textContent;

      // 切换窗口至近 30 天 → 验证实时重拟合数值变化
      var w = document.getElementById('gcWindow');
      w.value = '30';
      w.dispatchEvent(new Event('change'));
      out.checks.growthKpiWindow30 = document.getElementById('gcKpis').textContent.indexOf('30 天') !== -1;
      var r2New = document.querySelector('#gcFitBody tr').textContent;
      out.checks.liveRefitChanged = (r2All !== r2New);

      // 拟合实验室：切换序列与滑块
      document.querySelector('.tab[data-tab="lab"]').click();
      var s = document.getElementById('lbSeries');
      s.value = 'company:OpenAI';
      s.dispatchEvent(new Event('input'));
      var h = document.getElementById('lbHorizon');
      h.value = '45';
      h.dispatchEvent(new Event('input'));
      out.checks.labRows = document.querySelectorAll('#lbTableBody tr').length;
      out.checks.labHorizonLabel = document.getElementById('lbHorizonVal').textContent;
      out.checks.labBestText = document.getElementById('lbBestNote').textContent.slice(0, 80);
      out.checks.labChartOk = !!(document.getElementById('lbMainChart') && document.getElementById('lbMainChart')._chart);

      // 深色模式切换与还原
      var tb = document.getElementById('themeToggle');
      tb.click();
      out.checks.darkOn = document.documentElement.getAttribute('data-theme') === 'dark';
      tb.click();
      out.checks.darkOff = document.documentElement.getAttribute('data-theme') === 'light';

      out.checks.scoreTextHas231 = document.getElementById('score').textContent.indexOf('23.2') !== -1;
      out.checks.unspecifiedPresent = document.getElementById('score').textContent.indexOf('不明确') !== -1;
    } catch (err) {
      out.fatal = String(err && err.stack || err);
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

out = os.path.join(BASE, "frontend", "v16_test.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "rows", len(rows), "bytes", len(html))
