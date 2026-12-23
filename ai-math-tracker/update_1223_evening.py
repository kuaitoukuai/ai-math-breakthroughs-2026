# -*- coding: utf-8 -*-
"""
update_1223_evening.py — 2026-12-23 晚间巡检补录（问题库 76 → 78 条）：
  - #77 社区背景：crypto-notes 首个第三方 Lean 初查（比特币笔记 76 模块全过、无主定理被证伪；支付通道活性未证；Zcash 笔记 8 条猜想待解）
  - #78 社区背景：Vitalik 对 #000018 工程质疑 + Peikert/Tessaro 评价 + de Valence 溯源 + 市场回吐
  - #49 BSD 口径补注：Sutherland 40/40 checks exit 0（五项挑战，仅弱 BSD 秩等式；0 篇期刊评审；克雷未认定）
输入/输出：data/top-claims-76.json → data/top-claims-78.json / .csv
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

rows = json.load(io.open(os.path.join(DATA, "top-claims-76.json"), encoding="utf-8"))
assert len(rows) == 76

# BSD 口径补注（12-23 虎嗅/爱中谭澄清）
for r in rows:
    if r["序号"] == 49:
        add = "；12-23 口径澄清（虎嗅/爱中谭）：Sutherland 核验页为 40/40 checks exit 0（五项挑战），合并 19,775 模块 / 2,937,788 行、BSD 单项 14,694 模块 / 2,088,968 行，Lean v4.34.1、仅三条标准公理；覆盖「弱 BSD」秩等式（一般情形首项系数留白），署名 Andrew Sutherland (MIT), with Claude Code；截至 12-23 克雷未认定、0 篇进期刊评审、作者栏空缺"
        if "40/40 checks exit 0" not in r["口径与证据说明"]:
            r["口径与证据说明"] += add
        r["来源"] += "；huxiu.com/article/4916121.html"
        break

NEW = [
    {
        "序号": 77, "月份": "2026-12", "国内外": "国外", "主体/机构": "加密社区（GitHub 独立审计项目）",
        "公开未证明问题": "crypto-notes 首个第三方 Lean 初查：比特币笔记 76 个 Lean 模块全部通过",
        "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "仓库上线数小时内社区建起独立审计项目；初步核查 #000011 比特币笔记 76 个 Lean 验证模块全部通过、暂无主定理被证伪；但支付通道「活性」尚未证明，Zcash 笔记仍挂 8 条待解猜想；属初步核查，非系统性同行评审",
        "来源": "theblockbeats.info/news/64437",
        "计入": "否（社区事件）", "类型": "社区背景",
    },
    {
        "序号": 78, "月份": "2026-12", "国内外": "国外", "主体/机构": "密码学界 / 加密社区（Vitalik Buterin、Chris Peikert、Stefano Tessaro）",
        "公开未证明问题": "crypto-notes 专家反应与溯源：#000018 银河级常数质疑、Peikert/Tessaro 惊叹、de Valence 溯源",
        "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "Vitalik 12-23 07:55 质疑 #000018 常数 C > 2^2^2^2^42000（galactic、不可实用），且仅构造 XiO 弱混淆、转 iO 需 bootstrapping（工程质疑，非数学证伪）；Chris Peikert 称「太疯狂了」、Stefano Tessaro 回 wow；GitHub 日志显示仓库创建 7 秒后首批加入 hdevalence-ant（Zcash Foundation 前首席密码研究员 Henry de Valence），主分支由 Nicholas Carlini 创建，作者归属未证实；ZEC 自 850 峰值跌 16.6%、BTC 7 小时跌 5%",
        "来源": "120btc.com/star/760365065.html；m.10jqka.com.cn/20261223/c683184454.shtml；marketbrief.now/crypto/zcash-drops-166percent-after-850-peak-as-github-logs-link-former-zcash-r-25831d1a",
        "计入": "否（社区事件）", "类型": "社区背景",
    },
]
for n in NEW:
    rows.append({
        "序号": n["序号"], "月份": n["月份"], "国内外": n["国内外"], "主体/机构": n["主体/机构"],
        "公开未证明问题": n["公开未证明问题"], "宣称数量(题)": n["宣称数量"], "状态": n["状态"],
        "否定撤回数(件)": n["否定撤回数"], "否定方": n["否定方"], "宣称到否定间隔(天)": n["间隔"],
        "口径与证据说明": n["口径"], "来源": n["来源"], "是否计入主口径": n["计入"], "数据类型": n["类型"],
    })

with io.open(os.path.join(DATA, "top-claims-78.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
cols = list(rows[0].keys())
with io.open(os.path.join(DATA, "top-claims-78.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
main_n = sum(1 for r in rows if str(r["是否计入主口径"]).startswith("是"))
print("claims rows:", len(rows), "| main:", main_n, "| refuted:", sum(r["否定撤回数(件)"] for r in rows))
