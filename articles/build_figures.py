# -*- coding: utf-8 -*-
"""
build_figures.py — 生成公众号文章配图（6 张 PNG，900px 宽）。
做法：Python 拼 HTML → Edge headless 截图（--screenshot）。
输出：articles/figures/01_cover.png ... 06_rboard.png
用法：python articles/build_figures.py
"""
import io, os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "figures_src")
OUT = os.path.join(BASE, "figures")
os.makedirs(SRC, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PROFILE = os.path.join(os.environ.get("TEMP", r"C:\Users\admin\AppData\Local\Temp"), "wb-edge-shot-profile")

CSS_BASE = """
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:#f5f6f8;color:#1a1d24;font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif;-webkit-font-smoothing:antialiased}
.page{padding:34px 44px 24px}
.kicker{font-size:13px;font-weight:800;color:#2563eb;letter-spacing:2px}
.h1{font-size:31px;font-weight:800;letter-spacing:-.5px;margin-top:6px;line-height:1.25}
.sub{font-size:13.5px;color:#6b7280;margin-top:7px}
.chip{display:inline-block;font-size:12px;font-weight:600;padding:2.5px 9px;border-radius:999px;margin-right:6px;white-space:nowrap}
.green{background:#dcfce7;color:#15803d}.amber{background:#fef3c7;color:#b45309}.red{background:#fee2e2;color:#b91c1c}
.blue{background:#dbeafe;color:#1d4ed8}.purple{background:#ede9fe;color:#6d28d9}.gray{background:#f3f4f6;color:#4b5563}
.teal{background:#ccfbf1;color:#0f766e}
.foot{margin-top:16px;font-size:12px;color:#6b7280;line-height:1.6}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:14px;box-shadow:0 2px 10px rgba(16,24,40,.05)}
"""


def page(w, h, inner, extra_css=""):
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>
{CSS_BASE}
body{{width:{w}px;height:{h}px;overflow:hidden}}
{extra_css}
</style></head><body>{inner}</body></html>"""


# ---------------------------------------------------------------------------
# 01 cover 900x383
# ---------------------------------------------------------------------------
def fig_cover():
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}} html,body{{margin:0;padding:0}}
body{{width:900px;height:383px;overflow:hidden;background:linear-gradient(135deg,#0b1026 0%,#1b1b4b 100%);color:#fff;
font-family:"Microsoft YaHei","PingFang SC",sans-serif;position:relative}}
.glow{{position:absolute;right:-120px;top:-140px;width:460px;height:460px;border-radius:50%;
background:radial-gradient(circle,rgba(251,191,36,.24),transparent 65%)}}
.sym{{position:absolute;right:36px;bottom:8px;font-size:110px;font-weight:800;color:rgba(147,164,200,.12);letter-spacing:6px;font-family:Georgia,serif;line-height:1}}
.badge{{display:inline-block;border:1px solid rgba(251,191,36,.55);color:#fbbf24;border-radius:999px;padding:4px 14px;font-size:13.5px;font-weight:600;letter-spacing:1.5px}}
.ttl{{font-size:53px;font-weight:800;line-height:1.22;letter-spacing:-1px;margin-top:22px;text-shadow:0 2px 18px rgba(0,0,0,.25)}}
.ttl em{{font-style:normal;color:#fbbf24}}
.sub{{font-size:17px;color:#c7d2e8;margin-top:15px}}
.meta{{position:absolute;left:54px;bottom:26px;font-size:12.5px;color:#93a4c8;letter-spacing:1px}}
</style></head><body>
<div class="glow"></div>
<div class="sym">ζ ∑ ∞ π</div>
<div style="position:absolute;left:54px;top:44px">
  <div class="badge">大大的小数据 · 2026 年终策划</div>
  <div class="ttl">用人类最难的数学题<br>给 <em>AI 公司</em> 打一次分</div>
  <div class="sub">23 个顶级数学结果 × 验证等级 —— 谁最猛？谁最稳？</div>
</div>
<div class="meta">2026-12-21 · 据公开报道整理 · 编辑部侧写</div>
</body></html>"""


# ---------------------------------------------------------------------------
# 02 main ranking 900x660
# ---------------------------------------------------------------------------
RANKS = [
    # name, type, score, index, M, H, refuted, process, color
    ("OpenAI", "闭源模型公司", "16.0", 100, 4, 9, 3, "C+", "#2563eb"),
    ("Anthropic", "闭源模型公司", "11.95", 75, 1, 5, 0, "B+", "#7c3aed"),
    ("腾讯混元", "大厂自研模型", "6.75", 42, 0, 3, 0, "B", "#0d9488"),
    ("上海 AI Lab + 北大", "实验室 + 高校", "2.4", 15, 0, 1, 0, "B+", "#d97706"),
]


def fig_ranking():
    rows = []
    for i, (name, typ, score, idx, m, h, ref, proc, col) in enumerate(RANKS, 1):
        w = max(8, round(float(score) / 16.0 * 470))
        rows.append(f"""
<div class="row card">
  <div class="rk">#{i}</div>
  <div class="mid">
    <div class="l1"><span class="nm">{name}</span><span class="ty">{typ}</span>
      <span class="sc">{score}<small>指数 {idx}</small></span></div>
    <div class="l2"><div class="bar"><i style="width:{w}px;background:{col}"></i></div>
      <span class="chip red">千禧年 {m}</span><span class="chip amber">世纪级 {h}</span><span class="chip gray">被否定 {ref}</span><span class="chip blue">流程 {proc}</span></div>
  </div>
</div>""")
    inner = f"""
<div class="page">
  <div class="kicker">主榜 · 顶级数学攻坚指数</div>
  <div class="h1">谁在啃人类最难的题？</div>
  <div class="sub">千禧年难题 / 世纪级名题 · 单题得分 = 权重 × 验证系数 − 撤回扣分 · 指数以榜首为 100</div>
  <div style="margin-top:16px">{''.join(rows)}</div>
  <div class="foot">主榜仅统计千禧年难题（Clay 七题）与世纪级名题；研究级开放问题（Erdős / OEIS 等）另列副榜，避免批量刷分。<br>数据截至 2026-12-21 · 编辑部依据公开报道整理 · 权重为主观选择</div>
</div>"""
    css = """
.row{display:flex;align-items:center;gap:16px;padding:14px 18px;margin-bottom:11px}
.rk{font-size:22px;font-weight:800;color:#2563eb;width:46px;flex:none}
.mid{flex:1}
.l1{display:flex;align-items:baseline;gap:10px}
.nm{font-size:19px;font-weight:800}
.ty{font-size:12px;color:#6b7280}
.sc{margin-left:auto;font-size:25px;font-weight:800}
.sc small{font-size:12px;font-weight:500;color:#6b7280;margin-left:7px}
.l2{display:flex;align-items:center;gap:0;margin-top:7px;flex-wrap:nowrap}
.l2 .chip{font-size:11.5px;padding:2px 8px;margin-right:5px}
.bar{width:365px;height:12px;background:#eef2f7;border-radius:999px;margin-right:12px;overflow:hidden;flex:none}
.bar i{display:block;height:12px;border-radius:999px}
"""
    return page(900, 620, inner, css)


# ---------------------------------------------------------------------------
# 03 timeline 900x960
# ---------------------------------------------------------------------------
TIMELINE = [
    ("05", "OpenAI", "推翻 Erdős 单位距离猜想（1946，80 年）", "green", "9 位数学家联署"),
    ("05", "DeepMind", "AlphaProof Nexus：9 个 Erdős + 44 个 OEIS，全 Lean 机检", "green", "10 月 Science 同行评审"),
    ("07", "Anthropic", "雅可比猜想（1939，87 年）三维反例", "green", "数学家当日复核 · 数日形式化"),
    ("09", "OpenAI", "宣称纳维–斯托克斯方程（千禧年）", "red", "稿码不一致 · 未获认定"),
    ("10-06", "OpenAI", "一次发布 722 篇手稿 / 372 结果族", "amber", "次日撤回 3 篇 · 修订 14 篇"),
    ("10-15", "上海 AI Lab + 北大", "三维 Ghys 猜想（1995，30 余年）", "green", "55 万行 Lean 形式化"),
    ("11-20", "Anthropic", "宣称黎曼 / 广义黎曼猜想（1700 万行 Lean）", "amber", "独立编译通过 · 争议未消"),
    ("12-04", "OpenAI / Anthropic", "证伪四维光滑庞加莱猜想（怪四维球面）", "green", "Sutherland 独立核验"),
    ("12-12", "OpenAI", "12 篇：扩展 RH / abc / Vojta / Schanuel", "blue", "Rubinstein 机检扩展 RH 通过"),
    ("12-14", "Sutherland（数学界）", "核验 Anthropic 41 项数论命题", "green", "41/41 全过 · 1458 万行"),
    ("12-19", "OpenAI", "BSD 秩猜想（千禧年，896 页）", "green", "12-20 独立检查 8/8 · 40/40"),
]


def fig_timeline():
    rows = []
    for d, who, what, c, tag in TIMELINE:
        rows.append(f"""
<div class="trow"><div class="tdate">{d}</div>
  <div class="tbody"><b>{who}</b> · {what} <span class="chip {c}">{tag}</span></div></div>""")
    inner = f"""
<div class="page">
  <div class="kicker">2026 · AI 数学大事件</div>
  <div class="h1">十一个月，密度超过数学史任何一年</div>
  <div class="sub">据公开报道整理 · 截至 2026-12-21 · 仅列代表性事件</div>
  <div style="margin-top:14px">{''.join(rows)}</div>
  <div class="foot">同样叫「证明了」，含金量差十万八千里：一条是公司公告，另一条是 Lean 机检 + 独立数学家复核 + 同行评审。</div>
</div>"""
    css = """
.trow{display:flex;gap:12px;margin-bottom:8px;align-items:stretch}
.tdate{width:62px;flex:none;text-align:right;font-weight:800;color:#2563eb;font-size:14px;padding-top:11px}
.tbody{flex:1;background:#fff;border:1px solid #e5e7eb;border-left:4px solid #2563eb;border-radius:10px;padding:9px 13px;font-size:14px;line-height:1.5;box-shadow:0 1px 4px rgba(16,24,40,.04)}
.tbody b{font-weight:800}
.tbody .chip{margin-left:4px}
"""
    return page(900, 900, inner, css)


# ---------------------------------------------------------------------------
# 04 method 900x600
# ---------------------------------------------------------------------------
def fig_method():
    inner = """
<div class="page">
  <div class="kicker">计分方法 · 透明可改</div>
  <div class="h1">怎么打分：权重 × 验证系数 − 撤回扣分</div>
  <div class="sub">看「验证等级」而不是「宣称数量」；被撤回 / 被驳回要付代价</div>
  <div class="cols">
    <div class="card col">
      <div class="col-h">问题权重 W</div>
      <div class="kv"><span class="k"><i class="dot" style="background:#dc2626"></i>千禧年难题（Clay 七题）</span><b>5</b></div>
      <div class="kv"><span class="k"><i class="dot" style="background:#d97706"></i>世纪级名题（悬置 ≥30 年 / 菲尔兹奖级）</span><b>3</b></div>
      <div class="kv"><span class="k"><i class="dot" style="background:#4338ca"></i>研究级开放问题（Erdős / OEIS）</span><b>1 <small>仅副榜</small></b></div>
      <div class="kv"><span class="k"><i class="dot" style="background:#9ca3af"></i>已证定理形式化 / 基准题</span><b>0</b></div>
    </div>
    <div class="card col">
      <div class="col-h">验证系数 V（T0 → T4）</div>
      <div class="kv"><span class="k"><span class="chip green">T4</span>同行评审 / 广泛认可</span><b>1.00</b></div>
      <div class="kv"><span class="k"><span class="chip blue">T3</span>独立专家核验</span><b>0.80</b></div>
      <div class="kv"><span class="k"><span class="chip teal">T2.5</span>形式化 + 独立编译 / 初检（有争议）</span><b>0.65</b></div>
      <div class="kv"><span class="k"><span class="chip purple">T2</span>形式化 / 开源可复检</span><b>0.50</b></div>
      <div class="kv"><span class="k"><span class="chip amber">T1</span>仅官方宣称</span><b>0.25</b></div>
      <div class="kv"><span class="k"><span class="chip red">T0</span>被否定 / 撤回</span><b>0 <small>另扣分</small></b></div>
    </div>
  </div>
  <div class="formula">
    <div class="fitem">单题得分 = <b>W × V</b></div>
    <div class="fsep">·</div>
    <div class="fitem">被撤回 / 被驳回：<b style="color:#b91c1c">− 0.3 W</b></div>
    <div class="fsep">·</div>
    <div class="fitem">指数 = 得分 ÷ 榜首 <b>× 100</b></div>
  </div>
  <div class="foot">例：OpenAI 黎曼 / 广义黎曼（千禧年，T3 独立核验）= 5 × 0.8 = 4.0 分；纳维–斯托克斯（千禧年，T0 被驳）= 0 分，另扣 1.5 分。<br>R 级（研究级）只进副榜，不并入主榜得分——防止「题海刷分」。</div>
</div>"""
    css = """
.cols{display:flex;gap:16px;margin-top:16px}
.col{flex:1;padding:16px 18px}
.col-h{font-size:15px;font-weight:800;margin-bottom:8px}
.kv{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 0;border-bottom:1px dashed #e5e7eb;font-size:13.5px}
.kv:last-child{border-bottom:0}
.kv b{font-size:18px;white-space:nowrap}
.kv b small{font-size:11px;color:#6b7280;font-weight:500}
.k{display:flex;align-items:center;gap:6px;line-height:1.4}
.dot{width:9px;height:9px;border-radius:50%;display:inline-block;flex:none}
.formula{margin-top:16px;background:#0b1026;color:#fff;border-radius:12px;padding:15px 20px;display:flex;align-items:center;gap:14px;font-size:15.5px;flex-wrap:wrap}
.formula b{color:#fbbf24}
.fsep{color:#64748b}
"""
    return page(900, 560, inner, css)


# ---------------------------------------------------------------------------
# 05 DeepMind contrast 900x520
# ---------------------------------------------------------------------------
def fig_deepmind():
    inner = """
<div class="page">
  <div class="kicker">最反直觉的一组对比</div>
  <div class="h1">主榜 0 分，副榜第 1</div>
  <div class="sub">Google DeepMind：一道千禧年 / 世纪级名题都没宣称，却把「可验证产出」做到同行评审</div>
  <div class="duo">
    <div class="card dc left">
      <div class="d-k">主榜 · 顶级数学攻坚</div>
      <div class="d-n" style="color:#9ca3af">0<small>分</small></div>
      <ul>
        <li>未宣称任何千禧年 / 世纪级名题</li>
        <li>没有「顶级攻坚」记分项</li>
        <li>不代表能力为零：只是选了另一条路</li>
      </ul>
    </div>
    <div class="card dc right">
      <div class="d-k">副榜 · 研究级产出（第 1）</div>
      <div class="d-n" style="color:#15803d">58<small>题</small></div>
      <ul>
        <li>9 个 Erdős（含 2 道悬置 56 年）+ 44 个 OEIS + 4 个 Erdős + 1 个 Hilbert 函数问题</li>
        <li>全部 Lean 机检，<b>10 月发表于《Science》</b>（AlphaProof Nexus）</li>
        <li>官方主动声明：不宣称任何 L3/L4 级重大突破</li>
      </ul>
    </div>
  </div>
  <div class="quote">「顶级攻坚」（OpenAI / Anthropic）和「可验证产出」（DeepMind）是两种能力观——没有谁对谁错，但不能用一把尺子量。</div>
</div>"""
    css = """
.duo{display:flex;gap:16px;margin-top:16px}
.dc{flex:1;padding:18px 20px}
.left{border-top:5px solid #9ca3af}.right{border-top:5px solid #16a34a}
.d-k{font-size:13px;font-weight:800;letter-spacing:1px;color:#6b7280}
.d-n{font-size:52px;font-weight:800;line-height:1.1;margin:8px 0 6px}
.d-n small{font-size:17px;font-weight:600;margin-left:4px}
.dc ul{margin:6px 0 0;padding-left:18px}
.dc li{font-size:13.5px;color:#374151;margin-bottom:6px;line-height:1.5}
.quote{margin-top:14px;background:#fffbeb;border:1px solid #fde68a;border-left:4px solid #fbbf24;border-radius:10px;padding:13px 16px;font-size:14.5px;color:#78350f;font-weight:600}
"""
    return page(900, 500, inner, css)


# ---------------------------------------------------------------------------
# 06 r-board 900x560
# ---------------------------------------------------------------------------
RBOARD = [
    ("1", "Google DeepMind", "国外", "58", "T4", "green", "9 Erdős + 44 OEIS + 4 Erdős + 1 Hilbert；全 Lean；Science 同行评审"),
    ("2", "腾讯混元", "国内", "65", "T2.5", "teal", "HYM140 官方口径 65 题；开源权重 / 416 条轨迹 / HyProver；专家复核"),
    ("3", "OpenAI", "国外", "372", "T2", "purple", "722 篇 / 372 结果族；约 42% 核心结果形式化；撤回 3 篇、修订 14 篇"),
    ("4", "北大 AI4Math", "国内", "1", "T3", "blue", "Anderson 猜想，约 1.9 万行 Lean 4，效率 ≥10× 资深专家"),
    ("5", "xAI", "国外", "2", "T2", "purple", "Poisson 半群 S⁴ 失效（T3）；双素数渐近上界（T1）"),
    ("6", "阿里 / 智谱", "国内", "各 1", "T1", "amber", "BermudaScope 反例 · Vandiver 条件结果 —— 待核实"),
    ("7", "Kimi 月之暗面", "国内", "1", "T0", "red", "Erdős #263 Lean 证明 —— 被人类否定"),
    ("8", "字节 Seed", "国内", "0", "F", "gray", "三维挂谷猜想 Lean 形式化（约 180 万行）—— 属 F 级，不计分"),
]


def fig_rboard():
    rows = []
    for rk, name, reg, n, tier, c, note in RBOARD:
        rc = "cn" if reg == "国内" else "gray"
        rows.append(f"""<tr>
<td class="rk">{rk}</td><td class="nm">{name}<span class="chip {rc}" style="margin-left:8px">{reg}</span></td>
<td class="num">{n}</td><td><span class="chip {c}">{tier}</span></td><td class="note">{note}</td></tr>""")
    inner = f"""
<div class="page">
  <div class="kicker">副榜 · 研究级赛道</div>
  <div class="h1">Erdős / OEIS 的「清扫量」</div>
  <div class="sub">不并入主榜得分：题量可以很大，但它衡量的是「可验证产出规模」，不是「顶级攻坚」</div>
  <div class="card" style="margin-top:14px;overflow:hidden">
  <table>
    <thead><tr><th style="width:46px">#</th><th style="width:225px">主体</th><th style="width:84px">数量</th><th style="width:86px">最高验证</th><th>说明</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
  <div class="foot">DeepMind 是唯一把研究级成果送进同行评审期刊（《Science》）的主体；腾讯靠自建题库 + 全轨迹开源紧随；OpenAI 赢在规模（372 族）但撤回/修订也最多。</div>
</div>"""
    css = """
table{width:100%;border-collapse:collapse}
th{text-align:left;font-size:12px;color:#6b7280;font-weight:600;padding:10px 12px;border-bottom:1px solid #e5e7eb;background:#fafbfc}
td{padding:9px 12px;border-bottom:1px solid #f1f2f4;font-size:13.5px;vertical-align:middle}
tr:last-child td{border-bottom:0}
td.rk{font-weight:800;color:#2563eb}
td.nm{font-weight:700}
td.num{font-weight:800;font-size:15px}
td.note{color:#374151;font-size:12.5px;line-height:1.45}
"""
    return page(900, 560, inner, css)


FIGS = [
    ("01_cover", 900, 383, fig_cover),
    ("02_main_ranking", 900, 620, fig_ranking),
    ("03_timeline", 900, 815, fig_timeline),
    ("04_method", 900, 620, fig_method),
    ("05_deepmind", 900, 500, fig_deepmind),
    ("06_rboard", 900, 615, fig_rboard),
]


def main():
    ok = 0
    for name, w, h, fn in FIGS:
        html = fn()
        src = os.path.join(SRC, name + ".html")
        out = os.path.join(OUT, name + ".png")
        with io.open(src, "w", encoding="utf-8") as f:
            f.write(html)
        if os.path.exists(out):
            os.remove(out)
        url = "file:///" + src.replace("\\", "/")
        cmd = [
            EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--no-first-run", "--no-default-browser-check",
            "--user-data-dir=" + PROFILE,
            "--force-device-scale-factor=1",
            f"--window-size={w},{h}",
            "--virtual-time-budget=1500",
            f"--screenshot={out}", url,
        ]
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=90)
        except Exception as e:
            print("FAIL", name, e); continue
        if os.path.exists(out) and os.path.getsize(out) > 5000:
            print("ok", name, os.path.getsize(out), "bytes")
            ok += 1
        else:
            print("FAIL", name, "rc", r.returncode, r.stderr.decode("utf-8", "ignore")[-300:])
    print("done", ok, "/", len(FIGS))


if __name__ == "__main__":
    main()
