/* GrowthEngine — 纯 JS 曲线拟合引擎（与 build_growth_curve.py 同算法 + AIC/BIC/调整 R²/残差重采样带） */
(function (global) {
  'use strict';

  function solve(A, b) {
    var n = A.length, i, j, c, r;
    var M = [];
    for (i = 0; i < n; i++) { M.push(A[i].slice().concat([b[i]])); }
    for (c = 0; c < n; c++) {
      var piv = c;
      for (r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[piv][c])) piv = r;
      if (Math.abs(M[piv][c]) < 1e-12) return null;
      var tmp = M[c]; M[c] = M[piv]; M[piv] = tmp;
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

  function calcMetrics(y, pred, k) {
    var n = y.length, mean = 0, i;
    for (i = 0; i < n; i++) mean += y[i];
    mean /= n;
    var sse = 0, sst = 0;
    for (i = 0; i < n; i++) {
      var e = y[i] - pred[i];
      sse += e * e;
      var d = y[i] - mean;
      sst += d * d;
    }
    var r2 = sst > 0 ? 1 - sse / sst : 1;
    var adj = (n - k - 1 > 0) ? 1 - (1 - r2) * (n - 1) / (n - k - 1) : r2;
    var mae = 0;
    for (i = 0; i < n; i++) mae += Math.abs(y[i] - pred[i]);
    mae /= n;
    var safeSse = Math.max(sse, 1e-9);
    var aic = n * Math.log(safeSse / n) + 2 * k;
    var bic = n * Math.log(safeSse / n) + k * Math.log(n);
    return {
      r2: round4(r2), adjR2: round4(adj), rmse: round4(Math.sqrt(sse / n)),
      mae: round4(mae), aic: round2(aic), bic: round2(bic)
    };
  }

  function round2(x) { return Math.round(x * 100) / 100; }
  function round4(x) { return Math.round(x * 10000) / 10000; }

  var COLORS = {
    linear: '#3b82f6', exp: '#ef4444', power: '#10b981',
    quad: '#f59e0b', logistic: '#8b5cf6', piecewise: '#06b6d4'
  };

  function addResult(id, name, formula, params, k, fn, t, y) {
    var pred = t.map(fn);
    var m = calcMetrics(y, pred, k);
    var res = {
      id: id, name: name, color: COLORS[id] || '#64748b',
      formula: formula, params: params, k: k, fn: fn, series: pred
    };
    for (var key in m) res[key] = m[key];
    return res;
  }

  function fitLinear(t, y) {
    var beta = ols(t.map(function (x) { return [1, x]; }), y);
    var a = beta[1], b = beta[0];
    var fn = function (x) { return a * x + b; };
    return addResult('linear', '线性', 'y = ' + a.toFixed(4) + '·t ' + (b >= 0 ? '+ ' : '− ') + Math.abs(b).toFixed(4),
      { slope: round4(a), intercept: round4(b) }, 2, fn, t, y);
  }

  function fitQuad(t, y) {
    var beta = ols(t.map(function (x) { return [1, x, x * x]; }), y);
    var c = beta[0], b = beta[1], a = beta[2];
    var fn = function (x) { return a * x * x + b * x + c; };
    return addResult('quad', '二次多项式', 'y = ' + a.toFixed(6) + '·t² ' + (b >= 0 ? '+ ' : '− ') + Math.abs(b).toFixed(4) + '·t + ' + c.toFixed(4),
      { a: a, b: b, c: c }, 3, fn, t, y);
  }

  function fitExp(t, y) {
    var tx = [], ly = [];
    for (var i = 0; i < t.length; i++) if (y[i] > 0) { tx.push(t[i]); ly.push(Math.log(y[i])); }
    if (tx.length < 3) return null;
    var beta = ols(tx.map(function (x) { return [1, x]; }), ly);
    if (!beta) return null;
    var b = beta[1], a = Math.exp(beta[0]);
    var fn = function (x) { return a * Math.exp(Math.max(-50, Math.min(50, b * x))); };
    return addResult('exp', '指数', 'y = ' + a.toFixed(4) + '·e^(' + b.toFixed(5) + '·t)',
      { a: round4(a), b: round4(b * 100000) / 100000 }, 2, fn, t, y);
  }

  function fitPower(t, y) {
    var tx = [], ly = [];
    for (var i = 0; i < t.length; i++) if (t[i] >= 1 && y[i] > 0) { tx.push(t[i]); ly.push(Math.log(y[i])); }
    if (tx.length < 3) return null;
    var beta = ols(tx.map(function (x) { return [1, Math.log(x)]; }), ly);
    if (!beta) return null;
    var b = beta[1], a = Math.exp(beta[0]);
    var fn = function (x) { return a * Math.pow(Math.max(x, 1e-9), b); };
    return addResult('power', '幂律', 'y = ' + a.toFixed(4) + '·t^' + b.toFixed(4),
      { a: round4(a), b: round4(b) }, 2, fn, t, y);
  }

  function fitLogistic(t, y) {
    var ymax = Math.max.apply(null, y);
    if (ymax <= 0 || t.length < 6) return null;
    var tmin = t[0], tmax = t[t.length - 1], span = Math.max(tmax - tmin, 10);
    var t0min = tmin - span * 0.2, t0max = tmax + span * 0.4;
    var bestS = Infinity, L = 0, k = 0, t0 = 0;
    var Lmult = [1.05, 1.2, 1.5, 2.0, 3.0, 5.0];
    var kBase = [12, 20, 30, 45, 65, 90, 130]; // 相对全周期 244 天缩放
    var li, ki, ti;
    for (li = 0; li < Lmult.length; li++) {
      var Lc = ymax * Lmult[li];
      for (ki = 0; ki < kBase.length; ki++) {
        var kc = (kBase[ki] / 1000) * (244 / Math.max(span, 30));
        for (ti = 0; ti <= 20; ti++) {
          var t0c = t0min + (t0max - t0min) * (ti / 20);
          var s = 0;
          for (var j = 0; j < t.length; j++) {
            var v = Lc / (1 + Math.exp(-kc * (t[j] - t0c)));
            var e = y[j] - v; s += e * e;
          }
          if (s < bestS) { bestS = s; L = Lc; k = kc; t0 = t0c; }
        }
      }
    }
    var steps = [[0.3 * L, 0.02 * (244 / Math.max(span, 30)), (t0max - t0min) * 0.06],
                 [0.1 * L, 0.006 * (244 / Math.max(span, 30)), (t0max - t0min) * 0.02],
                 [0.03 * L, 0.002 * (244 / Math.max(span, 30)), (t0max - t0min) * 0.008]];
    for (var si = 0; si < steps.length; si++) {
      var sL = steps[si][0], sk = steps[si][1], st0 = steps[si][2], improved = true, guard = 0;
      while (improved && guard < 60) {
        improved = false; guard++;
        var dirs = [[sL, 0, 0], [-sL, 0, 0], [0, sk, 0], [0, -sk, 0], [0, 0, st0], [0, 0, -st0]];
        for (var di = 0; di < dirs.length; di++) {
          var nL = L + dirs[di][0], nk = Math.max(k + dirs[di][1], 1e-4), nt0 = t0 + dirs[di][2];
          var s2 = 0;
          for (var j2 = 0; j2 < t.length; j2++) {
            var v2 = nL / (1 + Math.exp(-nk * (t[j2] - nt0)));
            var e2 = y[j2] - v2; s2 += e2 * e2;
          }
          if (s2 < bestS) { bestS = s2; L = nL; k = nk; t0 = nt0; improved = true; }
        }
      }
    }
    var fn = function (x) { return L / (1 + Math.exp(-Math.max(-50, Math.min(50, k * (x - t0))))); };
    return addResult('logistic', 'Logistic (S 曲线)', 'y = ' + L.toFixed(3) + ' / (1 + e^(−' + k.toFixed(5) + '·(t − ' + t0.toFixed(2) + ')))',
      { L: round2(L), k: Math.round(k * 100000) / 100000, t0: round2(t0) }, 3, fn, t, y);
  }

  function fitPiecewise(t, y, startMs) {
    if (t.length < 12) return null;
    var tmin = t[0], tmax = t[t.length - 1];
    var span = tmax - tmin;
    var margin = Math.min(25, Math.floor(span * 0.15));
    var bestS = Infinity, bestBp = null, bestBeta = null;
    for (var bp = tmin + margin; bp <= tmax - margin; bp += 2) {
      var X = t.map(function (x) { return [Math.min(x - bp, 0), Math.max(x - bp, 0), 1]; });
      var beta = ols(X, y);
      if (!beta) continue;
      var s = 0;
      for (var i = 0; i < t.length; i++) {
        var p = X[i][0] * beta[0] + X[i][1] * beta[1] + beta[2];
        var e = y[i] - p; s += e * e;
      }
      if (s < bestS) { bestS = s; bestBp = bp; bestBeta = beta; }
    }
    if (bestBp === null) return fitLinear(t, y);
    var a1 = bestBeta[0], a2 = bestBeta[1], c = bestBeta[2];
    var fn = function (x) { return a1 * Math.min(x - bestBp, 0) + a2 * Math.max(x - bestBp, 0) + c; };
    var bpDate = startMs ? fmtDate(new Date(startMs + bestBp * 86400000)) : '';
    var formula = '断点 ' + (bpDate ? bpDate + ' ' : '') + '(t=' + bestBp + ')：前段 ' + a1.toFixed(4) + ' → 后段 ' + a2.toFixed(4);
    var res = addResult('piecewise', '分段线性（自动断点）', formula,
      { breakpoint_day: bestBp, breakpoint_date: bpDate, slope_before: round4(a1), slope_after: round4(a2), c: round4(c) }, 4, fn, t, y);
    return res;
  }

  function fitAll(t, y, startMs) {
    var out = [fitLinear(t, y), fitExp(t, y), fitPower(t, y), fitQuad(t, y), fitLogistic(t, y), fitPiecewise(t, y, startMs)];
    return out.filter(function (f) { return f !== null; });
  }

  function fmtDate(d) {
    var m = String(d.getUTCMonth() + 1), day = String(d.getUTCDate());
    return d.getUTCFullYear() + '-' + (m.length < 2 ? '0' : '') + m + '-' + (day.length < 2 ? '0' : '') + day;
  }

  /* 残差重采样 95% 波动带（块长 7 天的移动块 bootstrap，保留阶梯自相关） */
  function bootstrapBand(bestFit, t, y, lastT, horizon, B, seed) {
    B = B || 400;
    var n = t.length, res = [];
    for (var i = 0; i < n; i++) res.push(y[i] - bestFit.fn(t[i]));
    var rngState = (seed || 20261230) >>> 0;
    function rand() { rngState = (rngState * 1664525 + 1013904223) >>> 0; return rngState / 4294967296; }
    var block = 7, pts = [];
    for (var h = 1; h <= horizon; h++) pts.push(lastT + h);
    var cols = pts.map(function () { return []; });
    for (var b = 0; b < B; b++) {
      var simRes = [], pos = 0;
      while (pos < n + horizon) {
        var start = Math.floor(rand() * Math.max(1, n - block));
        for (var k = 0; k < block; k++) simRes.push(res[(start + k) % n]);
        pos += block;
      }
      for (var j = 0; j < pts.length; j++) {
        var base = bestFit.fn(pts[j]);
        var v = base + simRes[n + j];
        if (y[n - 1] >= 0 && bestFit.id !== 'linear') v = Math.max(0, v);
        cols[j].push(v);
      }
    }
    var lo = [], hi = [], mid = [];
    for (var c = 0; c < cols.length; c++) {
      cols[c].sort(function (a, b) { return a - b; });
      lo.push(round2(cols[c][Math.floor(cols[c].length * 0.025)]));
      hi.push(round2(cols[c][Math.floor(cols[c].length * 0.975)]));
      mid.push(round2(bestFit.fn(pts[c])));
    }
    return { lo: lo, hi: hi, mid: mid };
  }

  var api = { fitAll: fitAll, fitLinear: fitLinear, fitQuad: fitQuad, fitExp: fitExp, fitPower: fitPower,
              fitLogistic: fitLogistic, fitPiecewise: fitPiecewise, bootstrapBand: bootstrapBand,
              COLORS: COLORS, fmtDate: fmtDate };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  global.GrowthEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);
