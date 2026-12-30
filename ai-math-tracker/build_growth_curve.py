# -*- coding: utf-8 -*-
"""
build_growth_curve.py — 按天间隔的「AI 顶级数学能力」发展曲线与多种方法拟合。
输入：data/scorecard-2026-12-23.json（EVENTS 计分事件 + COMPANIES 主榜）
输出：data/growth-curve-2026-12-30.json（曲线 + 拟合参数/指标 + 30 天外推）
      ai-math-tracker/frontend/growth_curve.html（独立图表页）
只用标准库，可复现。
日期归一化：完整日期用原值；仅到月份的日期（如 2026-05）取该月 1 日。
"""
import io, os, json, csv, math, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")
FRONT = os.path.join(BASE, "frontend")
START = datetime.date(2026, 5, 1)
END = datetime.date(2026, 12, 30)
NDAYS = (END - START).days + 1
HORIZON = 30  # 外推天数


def parse_date(s):
    p = s.strip().split("-")
    if len(p) == 2:
        return datetime.date(int(p[0]), int(p[1]), 1)
    return datetime.date(int(p[0]), int(p[1]), int(p[2]))


def solve(A, b):
    """高斯消元（partial pivot）解线性方程组。"""
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-12:
            return None
        M[c], M[piv] = M[piv], M[c]
        d = M[c][c]
        for j in range(c, n + 1):
            M[c][j] /= d
        for r in range(n):
            if r == c:
                continue
            f = M[r][c]
            for j in range(c, n + 1):
                M[r][j] -= f * M[c][j]
    return [M[i][n] for i in range(n)]


def ols(X, y):
    """最小二乘：X 为 n×k 设计矩阵，返回系数或 None。"""
    k = len(X[0])
    A = [[sum(X[i][a] * X[i][b] for i in range(len(X))) for b in range(k)] for a in range(k)]
    v = [sum(X[i][a] * y[i] for i in range(len(X))) for a in range(k)]
    return solve(A, v)


def metrics(actual, pred):
    n = len(actual)
    sse = sum((a - p) ** 2 for a, p in zip(actual, pred))
    sst = sum((a - sum(actual) / n) ** 2 for a in actual)
    return {
        "r2": round(1 - sse / sst, 4) if sst > 0 else 1.0,
        "rmse": round(math.sqrt(sse / n), 4),
        "mae": round(sum(abs(a - p) for a, p in zip(actual, pred)) / n, 4),
    }


def fit_linear(t, y):
    beta = ols([[1.0, float(x)] for x in t], y)
    a, b = beta[1], beta[0]
    fn = lambda x: a * x + b
    return {"name": "线性", "formula": "y = %.4f·t + %.4f" % (a, b),
            "params": {"slope": round(a, 4), "intercept": round(b, 4)}, "fn": fn}


def fit_quad(t, y):
    beta = ols([[1.0, float(x), float(x) ** 2] for x in t], y)
    c, b, a = beta[0], beta[1], beta[2]
    fn = lambda x: a * x * x + b * x + c
    return {"name": "二次多项式", "formula": "y = %.6f·t² + %.4f·t + %.4f" % (a, b, c),
            "params": {"a": round(a, 6), "b": round(b, 4), "c": round(c, 4)}, "fn": fn}


def fit_exp(t, y):
    ly = [math.log(v) for v in y if v > 0]
    tx = [x for x, v in zip(t, y) if v > 0]
    beta = ols([[1.0, float(x)] for x in tx], ly)
    b, lna = beta[1], beta[0]
    a = math.exp(lna)
    fn = lambda x: a * math.exp(b * x)
    return {"name": "指数", "formula": "y = %.4f·e^(%.5f·t)" % (a, b),
            "params": {"a": round(a, 4), "b": round(b, 5)}, "fn": fn}


