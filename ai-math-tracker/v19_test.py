# -*- coding: utf-8 -*-
"""生成 v19 本地测试页：mock SDK（使用最新 61 条 records_raw.json）+ 自动探针。"""
import json, io, os

BASE = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(BASE, "records_raw.json"), encoding="utf-8") as f:
    rows = json.load(f)["results"]
rows_js = json.dumps(rows, ensure_ascii=False)

with io.open(os.path.join(BASE, "frontend", "index_v19.html"), encoding="utf-8") as f:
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
      var bad = [];
      tabs.forEach(function(t){
        t.click();
        var k = t.getAttribute('data-tab');
        if(!document.getElementById(k).classList.contains('active')) bad.push(k);
      });
      out.checks.tabSwitchFails = bad.join(',');
      out.checks.panelsInWrap = document.querySelectorAll('.wrap > section.panel').length;

      // 全部记录
      document.querySelector('.tab[data-tab="list"]').click();
      out.checks.listCountText = document.getElementById('listCount').textContent;
      var trs = document.querySelectorAll('#tbody tr');
      out.checks.tbodyRows = trs.length;
      out.checks.firstRowDate = trs[0] ? trs[0].querySelector('td').textContent : '';
      var topDates = Array.prototype.slice.call(trs).slice(0,3).map(function(tr){return tr.querySelector('td').textContent;});
      out.checks.top3Dates = topDates.join(',');
      var hrefs = Array.prototype.slice.call(document.querySelectorAll('#tbody td a')).map(function(a){return a.getAttribute('href')||'';});
      out.checks.badHrefs = hrefs.filter(function(h){ return h && h.indexOf('http') !== 0; }).slice(0,5);
      out.checks.goodLinkCount = hrefs.filter(function(h){ return h.indexOf('http') === 0; }).length;

      // 消息来源
      document.querySelector('.tab[data-tab="sources"]').click();
      out.checks.sourcesPill = document.querySelector('#sources h2 .pill').textContent;
      out.checks.newsMathCards = document.querySelectorAll('#newsMath .news-card').length;
      out.checks.newsEconCards = document.querySelectorAll('#newsEcon .news-card').length;
      out.checks.firstNewsTitle = document.querySelector('#newsMath .news-card .nt').textContent.slice(0, 50);
      out.checks.firstNewsMeta = document.querySelector('#newsMath .news-card .nm').textContent;
      var labels = Array.prototype.slice.call(document.querySelectorAll('#newsMath .news-card .nl a')).map(function(a){return a.textContent;});
      out.checks.hasSourcePageLabel = labels.indexOf('来源页面 ↗') !== -1;
      out.checks.hasAihotLabel = labels.indexOf('AIHOT 页面 ↗') !== -1;

      // 其他库不受影响
      out.checks.claimsStill86 = (typeof CLAIMS !== 'undefined') ? CLAIMS.length : JSON.parse(document.getElementById('claimsData').textContent).length;
      out.checks.scoreUnchanged = document.getElementById('score').textContent.indexOf('23.2') !== -1;
      out.checks.llmnewsStill42 = JSON.parse(document.getElementById('llmNewsData').textContent).items.length;
    } catch (e) {
      out.fatal = String(e && e.stack || e);
    }
    var pre = document.createElement('pre');
    pre.id = 'probeResult';
    pre.style.display = 'none';
    pre.textContent = JSON.stringify(out);
    document.body.appendChild(pre);
  }, 1400);
});
</script>"""

html = html.replace("<head>", "<head>\n" + mock, 1)
html = html.replace(
    '<script defer src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
    '<script src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
)
html = html.replace("</body>", probe + "\n</body>", 1)

out = os.path.join(BASE, "frontend", "v19_test.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "rows", len(rows), "bytes", len(html))
