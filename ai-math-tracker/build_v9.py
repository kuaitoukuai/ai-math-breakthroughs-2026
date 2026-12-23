# -*- coding: utf-8 -*-
"""
build_v9.py — 2026-12-23 Lean 核验更新（v8 → v9）：
  - 计分卡新增 T2.6 档（Lean 完整证明：0 sorry / 仅标准公理 / 源码级核验，V=0.70）
  - crypto-notes 4 项 H 级 T2 → T2.6；Anthropic 22.35 / OpenAI 18.0 / 腾讯 6.75 / 上海+北大 2.4
  - 问题库 #68–#76 口径补 Lean 工程规模与扫描结果
  - 静态规则表加 T2.6 行；tierCls 支持 T2.6
输入：frontend/index_v8.html、data/*.json
输出：frontend/index_v9.html
"""
import io, os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def load(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


claims = load("data/top-claims-76.json")
score = load("data/scorecard-2026-12-23.json")
unsolved = load("data/unsolved-problems-62.json")
news = load("data/news-sources-25.json")
assert len(claims) == 76 and len(unsolved) == 62 and len(news) == 25
assert "T2.6" in score["meta"]["rubric"]["tiers"]

html = io.open(os.path.join(BASE, "frontend", "index_v8.html"), encoding="utf-8").read()

for sid, obj in (("claimsData", claims), ("unsolvedData", unsolved), ("newsData", news), ("scorecardData", score)):
    pat = r'(<script type="application/json" id="%s">).*?(</script>)' % sid
    new, n = re.subn(pat, lambda m: m.group(1) + js_json(obj) + m.group(2), html, count=1, flags=re.S)
    assert n == 1, sid
    html = new

reps = [
    ('<h2>AI 公司顶级数学能力计分卡 <span class="pill">2026-12-23 · 编辑部侧写（v2.3 更新）</span></h2>',
     '<h2>AI 公司顶级数学能力计分卡 <span class="pill">2026-12-23 · 编辑部侧写（v2.4 · Lean 核验）</span></h2>'),
    ('<tr><td>研究级开放问题（Erdős / OEIS 等）</td><td>1（仅副榜）</td><td>T2.5 形式化 + 独立编译/初检（有争议）</td><td>0.65</td></tr>',
     '<tr><td>研究级开放问题（Erdős / OEIS 等）</td><td>1（仅副榜）</td><td>T2.5 形式化 + 独立编译/初检（有争议）</td><td>0.65</td></tr>\n'
     '            <tr><td>—</td><td>—</td><td>T2.6 Lean 完整证明（0 sorry / 仅标准公理；源码级核验）</td><td>0.70</td></tr>'),
    ("function tierCls(t){return t==='T4'?'t4':t==='T3'?'t3':t==='T2.5'?'t25':t==='T2'?'t2':t==='T1'?'t1':'t0';}",
     "function tierCls(t){return t==='T4'?'t4':t==='T3'?'t3':(t==='T2.5'||t==='T2.6')?'t25':t==='T2'?'t2':t==='T1'?'t1':'t0';}"),
]
for old, new in reps:
    assert old in html, "MISSING: " + old[:70]
    html = html.replace(old, new)

out = os.path.join(BASE, "frontend", "index_v9.html")
with io.open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", out, "bytes", len(html))
print("T2.6 count:", html.count("T2.6"))
