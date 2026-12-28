# -*- coding: utf-8 -*-
"""生成 v13 本地测试页：mock 数据 SDK + 错误收集探针。"""
import json, io, os

BASE = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(BASE, "records_raw.json"), encoding="utf-8") as f:
    rows = json.load(f)["results"]
rows_js = json.dumps(rows, ensure_ascii=False)

with io.open(os.path.join(BASE, "frontend", "index_v13.html"), encoding="utf-8") as f:
    html = f.read()

mock = """<script>
window.__ERRS__ = [];
window.addEventListener('error', function(e){
  window.__ERRS__.push(String(e.message));
  document.title = 'ERR[' + window.__ERRS__.length + ']: ' + e.message;
});
(function(){
  var ROWS = __ROWS__;
  var SCHEMA = {"properties":[
    {"name":"公司","type":"select","config":{"options":[{"id":"openai","text":"OpenAI"},{"id":"gdm","text":"Google DeepMind"},{"id":"anthropic","text":"Anthropic"},{"id":"xai","text":"xAI"},{"id":"tencent","text":"腾讯混元"},{"id":"bytedance","text":"字节 Seed"},{"id":"alibaba","text":"阿里通义"},{"id":"kimi","text":"Kimi 月之暗面"},{"id":"deepseek","text":"DeepSeek"},{"id":"zhipu","text":"智谱 GLM"},{"id":"other","text":"其他"}]}},
    {"name":"地区","type":"select","config":{"options":[{"id":"foreign","text":"国外"},{"id":"china","text":"国内"}]}},
    {"name":"问题类别","type":"select","config":{"options":[{"id":"millennium","text":"千禧年大奖"},{"id":"famous","text":"著名猜想"},{"id":"erdos","text":"Erdős/OEIS"},{"id":"classic","text":"经典清单"},{"id":"other","text":"其他开放问题"}]}},
    {"name":"宣称类型","type":"select","config":{"options":[{"id":"proof","text":"宣称证明"},{"id":"counter","text":"宣称反例"},{"id":"partial","text":"部分进展"}]}},
    {"name":"验证状态","type":"select","config":{"options":[{"id":"claim","text":"官方宣称"},{"id":"lean","text":"Lean形式化"},{"id":"expert","text":"专家核验"},{"id":"refuted","text":"被否定"},{"id":"dispute","text":"争议中"},{"id":"unverified","text":"待核实"}]}}
  ]};
  window.__SMART_PAGE__ = { database: {
    getSchema: function(){ return Promise.resolve(SCHEMA); },
    query: function(){ return Promise.resolve({results: ROWS, hasMore:false, nextCursor:null}); },
    addRecord: function(args){ window.__LAST_ADD__ = args; return Promise.resolve({id:'mock'}); }
  }};
})();
</script>""".replace("__ROWS__", rows_js)

html = html.replace("<head>", "<head>\n" + mock, 1)
html = html.replace(
    '<script defer src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
    '<script src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
)
out = os.path.join(BASE, "frontend", "v13_test.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "rows", len(rows))
