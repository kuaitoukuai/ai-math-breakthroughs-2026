/* ForecastEngine — 顶级数学问题解决「个数」多方法拟合与未来外推引擎（纯 JS，Node 亦可运行） */
(function (global) {
  'use strict';

  var MODELS = [
    { id: 'linear', name: '线性趋势', color: '#3b82f6', desc: 'OLS 拟合累计个数随时间匀速增长，外推锚定当前实际值' },
    { id: 'poisson', name: '泊松速率（窗口均值）', color: '#10b981', desc: '把问题产生视为泊松过程，λ = 窗口净增量 ÷ 窗口天数' },
    { id: 'recent', name: '近期动量（近 30 天速率）', color: '#f59e0b', desc: '取最近 30 天日均净增量 λ 外推，反映最新爆发强度' },
    { id: 'power', name: '幂律增长', color: '#0ea5e9', desc: '拟合 y = a·x^b 的次线性/超线性曲线' },
    { id: 'quad', name: '二次趋势', color: '#8b5cf6', desc: '拟合 y = a·x² + b·x + c，允许加速或减速（负增量截断为 0）' },
    { id: 'logistic', name: 'Logistic 饱和', color: '#ec4899', desc: '拟合带容量上限 L 的 S 曲线，刻画「难题有限、增速收敛」情景' }
  ];

  function solve(A, b) {
    var n = A.length, i, j, c, r;
    var M = [];
    for (i = 0; i < n; i++) M.push(A[i].slice().concat([b[i]]));
    for (c = 0; c < n; c++) {
      var piv = c;
      for (r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[piv][c])) piv = r;
      if (Math.abs(M[piv][c]) < 1e-12) return null;
      var t = M[c]; M[c] = M[piv]; M[piv] = t;
      var d = M[c][c];
      for (j = c; j <= n; j++) M[c][j] /= d;
      for (r = 0; r < n; r++) {
        if (r === c) continue;
        var f = M[r][c];
        for (j = c; j <= n; j++) M[r][j] -= f * M[c][j];
      }
    }
    var out = [];
    for (i = 0; i < n; i++) out.push(M[i][n]);
    return out;
  }

  function ols(X, y) {
    var n = X.length, k = X[0].length, a, b, i;
    var A = [], v = [];
    for (a = 0; a < k; a++) {
      A.push([]);
      for (b = 0; b < k; b++) {
        var s = 0;
        for (i = 0; i < n; i++) s += X[i][a] * X[i][b];
        A[a].push(s);
      }
      var sv = 0;
      for (i = 0; i < n; i++) sv += X[i][a] * y[i];
      v.push(sv);
    }
    return solve(A, v);
  }

  function r2(y, pred) {
    var n = y.length, mean = 0, i;
    for (i = 0; i < n; i++) mean += y[i];
    mean /= n;
    var sse = 0, sst = 0;
    for (i = 0; i < n; i++) { sse += Math.pow(y[i] - pred[i], 2); sst += Math.pow(y[i] - mean, 2); }
    return sst > 0 ? 1 - sse / sst : 1;
  }

  /* 返回每个模型：{id, name, color, desc, r2, evalDelta(H)->ΔN(H), paramText, winFn} */
  function buildModels(y, winDaysTotal) {
    var n = y.length, yEnd = y[n - 1];
    // local index x = 0..n-1
    var xs = [];
    for (var i = 0; i < n; i++) xs.push(i);

    // 1 线性
    var bl = ols(xs.map(function (x) { return [1, x]; }), y) || [0, yEnd / n];
    var predL = xs.map(function (x) { return bl[0] + bl[1] * x; });

    // 4 幂律（对数空间回归 log(y+0.5) 对 log(x+1)）
    var txP = [], tyP = [];
    for (var i = 0; i < n; i++) { txP.push(Math.log(i + 1)); tyP.push(Math.log(y[i] + 0.5)); }
    var bp = ols(txP.map(function (v) { return [1, v]; }), tyP) || [Math.log(0.5), 1];
    var aP = Math.exp(bp[0]), bP = Math.max(0, bp[1]);
    var predP = xs.map(function (x) { return Math.max(0, aP * Math.pow(x + 1, bP) - 0.5); });

    // 5 二次
    var bq = ols(xs.map(function (x) { return [1, x, x * x]; }), y) || [yEnd, 0, 0];
    var predQ = xs.map(function (x) { return Math.max(0, bq[0] + bq[1] * x + bq[2] * x * x); });

    // 6 Logistic（网格 + 坐标细化）
    var ymax = Math.max.apply(null, y);
    var L = 0, kL = 0, t0 = 0;
    if (ymax > 0) {
      var bestS = Infinity;
      var Lm = [1.05, 1.2, 1.5, 2.0, 3.0, 5.0], ks = [0.012, 0.025, 0.045, 0.08, 0.14];
      for (var li = 0; li < Lm.length; li++) {
        for (var ki = 0; ki < ks.length; ki++) {
          var Lc = ymax * Lm[li], kc = ks[ki] * (244 / Math.max(n, 30));
          for (var t0c = n * 0.2; t0c <= n * 1.25; t0c += Math.max(2, Math.floor(n / 12))) {
            var s = 0;
            for (var j = 0; j < n; j++) { var d = y[j] - Lc / (1 + Math.exp(-kc * (j - t0c))); s += d * d; }
            if (s < bestS) { bestS = s; L = Lc; kL = kc; t0 = t0c; }
          }
        }
      }
      var steps = [[0.3 * L, 0.015 * (244 / Math.max(n, 30)), n * 0.08], [0.1 * L, 0.005 * (244 / Math.max(n, 30)), n * 0.03], [0.03 * L, 0.0015 * (244 / Math.max(n, 30)), n * 0.01]];
      for (var si = 0; si < steps.length; si++) {
        var improved = true, guard = 0;
        while (improved && guard < 45) {
          improved = false; guard++;
          var dirs = [[steps[si][0], 0, 0], [-steps[si][0], 0, 0], [0, steps[si][1], 0], [0, -steps[si][1], 0], [0, 0, steps[si][2]], [0, 0, -steps[si][2]]];
          for (var di = 0; di < dirs.length; di++) {
            var nL = L + dirs[di][0], nk = Math.max(kL + dirs[di][1], 1e-4), nt = t0 + dirs[di][2];
            var s2 = 0;
            for (var j2 = 0; j2 < n; j2++) { var e = y[j2] - nL / (1 + Math.exp(-nk * (j2 - nt))); s2 += e * e; }
            if (s2 < bestS) { bestS = s2; L = nL; kL = nk; t0 = nt; improved = true; }
          }
        }
      }
    }
    var predG = L > 0 ? xs.map(function (x) { return L / (1 + Math.exp(-Math.max(-40, Math.min(40, kL * (x - t0))))); }) : xs.map(function () { return yEnd; });

    // 泊松速率参数在外层 forecast() 中按窗口真实净增量计算（窗口前一日累计作为基线）

    var metaMap = {
      linear: {
        r2: r2(y, predL), paramText: '斜率 ' + bl[1].toFixed(4) + ' 个/天',
        delta: function (H) { return Math.max(0, bl[1] * H); },
        curve: function (x) { return bl[0] + bl[1] * x; }
      },
      poisson: {
        r2: null, paramText: '',
        delta: null, curve: null
      },
      recent: {
        r2: null, paramText: '',
        delta: null, curve: null
      },
      power: {
        r2: r2(y, predP), paramText: 'y≈' + aP.toFixed(3) + '·(x+1)^' + bP.toFixed(3),
        delta: function (H) { var v = (aP * Math.pow(n - 1 + H + 1, bP) - 0.5) - (aP * Math.pow(n, bP) - 0.5); return Math.max(0, v); },
        curve: function (x) { return Math.max(0, aP * Math.pow(Math.max(0, x) + 1, bP) - 0.5); }
      },
      quad: {
        r2: r2(y, predQ), paramText: '二次项 a=' + bq[2].toExponential(2),
        delta: function (H) {
          var fEnd = bq[0] + bq[1] * (n - 1) + bq[2] * (n - 1) * (n - 1);
          var fFut = bq[0] + bq[1] * (n - 1 + H) + bq[2] * (n - 1 + H) * (n - 1 + H);
          return Math.max(0, fFut - fEnd);
        },
        curve: function (x) { return Math.max(0, bq[0] + bq[1] * x + bq[2] * x * x); }
      },
      logistic: {
        r2: L > 0 ? r2(y, predG) : null, paramText: '饱和容量 L≈' + L.toFixed(1),
        delta: function (H) { return Math.max(0, L / (1 + Math.exp(-kL * (n - 1 + H - t0))) - L / (1 + Math.exp(-kL * (n - 1 - t0)))); },
        curve: function (x) { return L > 0 ? L / (1 + Math.exp(-Math.max(-40, Math.min(40, kL * (x - t0))))) : yEnd; }
      }
    };
    // 稀疏序列防护：跃迁次数少于 3 或累计 < 3 时，Logistic 容量参数不可识别，返回标记以便剔除而非给出荒谬外推
    var jumps = 0;
    for (var ji = 1; ji < n; ji++) if (y[ji] > y[ji - 1]) jumps++;
    if (jumps < 3 || yEnd < 3) {
      metaMap.logistic.unavailableReason = '有效跃迁仅 ' + jumps + ' 次、累计 ' + yEnd + ' 个，不足以识别 S 曲线饱和参数';
    }
    if (yEnd < 2) {
      metaMap.power.unavailableReason = '累计仅 ' + yEnd + ' 个，幂指数 b 拟合极不稳定';
    }

    return { linear: metaMap.linear, power: metaMap.power, quad: metaMap.quad, logistic: metaMap.logistic, bl: bl, bp: { a: aP, b: bP }, bq: bq, L: L, kL: kL, t0: t0, n: n, yEnd: yEnd };
  }

  /**
   * forecast(yFull, winDays, horizons) -> 预测结果
   * yFull: 自 start_date 起全长累计序列（0..243）；winDays 控制拟合窗口天数（0/244 = 全部）
   */
  function forecast(yFull, winDays, horizons) {
    var totalN = yFull.length;
    var n = (winDays && winDays < totalN) ? winDays : totalN;
    var s = totalN - n; // 窗口起始下标
    var yWin = yFull.slice(s);
    var yEnd = yFull[totalN - 1];
    var yPrev = s > 0 ? yFull[s - 1] : 0; // 窗口前一日累计
    var winDelta = Math.max(0, yEnd - yPrev);

    var base = buildModels(yWin, n);
    // 补齐两个泊松速率模型
    var lamAll = winDelta / n;
    var days30 = Math.min(30, n);
    var y30Prev = yFull[totalN - 1 - days30];
    var winDelta30 = Math.max(0, yEnd - y30Prev);
    var lam30 = winDelta30 / days30;

    var fnMap = {
      linear: { r2: base.linear.r2, paramText: base.linear.paramText,
        delta: base.linear.delta,
        curveAt: function (off) { return base.linear.curve(n - 1 + off); } },
      poisson: { r2: null, paramText: 'λ = ' + winDelta + ' ÷ ' + n + ' = ' + lamAll.toFixed(4) + ' 个/天',
        delta: function (H) { return lamAll * H; },
        curveAt: function (off) { return yFull[s] + lamAll * Math.max(0, off); } },
      recent: { r2: null, paramText: '近 ' + days30 + ' 天净增 ' + winDelta30 + ' 个 → λ = ' + lam30.toFixed(4) + ' 个/天',
        delta: function (H) { return lam30 * H; },
        curveAt: function (off) { return yFull[s] + lam30 * Math.max(0, off); } },
      power: { r2: base.power.r2, paramText: base.power.paramText,
        delta: base.power.delta, unavailable: base.power.unavailableReason,
        curveAt: function (off) { return base.power.curve(n - 1 + off); } },
      quad: { r2: base.quad.r2, paramText: base.quad.paramText,
        delta: base.quad.delta,
        curveAt: function (off) { return base.quad.curve(n - 1 + off); } },
      logistic: { r2: base.logistic.r2, paramText: base.logistic.paramText,
        delta: base.logistic.delta, unavailable: base.logistic.unavailableReason,
        curveAt: function (off) { return base.logistic.curve(n - 1 + off); } }
    };

    var outByH = {};
    horizons.forEach(function (H) {
      var models = [], excluded = [];
      MODELS.forEach(function (m) {
        var f = fnMap[m.id];
        if (f.unavailable) { excluded.push({ id: m.id, name: m.name, reason: f.unavailable }); return; }
        var d = Math.max(0, f.delta(H));
        models.push({
          id: m.id, name: m.name, color: m.color, desc: m.desc, paramText: f.paramText,
          r2: f.r2 === null ? null : Math.round(f.r2 * 1000) / 1000,
          delta: Math.round(d * 100) / 100,
          total: Math.round((yEnd + d) * 100) / 100
        });
      });
      var ds = models.map(function (m) { return m.delta; }).sort(function (a, b) { return a - b; });
      var median = medianOf(ds);
      median = Math.round(median * 100) / 100;
      var pi = poissonInterval(median);
      outByH[H] = {
        horizon: H, current: yEnd,
        medianDelta: median,
        medianTotal: Math.round((yEnd + median) * 100) / 100,
        minDelta: ds[0], maxDelta: ds[ds.length - 1],
        q25Delta: Math.round(quantile(ds, 0.25) * 100) / 100,
        q75Delta: Math.round(quantile(ds, 0.75) * 100) / 100,
        pi95Low: pi[0], pi95High: pi[1],
        models: models, excluded: excluded
      };
    });

    // 曲线序列（0..maxH 天）：历史部分用实际累计，未来部分各模型以「实际当前值 + 模型自当前点起的增量」锚定衔接
    var maxH = Math.max.apply(null, horizons);
    var offsets = [];
    for (var h = 0; h <= maxH; h++) offsets.push(h);
    var curves = {};
    MODELS.forEach(function (m) {
      var f = fnMap[m.id];
      if (f.unavailable) return; // 稀疏主体未启用模型不画外推线
      curves[m.id] = offsets.map(function (h) {
        var v;
        if (m.id === 'poisson') v = yEnd + lamAll * h;
        else if (m.id === 'recent') v = yEnd + lam30 * h;
        else v = yEnd + (f.curveAt(h) - f.curveAt(0));
        return Math.round(Math.max(0, v) * 100) / 100;
      });
    });
    return { byH: outByH, yEnd: yEnd, curves: curves, offsets: offsets, lamAll: lamAll, lam30: lam30, winDays: n };
  }

  function medianOf(sorted) {
    var ds = sorted.slice().sort(function (a, b) { return a - b; });
    if (!ds.length) return 0;
    return ds.length % 2 ? ds[(ds.length - 1) / 2] : (ds[ds.length / 2 - 1] + ds[ds.length / 2]) / 2;
  }

  /* 自下而上汇总：对每家公司独立拟合得到的结果聚合为「总体」。
     - 综合期望增量 = 各公司中位数之和（表格行间严格可加）；
     - 泊松 95% 区间：独立泊松过程叠加仍为泊松（均值相加），故区间由总期望直接计算；
     - 6 模型明细行 = 各公司同模型增量之和（逐模型严格可加）。 */
  function aggregateBottomUp(coResults, H) {
    var first = coResults[0].byH[H];
    var medSum = 0, curSum = 0, q25Sum = 0, q75Sum = 0;
    coResults.forEach(function (r) {
      var b = r.byH[H];
      medSum += b.medianDelta; curSum += b.current;
      q25Sum += b.q25Delta; q75Sum += b.q75Delta;
    });
    medSum = Math.round(medSum * 100) / 100;
    curSum = Math.round(curSum * 100) / 100;
    var pi = poissonInterval(medSum);
    var models = MODELS.map(function (m) {
      var ds = [];
      coResults.forEach(function (r) {
        r.byH[H].models.forEach(function (mm) { if (mm.id === m.id) ds.push(mm.delta); });
      });
      var sum = ds.reduce(function (a, b) { return a + b; }, 0);
      return {
        id: m.id, name: m.name, color: m.color, desc: m.desc,
        paramText: '各公司该模型外推之和（含稀疏主体可能未启用）',
        r2: null, delta: Math.round(sum * 100) / 100, total: Math.round((curSum + sum) * 100) / 100
      };
    });
    var allD = models.map(function (m) { return m.delta; }).sort(function (a, b) { return a - b; });
    return {
      horizon: H, current: curSum,
      medianDelta: medSum, medianTotal: Math.round((curSum + medSum) * 100) / 100,
      minDelta: Math.round(Math.min.apply(null, models.map(function (m) { return m.delta; })) * 100) / 100,
      maxDelta: Math.round(Math.max.apply(null, models.map(function (m) { return m.delta; })) * 100) / 100,
      q25Delta: Math.round(q25Sum * 100) / 100, q75Delta: Math.round(q75Sum * 100) / 100,
      pi95Low: pi[0], pi95High: pi[1], models: models, excluded: [], aggregated: true
    };
  }

  function aggregateCurves(coResults, maxH) {
    var offsets = coResults[0].offsets.filter(function (o) { return o <= maxH; });
    var out = {};
    MODELS.forEach(function (m) {
      out[m.id] = offsets.map(function (_, idx) {
        var s = 0;
        coResults.forEach(function (r) { if (r.curves[m.id]) s += r.curves[m.id][idx]; });
        return Math.round(s * 100) / 100;
      });
    });
    return out;
  }

  function quantile(sorted, q) {
    if (!sorted.length) return 0;
    var pos = (sorted.length - 1) * q;
    var lo = Math.floor(pos), hi = Math.ceil(pos);
    if (lo === hi) return sorted[lo];
    return sorted[lo] + (sorted[hi] - sorted[lo]) * (pos - lo);
  }

  /* Poisson(μ) 的 95% 概率区间（含期望个数 μ 时发生个数 K 的最可能范围） */
  function poissonInterval(mu) {
    mu = Math.max(0.0001, mu);
    var maxK = Math.max(60, Math.ceil(mu * 8 + 40));
    var p = Math.exp(-mu), cum = p;
    var lo = null, hi = null;
    if (cum >= 0.025) lo = 0;
    for (var k = 1; k <= maxK; k++) {
      p *= mu / k;
      cum += p;
      if (lo === null && cum >= 0.025) lo = k;
      if (hi === null && cum >= 0.975) { hi = k; break; }
    }
    if (lo === null) lo = 0;
    if (hi === null) hi = Math.ceil(mu + 3 * Math.sqrt(mu));
    return [lo, hi];
  }

  var api = { MODELS: MODELS, forecast: forecast, aggregateBottomUp: aggregateBottomUp,
              aggregateCurves: aggregateCurves, poissonInterval: poissonInterval };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  global.ForecastEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);
