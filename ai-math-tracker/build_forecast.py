# -*- coding: utf-8 -*-
"""
build_forecast.py — 构建「顶级数学问题解决个数预测」的基础计数序列数据集。
口径：
  - 统计单元为能力榜主榜 M（千禧年）与 H（世纪级名题）级计分事件（scorecard EVENTS，打包事件如 Astra 十项按 1 条主榜事件计）；
  - 三种计数口径（页面可切换）：
      net  = 净宣称数（tier != 'T0'，剔除已被人类否定/撤回的事件）
      all  = 全部宣称数（含 T0 被否定/撤回）
      high = 高置信核验数（tier in T2.5/T2.6/T3/T4，即有独立编译/形式化核验及以上）
  - 页面预测引擎 forecast_engine.js 基于本序列做实时多方法拟合与 7/30/90/180/365 天外推，
    因此本文件只保存「事实序列与元信息」，不保存另一份独立的拟合代码，避免双实现漂移。
输出：data/solved-forecast-2026-12-30.json
"""
import io, os, json, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")
START = datetime.date(2026, 5, 1)
END = datetime.date(2026, 12, 30)
NDAYS = (END - START).days + 1


def parse_d(s):
    p = s.split("-")
    return datetime.date(int(p[0]), int(p[1]), int(p[2]) if len(p) == 3 else 1)


sc = json.load(io.open(os.path.join(DATA, "scorecard-2026-12-23.json"), encoding="utf-8"))
companies = [{"id": c["id"], "name": c["name"]} for c in sc["companies"]]

events_by_scope = {"net": [], "all": [], "high": []}
for e in sc["events"]:
    if e["cls"] not in ("M", "H"):
        continue
    d = parse_d(e["date"])
    if d < START or d > END:
        continue
    item = {"t": (d - START).days, "date": d.isoformat(), "company_id": e["company"], "tier": e["tier"], "cls": e["cls"], "problem": e["problem"]}
    events_by_scope["all"].append(item)
    if e["tier"] != "T0":
        events_by_scope["net"].append(item)
    if e["tier"] in ("T2.5", "T2.6", "T3", "T4"):
        events_by_scope["high"].append(item)

series = {}
for scope in ("net", "all", "high"):
    evs = sorted(events_by_scope[scope], key=lambda x: x["t"])
    cser = {}
    for c in companies:
        arr = [0] * NDAYS
        for ev in evs:
            if ev["company_id"] == c["id"]:
                arr[ev["t"]] += 1
        for i in range(1, NDAYS):
            arr[i] += arr[i - 1]
        cser[c["id"]] = arr
    tot = [sum(cser[c["id"]][i] for c in companies) for i in range(NDAYS)]
    series[scope] = {"companies": cser, "total": tot}

doc = {
    "meta": {
        "title": "顶级数学问题解决个数 · 多方法拟合与未来外推数据集",
        "date": "2026-12-30",
        "start_date": START.isoformat(), "end_date": END.isoformat(), "day_count": NDAYS,
        "definition": "计数对象为主榜 M（千禧年难题）与 H（世纪级名题）级计分事件个数；打包成果（如 OpenAI Astra 十项、强 BSD 的 11 个挑战文件）按主榜计分口径以 1 条主榜事件计。",
        "scopes_label": {"net": "净宣称数（剔除已被否定/撤回 T0）", "all": "全部宣称数（含被否定/撤回 T0）", "high": "高置信核验数（≥T2.5 独立编译/形式化核验）"},
        "current_totals": {s: series[s]["total"][-1] for s in ("net", "all", "high")},
        "caveat": "关键事实边界：『公司公开宣称且未被否定』≠『数学界已证明成立』——克雷研究所至今仍认定 0 道千禧年难题被解决；人类专家定义保真审计仍在进行。且样本高度集中在 2026 年 11–12 月（时间非平稳性极强），所有预测均为基于历史窗口的数学外推情景，不构成对实际数学成果的保证。",
        "source": "data/scorecard-2026-12-23.json（EVENTS，33 条 M/H 事件，其中 3 条 T0）",
    },
    "dates": [(START + datetime.timedelta(days=i)).isoformat() for i in range(NDAYS)],
    "companies": companies,
    "series": series,
}

out = os.path.join(DATA, "solved-forecast-2026-12-30.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=1)
print("wrote", out, "days", NDAYS, "current totals", doc["meta"]["current_totals"])