def fit_power(t, y):
    pts = [(x, v) for x, v in zip(t, y) if x >= 1 and v > 0]
    tx = [p[0] for p in pts]
    ly = [math.log(p[1]) for p in pts]
    beta = ols([[1.0, math.log(x)] for x in tx], ly)
    b, lna = beta[1], beta[0]
    a = math.exp(lna)
    fn = lambda x: a * (max(x, 1e-9) ** b)
    return {"name": "幂律", "formula": "y = %.4f·t^%.4f" % (a, b),
            "params": {"a": round(a, 4), "b": round(b, 4)}, "fn": fn}


def fit_logistic(t, y):
    ymax = max(y)
    best = (float("inf"), None)
    # 粗网格 + 坐标细化
    for L in [ymax * m for m in (1.05, 1.2, 1.5, 2.0, 3.0, 5.0)]:
        for k in (0.012, 0.02, 0.03, 0.045, 0.065, 0.09, 0.13):
            for t0 in range(60, 261, 20):
                s = sum((v - L / (1 + math.exp(-k * (x - t0)))) ** 2 for x, v in zip(t, y))
                if s < best[0]:
                    best = (s, (L, k, float(t0)))
    L, k, t0 = best[1]
    for step_L, step_k, step_t0 in ((0.3 * L, 0.02, 15), (0.1 * L, 0.006, 5), (0.03 * L, 0.002, 2)):
        improved = True
        while improved:
            improved = False
            for dL, dk, dt0 in ((step_L, 0, 0), (-step_L, 0, 0), (0, step_k, 0),
                                (0, -step_k, 0), (0, 0, step_t0), (0, 0, -step_t0)):
                nL, nk, nt0 = L + dL, max(k + dk, 1e-4), t0 + dt0
                s = sum((v - nL / (1 + math.exp(-nk * (x - nt0)))) ** 2 for x, v in zip(t, y))
                if s < best[0]:
                    best, L, k, t0 = (s, (nL, nk, nt0)), nL, nk, nt0
                    improved = True
    fn = lambda x: L / (1 + math.exp(-k * (x - t0)))
    return {"name": "Logistic (S 曲线)", "formula": "y = %.3f / (1 + e^(-%.5f·(t-%.2f)))" % (L, k, t0),
            "params": {"L": round(L, 3), "k": round(k, 5), "t0": round(t0, 2)}, "fn": fn}


def fit_piecewise(t, y):
    """连续分段线性（自动选断点）：y = a1·min(t-bp,0) + a2·max(t-bp,0) + c。"""
    best = (float("inf"), None)
    for bp in range(25, len(t) - 25, 2):
        X = [[min(float(x - bp), 0.0), max(float(x - bp), 0.0), 1.0] for x in t]
        beta = ols(X, y)
        if beta is None:
            continue
        pred = [X[i][0] * beta[0] + X[i][1] * beta[1] + beta[2] for i in range(len(t))]
        s = sum((a - p) ** 2 for a, p in zip(y, pred))
        if s < best[0]:
            best = (s, (bp, beta))
    bp, (a1, a2, c) = best[1]
    fn = lambda x: a1 * min(x - bp, 0.0) + a2 * max(x - bp, 0.0) + c
    return {"name": "分段线性（自动断点）",
            "formula": "断点 t=%d（%s）：前段斜率 %.4f / 后段斜率 %.4f" % (
                bp, (START + datetime.timedelta(days=bp)).isoformat(), a1, a2),
            "params": {"breakpoint_day": bp, "breakpoint_date": (START + datetime.timedelta(days=bp)).isoformat(),
                       "slope_before": round(a1, 4), "slope_after": round(a2, 4), "c": round(c, 4)}, "fn": fn}


