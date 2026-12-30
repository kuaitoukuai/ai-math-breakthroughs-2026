# -*- coding: utf-8 -*-
"""生成 v15 本地测试页：mock 数据 SDK + 错误收集探针。"""
import json, io, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(BASE, "records_raw.json"), encoding="utf-8") as f:
    rows = json.load(f)["results"]
rows_js = json.dumps(rows, ensure_ascii=False)

with io.open(os.path.join(BASE, "frontend", "v14_test.html"), encoding="utf-8") as f:
    v14test = f.read()
mock = re.search(r'(<script>\nwindow\.__ERRS__.*?</script>)', v14test, re.S)
assert mock, "mock script not found in v14_test.html"

with io.open(os.path.join(BASE, "frontend", "index_v15.html"), encoding="utf-8") as f:
    html = f.read()

html = html.replace("<head>", "<head>\n" + mock.group(1), 1)
html = html.replace(
    '<script defer src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
    '<script src="https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>',
)
out = os.path.join(BASE, "frontend", "v15_test.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "rows", len(rows), "bytes", len(html))
