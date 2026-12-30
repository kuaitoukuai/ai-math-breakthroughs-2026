# -*- coding: utf-8 -*-
"""生成 v20 本地测试页：mock SDK + 探针（验证序号列、无横向溢出遮挡、th 无吸顶、模式切换）。"""
import json, io, os

BASE = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(BASE, "records_raw.json"), encoding="utf-8") as f:
    rows = json.load(f)["results"]
rows_js = json.dumps(rows, ensure_ascii=False)

with io.open(os.path.join(BASE, "frontend", "index_v20.html"), encoding="utf-8") as f:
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
      // 1) 全部记录：序号列、备注列、行数、无横向溢出、th 非吸顶
      document.querySelector('.tab[data-tab="list"]').click();
      var dt = document.getElementById('dataTable');
      var ths = dt.querySelectorAll('thead th');
      out.checks.listThCount = ths.length;
      out.checks.listFirstTh = ths[0].textContent.trim();
      out.checks.listTh9Text = ths[8].textContent.trim();
      var trs = dt.querySelectorAll('#tbody tr');
      out.checks.listRows = trs.length;
      out.checks.listFirstSeq = trs[0].children[0].textContent.trim();
      out.checks.listLastSeq = trs[trs.length-1].children[0].textContent.trim();
      out.checks.listScrollFit = dt.scrollWidth <= dt.clientWidth + 2;
      var thPos = Array.prototype.slice.call(document.querySelectorAll('#list th')).map(function(t){ return getComputedStyle(t).position; });
      out.checks.allThStatic = thPos.every(function(p){ return p === 'static' || p === 'relative'; });

      // 搜索后序号重新连续编号
      var s = document.getElementById('fSearch'); s.value = 'BSD'; s.dispatchEvent(new Event('input'));
      var trs2 = dt.querySelectorAll('#tbody tr');
      out.checks.listFilteredSeq = trs2.length + ':' + trs2[0].children[0].textContent.trim() + '-' + trs2[trs2.length-1].children[0].textContent.trim();
      s.value = ''; s.dispatchEvent(new Event('input'));

      // 2) 顶级问题库：序号列显示主库编号、无横向溢出
      document.querySelector('.tab[data-tab="claims"]').click();
      var ct = document.getElementById('claimsTable');
      var ctrs = ct.querySelectorAll('#claimsBody tr');
      out.checks.claimsRows = ctrs.length;
      out.checks.claimsThCount = ct.querySelectorAll('thead th').length;
      out.checks.claimsFirstSeq = ctrs[0].children[0].textContent.trim();
      out.checks.claimsLastSeq = ctrs[ctrs.length-1].children[0].textContent.trim();
      out.checks.claimsScrollFit = ct.scrollWidth <= ct.clientWidth + 2;
      // 宽表切换测试
      var wideBtns = document.querySelectorAll('#claimsModeWrap .ms-btn');
      wideBtns[1].click();
      out.checks.wideModeOn = ct.classList.contains('wide-mode') && getComputedStyle(ct.querySelector('thead th')).position === 'static';
      wideBtns[0].click();
      out.checks.fitModeBack = ct.classList.contains('fit-table');

      // 3) 未解问题分级序号
      document.querySelector('.tab[data-tab="unsolved"]').click();
      var ut = document.getElementById('unsolvedTable');
      var utrs = ut.querySelectorAll('#unsolvedBody tr');
      out.checks.unsolvedRows = utrs.length;
      out.checks.unsolvedFirstSeq = utrs[0].children[0].textContent.trim();
      out.checks.unsolvedScrollFit = ut.scrollWidth <= ut.clientWidth + 2;

      // 4) 消息来源序号徽标
      document.querySelector('.tab[data-tab="sources"]').click();
      var nb = document.querySelector('#newsMath .news-card .news-seq-badge');
      out.checks.newsSeqBadge = nb ? nb.textContent : 'NONE';
      out.checks.newsCardsCount = document.querySelectorAll('#newsMath .news-card').length;

      // 5) 能力榜主表 fit
      document.querySelector('.tab[data-tab="score"]').click();
      var st = document.getElementById('scoreTable');
      out.checks.scoreScrollFit = st.scrollWidth <= st.clientWidth + 2;
    } catch (e) {
      out.fatal = String(e && e.stack || e);
    }
    var pre = document.createElement('pre');
    pre.id = 'probeResult';
    pre.style.display = 'none';
    pre.textContent = JSON.stringify(out);
    document.body.appendChild(pre);
  }, 1500);
});
</script>"""

html = html.replace("<head>", "<head>\n" + mock, 1)
html = html.replace(
    '<script defer src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
    '<script src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
)
html = html.replace("</body>", probe + "\n</body>", 1)

out = os.path.join(BASE, "frontend", "v20_test.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