def main():
    sc = json.load(io.open(os.path.join(DATA, "scorecard-2026-12-23.json"), encoding="utf-8"))
    companies = [c["name"] for c in sc["companies"]]
    cmap = {c["id"]: c["name"] for c in sc["companies"]}
    events = []
    for e in sc["events"]:
        d = parse_date(e["date"])
        if not (START <= d <= END):
            continue
        t = (d - START).days
        net = round(e["points"] - e["penalty"], 4)
        events.append({"t": t, "date": d.isoformat(), "company": cmap.get(e["company"], e["company"]),
                       "cls": e["cls"], "tier": e["tier"], "problem": e["problem"], "net": net})
    events.sort(key=lambda x: (x["t"], x["company"]))

    cum_company = {name: [0.0] * NDAYS for name in companies}
    total = [0.0] * NDAYS
    for e in events:
        cum_company[e["company"]][e["t"]] += e["net"]
        total[e["t"]] += e["net"]
    for i in range(1, NDAYS):
        total[i] += total[i - 1]
        for name in companies:
            cum_company[name][i] += cum_company[name][i - 1]

    daily_inc = [0.0] * NDAYS
    for i in range(NDAYS):
        daily_inc[i] = total[i] - (total[i - 1] if i > 0 else 0.0)
    ma7 = []
    for i in range(NDAYS):
        lo, hi = max(0, i - 3), min(NDAYS, i + 4)
        ma7.append(round(sum(daily_inc[lo:hi]) / (hi - lo), 4))

    ts = list(range(NDAYS))
    y = total
    fits = []
    for f in (fit_linear(ts, y), fit_exp(ts, y), fit_power(ts, y),
              fit_quad(ts, y), fit_logistic(ts, y), fit_piecewise(ts, y)):
        pred = [f["fn"](x) for x in ts]
        m = metrics(y, pred)
        fits.append({k: v for k, v in f.items() if k != "fn"})
        fits[-1].update(m)
        fits[-1]["series"] = [round(v, 3) for v in pred]
        fits[-1]["value_at_end"] = round(f["fn"](NDAYS - 1), 3)
        fits[-1]["value_plus30"] = round(f["fn"](NDAYS - 1 + HORIZON), 3)

    # 按 R² 排序不改变方法展示顺序，另给最佳说明
    best_name = max(fits, key=lambda f: f["r2"])["name"]
    slopes = []
    for c in sc["companies"]:
        name = c["name"]
        beta = ols([[1.0, float(x)] for x in ts], cum_company[name])
        slopes.append({"name": name, "score": c["score"], "share": round(c["score"] / total[-1] * 100, 1),
                       "slope_per_day": round(beta[1], 4), "linear_r2": metrics(
                           cum_company[name], [beta[1] * x + beta[0] for x in ts])["r2"]})

    doc = {
        "meta": {
            "title": "AI 顶级数学能力发展曲线（按天间隔）与多种拟合",
            "generated": "2026-12-30",
            "start_date": START.isoformat(), "end_date": END.isoformat(), "day_count": NDAYS,
            "horizon_days": HORIZON, "events_used": len(events),
            "total_score": round(total[-1], 2), "best_fit": best_name,
            "date_normalization": "完整日期用原值；仅到月份的日期取该月 1 日；t = 距 2026-05-01 的天数。",
            "caveat": "累计分是按事件日期叠加的阶梯函数，非连续物理过程；拟合仅作描述性外推，样本集中爆发于 12 月，指数/幂律外推不确定性极大，不构成预测或权威排名。",
            "source": "data/scorecard-2026-12-23.json（33 条计分事件；含强 BSD T3 与匿名主体 T2.6）",
        },
        "dates": [(START + datetime.timedelta(days=i)).isoformat() for i in range(NDAYS)],
        "total_cum": [round(v, 3) for v in total],
        "daily_inc": daily_inc,
        "inc_ma7": ma7,
        "companies": companies,
        "company_cum": {n: [round(v, 3) for v in cum_company[n]] for n in companies},
        "fits": fits,
        "company_slopes": slopes,
        "events": [{"t": e["t"], "date": e["date"], "company": e["company"], "net": e["net"],
                    "problem": e["problem"]} for e in events],
    }
    out_json = os.path.join(DATA, "growth-curve-2026-12-30.json")
    with io.open(out_json, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    print("wrote", out_json, "| days", NDAYS, "| events", len(events), "| total", total[-1], "| best", best_name)
    for f in fits:
        print("  %-18s R2=%.4f RMSE=%.3f end=%.2f +30d=%.2f | %s" % (
            f["name"], f["r2"], f["rmse"], f["value_at_end"], f["value_plus30"], f["formula"]))
    return doc


if __name__ == "__main__":
    main()
