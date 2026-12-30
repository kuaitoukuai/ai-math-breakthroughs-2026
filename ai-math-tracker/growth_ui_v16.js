/* 发展曲线（第 9 标签页）与拟合实验室（第 10 标签页 / 独立页）交互控制 */
(function () {
  'use strict';

  function loadG() {
    var n = document.getElementById('growthData');
    return n ? JSON.parse(n.textContent) : null;
  }
  function byId(id) { return document.getElementById(id); }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt !== undefined) e.textContent = txt; return e; }
  function mkChart(id, cfg) {
    var c = byId(id);
    if (!c || typeof Chart === 'undefined') return null;
    if (c._chart && c._chart.destroy) c._chart.destroy();
    c._chart = new Chart(c.getContext('2d'), cfg);
    return c._chart;
  }
  function themeTicks() {
    var dark = document.documentElement.getAttribute('data-theme') === 'dark';
    return { tick: dark ? '#9ca3af' : '#6b7280', grid: dark ? 'rgba(148,163,184,.12)' : 'rgba(120,120,140,.12)' };
  }
  function commonScales() {
    var th = themeTicks();
    return {
      x: { ticks: { color: th.tick, maxTicksLimit: 12, maxRotation: 35 }, grid: { color: th.grid } },
      y: { beginAtZero: true, ticks: { color: th.tick }, grid: { color: th.grid } }
    };
  }
  function parseT(iso, startMs) { return Math.round((Date.parse(iso + 'T00:00:00Z') - startMs) / 86400000); }

  function renderModelChips(boxId, models, state, onChange) {
    var box = byId(boxId);
    if (!box) return;
    box.innerHTML = '';
    models.forEach(function (m) {
      var chip = el('button', 'model-chip' + (state[m.id] !== false ? ' on' : ''));
      chip.type = 'button';
      var dot = el('span', 'dot');
      dot.style.background = m.color;
      chip.appendChild(dot);
      chip.appendChild(document.createTextNode(m.name));
      chip.addEventListener('click', function () {
        state[m.id] = state[m.id] === false;
        chip.classList.toggle('on', state[m.id] !== false);
        onChange();
      });
      box.appendChild(chip);
    });
  }

  function windowSlice(n, days, startMs, endMs, allDates) {
    if (startMs != null && endMs != null) {
      var s = 0, e = n - 1;
      for (var i = 0; i < allDates.length; i++) {
        var t = parseT(allDates[i], Date.parse(allDates[0] + 'T00:00:00Z'));
        var d0 = Math.round((startMs - Date.parse(allDates[0] + 'T00:00:00Z')) / 86400000);
        var d1 = Math.round((endMs - Date.parse(allDates[0] + 'T00:00:00Z')) / 86400000);
        if (t < d0) s = i + 1;
        if (t <= d1) e = i;
      }
      s = Math.max(0, Math.min(s, n - 1));
      e = Math.max(s, Math.min(e, n - 1));
      return { s: s, e: e };
    }
    var count = Math.min(n, days || n);
    return { s: n - count, e: n - 1 };
  }

  /* ================= 第 9 标签页：发展曲线 ================= */
  function initGrowthSection() {
    var root = byId('growth');
    if (!root || root.dataset.v16Init === '1') return;
    var G = loadG();
    if (!G || typeof GrowthEngine === 'undefined') return;
    root.dataset.v16Init = '1';

    var startMs = Date.parse(G.meta.start_date + 'T00:00:00Z');
    var allT = G.dates.map(function (d) { return parseT(d, startMs); });
    var modelsMeta = GrowthEngine.fitAll(allT, G.total_cum, startMs);
    var mState = {};
    modelsMeta.forEach(function (m) { mState[m.id] = true; });
    var ctrl = { days: 0 };

    renderModelChips('gcModelToggles', modelsMeta, mState, renderAll);

    var sel = byId('gcWindow');
    if (sel) sel.addEventListener('change', function () { ctrl.days = parseInt(sel.value, 10) || 0; renderAll(); });
    var cbF = byId('gcShowForecast');
    if (cbF) cbF.addEventListener('change', renderAll);
    var cbE = byId('gcShowEvents');
    if (cbE) cbE.addEventListener('change', renderAll);

    function renderAll() {
      var days = ctrl.days || G.meta.day_count;
      var w = windowSlice(G.dates.length, days);
      var t = allT.slice(w.s, w.e + 1);
      var y = G.total_cum.slice(w.s, w.e + 1);
      var labels = G.dates.slice(w.s, w.e + 1);
      var fits = GrowthEngine.fitAll(t, y, startMs);
      var best = fits.slice().sort(function (a, b) { return b.r2 - a.r2; })[0];
      var showF = cbF ? cbF.checked : true;
      var H = G.meta.horizon_days || 30;
      var lastT = t[t.length - 1];
      var fLabels = labels.slice();
      if (showF) {
        for (var h = 1; h <= H; h++) fLabels.push(GrowthEngine.fmtDate(new Date(startMs + (lastT + h) * 86400000)));
      }
      var pad = function (arr) { return arr.concat(new Array(fLabels.length - arr.length).fill(null)); };

      var showE = cbE ? cbE.checked : false;
      var evPoints = [];
      if (showE) {
        G.events.forEach(function (ev) {
          if (ev.t >= t[0] && ev.t <= lastT) {
            evPoints.push({ x: G.dates[ev.t], y: G.total_cum[ev.t], r: Math.max(3, Math.min(11, ev.net * 1.4)), info: ev });
          }
        });
      }

      var datasets = [{
        label: '实际累计总分', data: pad(y), borderColor: '#111827', backgroundColor: 'rgba(17,24,39,.07)',
        borderWidth: 2.8, pointRadius: 0, stepped: true, fill: true, order: 20
      }];
      if (showF && best) {
        var band = GrowthEngine.bootstrapBand(best, t, y, lastT, H, 400);
        var loData = y.concat(band.lo), hiData = y.concat(band.hi);
        datasets.push({ label: '95% 波动带下限', data: loData, borderColor: 'transparent', pointRadius: 0, fill: false, order: 1 });
        datasets.push({ label: best.name + ' 95% 波动带', data: hiData, borderColor: 'transparent', backgroundColor: 'rgba(6,182,212,.14)', pointRadius: 0, fill: '-1', order: 2 });
      }
      fits.forEach(function (f) {
        if (mState[f.id] === false) return;
        var arr = showF ? f.series.map(function (v) { return Math.round(v * 100) / 100; }).concat(
          Array.from({ length: H }, function (_, k) { return Math.round(f.fn(lastT + k + 1) * 100) / 100; })) : f.series.map(function (v) { return Math.round(v * 100) / 100; });
        datasets.push({
          label: f.name + ' (R²=' + f.r2 + ')', data: arr, borderColor: f.color,
          borderWidth: 2, borderDash: [7, 4], pointRadius: 0, tension: .15, fill: false, order: 5
        });
      });
      if (showE) {
        datasets.push({ type: 'scatter', label: '计分事件', data: evPoints, pointRadius: evPoints.map(function (p) { return p.r; }),
          backgroundColor: 'rgba(220,38,38,.75)', borderColor: '#fff', borderWidth: 1, order: 3 });
      }

      var sc = commonScales();
      mkChart('gcMainChart', {
        type: 'line', data: { labels: fLabels, datasets: datasets },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          interaction: { mode: 'nearest', intersect: false },
          plugins: { legend: { position: 'bottom', labels: { filter: function (it) { return it.text.indexOf('波动带下限') === -1; } } },
            tooltip: { callbacks: { label: function (ctx) {
              if (ctx.dataset.type === 'scatter' && ctx.raw && ctx.raw.info) return ctx.raw.info.company + ' +' + ctx.raw.info.net + ' · ' + ctx.raw.info.problem;
              return ctx.dataset.label + ': ' + (ctx.parsed.y == null ? '—' : ctx.parsed.y);
            } } } },
          scales: { x: sc.x, y: Object.assign({}, sc.y, { title: { display: true, text: '累计得分', color: sc.x.ticks.color } }) } }
      });

      mkChart('gcCompanyChart', {
        type: 'line', data: { labels: labels, datasets: G.companies.map(function (name, i) {
          var cols = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#06b6d4'];
          return { label: name, data: G.company_cum[name].slice(w.s, w.e + 1), borderColor: cols[i % cols.length],
            borderWidth: 2.2, pointRadius: 0, stepped: true, fill: false };
        }) },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          interaction: { mode: 'index', intersect: false },
          plugins: { legend: { position: 'bottom' } },
          scales: { x: sc.x, y: Object.assign({}, sc.y, { title: { display: true, text: '累计得分', color: sc.x.ticks.color } }) } }
      });

      mkChart('gcIncChart', {
        type: 'bar', data: { labels: labels, datasets: [
          { label: '当日净增分', data: G.daily_inc.slice(w.s, w.e + 1), backgroundColor: 'rgba(59,130,246,.42)', borderWidth: 0, order: 2 },
          { label: '7 日移动平均（平滑）', data: G.inc_ma7.slice(w.s, w.e + 1), type: 'line', borderColor: '#ef4444', borderWidth: 2.4, pointRadius: 0, tension: .3, fill: false, order: 1 }
        ] },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          plugins: { legend: { position: 'bottom' } },
          scales: { x: sc.x, y: Object.assign({}, sc.y, { beginAtZero: false }) } }
      });

      var sortedFits = fits.slice().sort(function (a, b) { return b.r2 - a.r2; });
      mkChart('gcCompareChart', {
        type: 'bar', data: { labels: sortedFits.map(function (f) { return f.name; }), datasets: [
          { label: 'R²（越高越好）', data: sortedFits.map(function (f) { return f.r2; }), backgroundColor: sortedFits.map(function (f) { return f.color + 'cc'; }), borderRadius: 6 },
          { label: '调整 R²', data: sortedFits.map(function (f) { return f.adjR2; }), backgroundColor: 'rgba(148,163,184,.45)', borderRadius: 6 }
        ] },
        options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false, animation: false,
          plugins: { legend: { position: 'bottom' } },
          scales: { x: Object.assign({}, sc.x, { min: -0.2, max: 1.05 }), y: { ticks: { color: sc.y.ticks.color }, grid: { display: false } } } }
      });

      var kEl = byId('gcKpis');
      if (kEl) {
        var netWin = Math.round((y[y.length - 1] - (w.s > 0 ? G.total_cum[w.s - 1] : 0)) * 100) / 100;
        var items = [
          ['窗口跨度', t.length + ' 天', G.dates[w.s] + ' ~ ' + G.dates[w.e]],
          ['窗口末累计总分', String(Math.round(y[y.length - 1] * 100) / 100), '主榜 33 条计分事件累计'],
          ['窗口内净增分', '+' + netWin, '含被撤回扣分抵减'],
          ['最佳拟合（R²）', best.r2.toFixed(4), best.name]
        ];
        kEl.innerHTML = '';
        items.forEach(function (it) {
          var d = el('div', 'gc-kpi');
          d.appendChild(el('div', 'l', it[0]));
          d.appendChild(el('div', 'n', it[1]));
          d.appendChild(el('div', 's', it[2]));
          kEl.appendChild(d);
        });
      }

      var tb = byId('gcFitBody');
      if (tb) {
        tb.innerHTML = '';
        fits.forEach(function (f) {
          var tr = el('tr', f.id === best.id ? 'row-best' : '');
          var nameTd = el('td');
          nameTd.appendChild(el('strong', null, f.name));
          if (f.id === best.id) nameTd.appendChild(el('span', 'best-badge', '最佳'));
          tr.appendChild(nameTd);
          var vals = [f.formula, f.r2, f.adjR2, f.rmse, f.mae, f.aic, Math.round(y[y.length - 1] * 100) / 100, Math.round(f.fn(lastT + H) * 100) / 100];
          vals.forEach(function (v) { tr.appendChild(el('td', null, String(v))); });
          tb.appendChild(tr);
        });
      }

      var sb = byId('gcSlopeBody');
      if (sb) {
        sb.innerHTML = '';
        G.companies.forEach(function (name) {
          var cy = G.company_cum[name].slice(w.s, w.e + 1);
          var fl = GrowthEngine.fitLinear(t, cy);
          var share = (cy[cy.length - 1] / y[y.length - 1] * 100).toFixed(1);
          var tr = el('tr');
          [name, Math.round(cy[cy.length - 1] * 100) / 100, share + '%', fl.params.slope, fl.r2].forEach(function (v) { tr.appendChild(el('td', null, String(v))); });
          sb.appendChild(tr);
        });
      }

      var meta = byId('gcMeta');
      if (meta) meta.textContent = '口径：' + G.meta.date_normalization + ' 当前窗口 ' + G.dates[w.s] + ' ~ ' + G.dates[w.e] + ' 实时前端拟合（切换窗口或勾选模型即时重算）。最佳模型「' + best.name + '」的 95% 波动带来自 7 天块长残差重采样（B=400），仅描述历史残差尺度，不构成预测保证。';
    }

    window.__rerenderGrowth = renderAll;
    renderAll();
  }

  /* ================= 第 10 标签页 / 独立页：拟合实验室 ================= */
  function initLabSection(rootEl) {
    var root = rootEl || byId('lab');
    if (!root || root.dataset.v16Init === '1') return;
    var G = loadG();
    if (!G || typeof GrowthEngine === 'undefined') return;
    root.dataset.v16Init = '1';

    var startMs = Date.parse(G.meta.start_date + 'T00:00:00Z');
    var allT = G.dates.map(function (d) { return parseT(d, startMs); });
    var modelsMeta = GrowthEngine.fitAll(allT, G.total_cum, startMs);
    var mState = {};
    modelsMeta.forEach(function (m) { mState[m.id] = true; });
    var ctrl = { days: 0, startMs: null, endMs: null, horizon: 30 };

    var seriesSel = byId('lbSeries');
    if (seriesSel && seriesSel.options.length === 1) {
      var opts = [['total', '主榜累计总分（全部 5 主体）'], ['count', '累计计分事件条数']];
      G.companies.forEach(function (n) { opts.push(['company:' + n, n + ' 累计得分']); });
      opts.push(['inc', '当日新增净分（日序列）']);
      seriesSel.innerHTML = '';
      opts.forEach(function (o) { var op = el('option', null, o[1]); op.value = o[0]; seriesSel.appendChild(op); });
    }

    renderModelChips('lbModelToggles', modelsMeta, mState, renderAll);

    function readWindow() {
      ctrl.days = seriesSel ? 0 : 0;
      var wSel = byId('lbWindow');
      var v = wSel ? wSel.value : 'all';
      if (v === 'custom') {
        var s = byId('lbStart').value, e = byId('lbEnd').value;
        ctrl.startMs = s ? Date.parse(s + 'T00:00:00Z') : null;
        ctrl.endMs = e ? Date.parse(e + 'T00:00:00Z') : null;
      } else {
        ctrl.startMs = ctrl.endMs = null;
        ctrl.days = v === 'all' ? 0 : parseInt(v, 10);
      }
      var h = byId('lbHorizon');
      if (h) { ctrl.horizon = parseInt(h.value, 10) || 0; var hv = byId('lbHorizonVal'); if (hv) hv.textContent = ctrl.horizon + ' 天'; }
    }

    ['lbSeries', 'lbWindow', 'lbStart', 'lbEnd', 'lbHorizon'].forEach(function (id) {
      var n = byId(id);
      if (n) n.addEventListener('input', function () { readWindow(); renderAll(); });
    });

    function seriesData(key) {
      if (key === 'count') {
        var cnt = [], c = 0;
        G.events.forEach(function () {});
        var evT = G.events.map(function (e) { return e.t; });
        for (var i = 0; i < allT.length; i++) {
          while (evT.length && evT[0] === i) { c++; evT.shift(); }
          cnt.push(c);
        }
        return { y: cnt, label: '累计计分事件条数', integer: true };
      }
      if (key.indexOf('company:') === 0) {
        var n = key.slice(8);
        return { y: G.company_cum[n] || G.total_cum, label: n + ' 累计得分', integer: false };
      }
      if (key === 'inc') return { y: G.daily_inc.slice(), label: '当日新增净分', integer: false };
      return { y: G.total_cum.slice(), label: '主榜累计总分', integer: false };
    }

    function renderAll() {
      if (!seriesSel) return;
      var sd = seriesData(seriesSel.value);
      var w = windowSlice(G.dates.length, ctrl.days, ctrl.startMs, ctrl.endMs, G.dates);
      var t = allT.slice(w.s, w.e + 1);
      var y = sd.y.slice(w.s, w.e + 1);
      var labels = G.dates.slice(w.s, w.e + 1);
      var fits = GrowthEngine.fitAll(t, y, startMs);
      if (!fits.length) return;
      var best = fits.slice().sort(function (a, b) { return a.aic - b.aic || b.r2 - a.r2; })[0];
      var byR2 = fits.slice().sort(function (a, b) { return b.r2 - a.r2; })[0];
      var H = ctrl.horizon, lastT = t[t.length - 1];
      var fLabels = labels.slice();
      for (var h = 1; h <= H; h++) fLabels.push(GrowthEngine.fmtDate(new Date(startMs + (lastT + h) * 86400000)));
      var pad = function (arr) { return arr.concat(new Array(fLabels.length - arr.length).fill(null)); };
      var sc = commonScales();

      var datasets = [{
        label: sd.label + '（实际）', data: pad(y),
        borderColor: '#111827', backgroundColor: 'rgba(17,24,39,.06)', borderWidth: 2.6,
        pointRadius: 0, stepped: seriesSel.value !== 'inc', fill: true, order: 20
      }];
      var bandBest = fits.filter(function (f) { return f.id === best.id; })[0] || best;
      if (H > 0 && bandBest) {
        var band = GrowthEngine.bootstrapBand(bandBest, t, y, lastT, H, 400, 12345);
        datasets.push({ label: '下限', data: y.concat(band.lo), borderColor: 'transparent', pointRadius: 0, order: 1 });
        datasets.push({ label: best.name + ' 95% 波动带', data: y.concat(band.hi), borderColor: 'transparent', backgroundColor: 'rgba(59,130,246,.14)', pointRadius: 0, fill: '-1', order: 2 });
      }
      fits.forEach(function (f) {
        if (mState[f.id] === false) return;
        var arr = f.series.concat(Array.from({ length: H }, function (_, k) { return f.fn(lastT + k + 1); })).map(function (v) { return Math.round(v * 100) / 100; });
        datasets.push({ label: f.name + ' (R²=' + f.r2 + ')', data: arr, borderColor: f.color, borderWidth: 2, borderDash: [7, 4], pointRadius: 0, tension: .15, order: 5 });
      });

      mkChart('lbMainChart', {
        type: 'line', data: { labels: fLabels, datasets: datasets },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          interaction: { mode: 'nearest', intersect: false },
          plugins: { legend: { position: 'bottom', labels: { filter: function (it) { return it.text !== '下限'; } } } },
          scales: { x: sc.x, y: sc.y } }
      });

      var resid = y.map(function (v, i) { return Math.round((v - best.fn(t[i])) * 1000) / 1000; });
      mkChart('lbResidChart', {
        type: 'bar', data: { labels: labels, datasets: [{ label: '残差（实际 − ' + best.name + '）', data: resid, backgroundColor: resid.map(function (v) { return v >= 0 ? 'rgba(16,185,129,.55)' : 'rgba(239,68,68,.55)'; }) }] },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          plugins: { legend: { position: 'bottom' } },
          scales: { x: sc.x, y: Object.assign({}, sc.y, { beginAtZero: false }) } }
      });

      var sortedR2 = fits.slice().sort(function (a, b) { return a.r2 - b.r2; });
      mkChart('lbCompareChart', {
        type: 'bar', data: { labels: sortedR2.map(function (f) { return f.name; }), datasets: [{ label: 'R²', data: sortedR2.map(function (f) { return f.r2; }), backgroundColor: sortedR2.map(function (f) { return f.color + 'cc'; }), borderRadius: 6 }] },
        options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false, animation: false,
          plugins: { legend: { display: false } },
          scales: { x: Object.assign({}, sc.x, { min: -0.2, max: 1.05 }), y: { ticks: { color: sc.y.ticks.color }, grid: { display: false } } } }
      });

      var note = byId('lbBestNote');
      if (note) {
        note.innerHTML = '';
        note.appendChild(el('strong', null, '按 AIC 最优：' + best.name + '　'));
        note.appendChild(el('span', 'pill', 'AIC ' + best.aic));
        note.appendChild(el('span', 'pill', 'R² ' + best.r2));
        note.appendChild(el('div', 'lb-formula', best.formula));
        note.appendChild(el('div', 'footnote', '窗口：' + G.dates[w.s] + ' ~ ' + G.dates[w.e] + '（' + t.length + ' 天）。按 R² 最优为「' + byR2.name + '」（R²=' + byR2.r2 + '）。外推 ' + H + ' 天仅作描述性参考，波动带为历史残差重采样范围，不代表未来必然落在此区间。'));
      }

      var tb = byId('lbTableBody');
      if (tb) {
        tb.innerHTML = '';
        fits.slice().sort(function (a, b) { return a.aic - b.aic; }).forEach(function (f, idx) {
          var tr = el('tr', idx === 0 ? 'row-best' : '');
          var c0 = el('td');
          c0.appendChild(el('strong', null, '#' + (idx + 1) + ' ' + f.name));
          tr.appendChild(c0);
          [f.r2, f.adjR2, f.rmse, f.mae, f.aic, f.bic, Math.round(f.fn(lastT + H) * 100) / 100, f.formula].forEach(function (v) {
            tr.appendChild(el('td', null, String(v)));
          });
          tb.appendChild(tr);
        });
      }
    }

    window.__rerenderLab = renderAll;
    renderAll();
  }

  function initAll() {
    initGrowthSection();
    initLabSection();
    // 独立页面若直接内嵌 lab 容器（非 #lab id），也可显式调用 initLabSection(root)
  }

  window.GrowthTabsUI = { initGrowth: initGrowthSection, initLab: initLabSection, initAll: initAll };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initAll);
  else initAll();
})();
