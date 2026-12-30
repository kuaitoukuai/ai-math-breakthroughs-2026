# -*- coding: utf-8 -*-
"""用 Node 调用 forecast_engine.js 导出预测快照 CSV（data/solved-forecast-summary-2026-12-30.csv）。"""
import io, os, csv, json, shutil, subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
node = os.environ.get("NODE_BIN") or r"C:\Users\admin\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"
if not shutil.which(node) and not os.path.exists(node):
    node = "node"

js = r"""
const fs = require('fs');
const E = require(process.argv[1]);
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = [];
for (const win of [0, 90]) {
  for (const scope of ['net', 'high', 'all']) {
    const coRes = D.companies.map(c => ({ name: c.name, r: E.forecast(D.series[scope].companies[c.id], win, [30, 90, 180, 365]) }));
    const list = coRes.map(x => x.r);
    const rows = [{ name: '总体（合计）', isTotal: true, byH: null }].concat(coRes.map(x => ({ name: x.name, isTotal: false, byH: x.r.byH })));
    for (const row of rows) {
      for (const H of [30, 90, 180, 365]) {
        const b = row.isTotal ? E.aggregateBottomUp(list, H) : row.byH[H];
        const rec = { window: win || 244, scope, subject: row.name, horizon_days: H, current: b.current,
          ensemble_median_delta: b.medianDelta, median_total: b.medianTotal, pi95_low: b.pi95Low, pi95_high: b.pi95High };
        E.MODELS.forEach(m => {
          const mm = b.models.find(x => x.id === m.id);
          rec['m_' + m.id] = mm ? mm.delta : '';
        });
        out.push(rec);
      }
    }
  }
}
console.log(JSON.stringify(out));
"""
r = subprocess.run([node, "-e", js, os.path.join(BASE, "forecast_engine.js"),
                    os.path.join(ROOT, "data", "solved-forecast-2026-12-30.json")],
                   capture_output=True, encoding="utf-8", errors="replace", check=True)
rows = json.loads(r.stdout)
cp = os.path.join(ROOT, "data", "solved-forecast-summary-2026-12-30.csv")
cols = list(rows[0].keys())
with io.open(cp, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
print("wrote", cp, "rows", len(rows))
