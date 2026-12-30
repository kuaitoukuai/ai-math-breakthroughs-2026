/* 解题数预测标签页（#forecast）：多方法拟合各公司与总体个数，外推 1 个月 / 1 季度 / 半年 / 1 年 */
(function () {
  'use strict';

  var HORIZONS = [7, 30, 90, 180, 365];
  var COLORS_CO = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#06b6d4'];

  function byId(id) { return document.getElementById(id); }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt !== undefined) e.textContent = txt; return e; }
  function fmt(x) { return (Math.round(x * 100) / 100).toString(); }
  function fmt1(x) { return (Math.round(x * 10) / 10).toString(); }

  function mkChart(id, cfg) {
    var c = byId(id);
    if (!c || typeof Chart === 'undefined') return;
    if (c._chart && c._chart.destroy) c._chart.destroy();
    c._chart = new Chart(c.getContext('2d'), cfg);
  }

  function themeScales() {
    var dark = document.documentElement.getAttribute('data-theme') === 'dark';
    var tick = dark ? '#94a3b8' : '#6b7280', grid = dark ? 'rgba(148,163,184,.12)' : 'rgba(120,120,140,.12)';
    return {
      x: { ticks: { color: tick, maxTicksLimit: 12, maxRotation: 35 }, grid: { color: grid } },
      y: { beginAtZero: true, ticks: { color: tick }, grid: { color: grid } }
    };
  }

  function addDaysIso(baseIso, days) {
    var t = Date.parse(baseIso + 'T00:00:00Z') + days * 86400000;
    return ForecastEngine.fmtDate ? ForecastEngine.fmtDate(new Date(t)) : new Date(t).toISOString().slice(0, 10);
  }

  function computeAll(D, scope, winDays, selectedIds) {
    var H = HORIZONS;
    var coRes = {};
    selectedIds.forEach(function (cid) {
      coRes[cid] = ForecastEngine.forecast(D.series[scope].companies[cid], winDays, H);
    });
    var arr = selectedIds.map(function (cid) { return coRes[cid]; });
    var agg = { byH: {} };
    H.forEach(function (h) { agg.byH[h] = ForecastEngine.aggregateBottomUp(arr, h); });
    agg.yEnd = selectedIds.reduce(function (s, cid) { return s + D.series[scope].companies[cid][D.meta.day_count - 1]; }, 0);
    agg.curves = ForecastEngine.aggregateCurves(arr, 365);
    // 合并各公司 lam 参数仅供描述
    agg.lamAll = selectedIds.reduce(function (s, cid) { return s + coRes[cid].lamAll; }, 0);
    agg.lam30 = selectedIds.reduce(function (s, cid) { return s + coRes[cid].lam30; }, 0);
    return { co: coRes, total: agg };
  }

  function init() {
    var root = byId('forecast'), node = byId('forecastData');
    if (!root || !node || root.dataset.fcInit === '1') return;
    var D = JSON.parse(node.textContent);
    if (typeof ForecastEngine === 'undefined') return;
    root.dataset.fcInit = '1';

    // 初始化主体勾选
    var chipBox = byId('fcCoChips');
    D.companies.forEach(function (c, i) {
      var lab = el('label', 'fc-co-chip');
      var cb = document.createElement('input');
      cb.type = 'checkbox'; cb.checked = true; cb.value = c.id; cb.className = 'fc-co-cb';
      cb.addEventListener('change', renderAll);
      lab.appendChild(cb);
      var dot = el('span', 'fc-dot'); dot.style.background = COLORS_CO[i % COLORS_CO.length];
      lab.appendChild(dot);
      lab.appendChild(document.createTextNode(c.name));
      chipBox.appendChild(lab);
    });

    var subSel = byId('fcDetailSubject');
    var o0 = el('option', null, '总体（勾选主体自下而上汇总）'); o0.value = '__total';
    subSel.appendChild(o0);
    D.companies.forEach(function (c) {
      var o = el('option', null, c.name); o.value = c.id; subSel.appendChild(o);
    });

    ['fcScope', 'fcWindow', 'fcDetailSubject'].forEach(function (id) {
      byId(id).addEventListener('change', renderAll);
    });

    function getSelIds() {
      return Array.prototype.slice.call(document.querySelectorAll('.fc-co-cb:checked')).map(function (cb) { return cb.value; });
    }

    function renderAll() {
      var scope = byId('fcScope').value;
      var winDays = parseInt(byId('fcWindow').value, 10) || 0;
      var selIds = getSelIds();
      if (!selIds.length) {
        byId('fcSummaryBody').innerHTML = '<tr><td colspan="8" style="text-align:center;color:#dc2626">请至少勾选一个主体</td></tr>';
        byId('fcHeadline').innerHTML = '';
        return;
      }
      var R = computeAll(D, scope, winDays, selIds);
      var startIso = D.meta.start_date, endIso = D.meta.end_date;
      var sLabel = D.meta.scopes_label[scope];

      var info = byId('fcWindowInfo');
      if (info) {
        info.textContent = '当前统计口径：' + sLabel + '；拟合窗口：' + (winDays ? '近 ' + winDays + ' 天' : '全部 ' + D.meta.day_count + ' 天') +
          '（' + (winDays ? addDaysIso(endIso, -(winDays - 1)) : startIso) + ' ~ ' + endIso + '）；计入 ' + selIds.length + ' 个主体。当前合计 ' + R.total.yEnd + ' 个。';
      }

      // 1) 汇总矩阵（总体 + 各主体）
      var tbody = byId('fcSummaryBody');
      tbody.innerHTML = '';
      function addRow(name, cur, byH, isTotal, cidKey) {
        var tr = el('tr', isTotal ? 'fc-total-row' : '');
        var t0 = el('td');
        t0.appendChild(el('strong', null, name));
        tr.appendChild(t0);
        tr.appendChild(el('td', 'fc-num-strong', String(cur)));
        [30, 90, 180, 365].forEach(function (h) {
          var b = byH[h];
          var td1 = el('td');
          td1.appendChild(el('strong', null, fmt(b.medianDelta)));
          td1.appendChild(el('span', 'v5-sub', '模型 ' + fmt(b.minDelta) + '~' + fmt(b.maxDelta)));
          td1.appendChild(el('span', 'v5-sub', '区间 ' + b.pi95Low + '~' + b.pi95High));
          tr.appendChild(td1);
          if (h === 30 || h === 90) {
            tr.appendChild(el('td', 'fc-tot-cell', fmt(b.medianTotal)));
          }
        });
        tbody.appendChild(tr);
      }
      addRow('总体（勾选主体合计）', R.total.yEnd, R.total.byH, true);
      selIds.forEach(function (cid) {
        var nm = (D.companies.filter(function (c) { return c.id === cid; })[0] || {}).name || cid;
        addRow(nm, R.co[cid].yEnd, R.co[cid].byH, false);
      });

      // 2) 4 张时间尺度大字卡（30 / 90 / 180 / 365）
      var hl = byId('fcHeadline');
      hl.innerHTML = '';
      [[30, '未来 1 个月（30 天）'], [90, '未来 1 个季度（90 天）'], [180, '未来半年（180 天）'], [365, '未来 1 年（365 天）']].forEach(function (item, idx) {
        var H = item[0], b = R.total.byH[H];
        var card = el('div', 'fc-horizon-card');
        card.appendChild(el('div', 'l', item[1]));
        card.appendChild(el('div', 'big', fmt(b.medianDelta) + ' 个'));
        card.appendChild(el('div', 'pi', '95% 概率区间：' + b.pi95Low + ' ~ ' + b.pi95High + ' 个'));
        card.appendChild(el('div', 'sub2', '到期累计预计约 ' + fmt(b.medianTotal) + ' 个（当前 ' + b.current + ' 个）'));
        // 各公司贡献占比条
        var bar = el('div', 'fc-share-bar');
        var totalMed = b.medianDelta || 1;
        var legendParts = [];
        selIds.forEach(function (cid, j) {
          var v = R.co[cid].byH[H].medianDelta;
          var pct = Math.max(0, v / totalMed * 100);
          if (pct > 0) {
            var seg = el('div');
            seg.style.width = pct + '%'; seg.style.background = COLORS_CO[D.companies.findIndex(function (c) { return c.id === cid; }) % COLORS_CO.length];
            seg.title = (D.companies.filter(function (c) { return c.id === cid; })[0].name) + ': ' + fmt(v);
            bar.appendChild(seg);
          }
        });
        card.appendChild(bar);
        // 文字列出前两名贡献者
        var rank = selIds.map(function (cid) {
          var nm = D.companies.filter(function (c) { return c.id === cid; })[0].name;
          return [nm, R.co[cid].byH[H].medianDelta];
        }).sort(function (a, b) { return b[1] - a[1]; });
        var topTxt = rank.slice(0, 2).map(function (r) { return r[0] + ' ' + fmt(r[1]); }).join(' · ');
        card.appendChild(el('div', 'top2', '主要贡献：' + topTxt));
        hl.appendChild(card);
      });

      // 3) 方法明细表（所选主体）
      var subKey = byId('fcDetailSubject').value;
      var detailTarget;
      if (subKey === '__total') {
        detailTarget = { byH: R.total.byH, yEnd: R.total.yEnd };
      } else if (R.co[subKey]) {
        detailTarget = R.co[subKey];
      } else {
        detailTarget = R.total;
      }
      var dtb = byId('fcDetailBody');
      dtb.innerHTML = '';
      // 按 model id 汇总各 horizon
      var modelOrder = ForecastEngine.MODELS;
      modelOrder.forEach(function (m) {
        var tr = el('tr');
        var nameTd = el('td');
        var dot = el('span', 'fc-dot'); dot.style.background = m.color; dot.style.display = 'inline-block'; dot.style.marginRight = '6px';
        nameTd.appendChild(dot); nameTd.appendChild(el('strong', null, m.name));
        tr.appendChild(nameTd);
        var p30 = detailTarget.byH[30];
        var sampleModel = null;
        [30, 90, 180, 365].forEach(function (h) {
          var mm = detailTarget.byH[h].models.filter(function (x) { return x.id === m.id; })[0];
          if (mm && !sampleModel) sampleModel = mm;
        });
        var exclReason = null;
        [30, 90, 180, 365].forEach(function (h) {
          detailTarget.byH[h].excluded.forEach(function (ex) { if (ex.id === m.id) exclReason = ex.reason; });
        });
        tr.appendChild(el('td', 'fc-param-td', sampleModel ? (sampleModel.paramText || m.desc) : (exclReason || '该主体不适用')));
        tr.appendChild(el('td', null, sampleModel && sampleModel.r2 !== null ? sampleModel.r2.toFixed(3) : '—'));
        [30, 90, 180, 365].forEach(function (h) {
          var mm = detailTarget.byH[h].models.filter(function (x) { return x.id === m.id; })[0];
          var td = el('td');
          if (mm) {
            td.appendChild(el('strong', null, fmt(mm.delta)));
            td.appendChild(el('span', 'v5-sub', '累计 ' + fmt(mm.total)));
          } else {
            td.textContent = '—';
            td.style.color = '#9ca3af';
          }
          tr.appendChild(td);
        });
        if (exclReason) tr.classList.add('fc-excl-row');
        dtb.appendChild(tr);
      });
      // 综合参考行
      var trs = el('tr', 'fc-total-row');
      trs.appendChild(el('td')).appendChild(el('strong', null, '综合参考（有效模型中位数）'));
      trs.appendChild(el('td', 'fc-param-td', '单主体取各模型中位数；总体取各公司中位数之和（严格可加）'));
      trs.appendChild(el('td', null, '—'));
      [30, 90, 180, 365].forEach(function (h) {
        var b = detailTarget.byH[h];
        var td = el('td');
        td.appendChild(el('strong', null, fmt(b.medianDelta)));
        td.appendChild(el('span', 'v5-sub', '95% 区间 ' + b.pi95Low + '~' + b.pi95High));
        trs.appendChild(td);
      });
      dtb.appendChild(trs);

      // 4) 四张图表
      var sc = themeScales();
      // 图 1：各主体 30 天 vs 90 天
      mkChart('fcBarChart', {
        type: 'bar',
        data: {
          labels: ['总体'].concat(selIds.map(function (cid) { return D.companies.filter(function (c) { return c.id === cid; })[0].name; })),
          datasets: [
            { label: '未来 1 个月（30 天）新增期望', data: [R.total.byH[30].medianDelta].concat(selIds.map(function (cid) { return R.co[cid].byH[30].medianDelta; })), backgroundColor: '#3b82f6', borderRadius: 5 },
            { label: '未来 1 季度（90 天）新增期望', data: [R.total.byH[90].medianDelta].concat(selIds.map(function (cid) { return R.co[cid].byH[90].medianDelta; })), backgroundColor: '#10b981', borderRadius: 5 }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          plugins: { legend: { position: 'bottom' } },
          scales: { x: sc.x, y: Object.assign({}, sc.y, { title: { display: true, text: '新增个数（期望）', color: sc.x.ticks.color } }) } }
      });

      // 图 2：历史阶梯 + 未来 90 天各模型外推曲线（所选主体）
      var subRes = subKey === '__total' ? R.total : (R.co[subKey] || R.total);
      var histArr = [];
      if (subKey === '__total') {
        for (var i = 0; i < D.meta.day_count; i++) {
          histArr.push(selIds.reduce(function (s, cid) { return s + D.series[scope].companies[cid][i]; }, 0));
        }
      } else {
        histArr = D.series[scope].companies[subKey].slice();
      }
      var labels2 = D.dates.slice();
      for (var h = 1; h <= 90; h++) labels2.push(addDaysIso(endIso, h));
      var ds2 = [{
        label: '历史实际累计', data: histArr.concat(new Array(90).fill(null)),
        borderColor: '#111827', backgroundColor: 'rgba(17,24,39,.07)', borderWidth: 2.8, stepped: true, pointRadius: 0, fill: true, order: 10
      }];
      Object.keys(subRes.curves).forEach(function (mid) {
        var meta = ForecastEngine.MODELS.filter(function (m) { return m.id === mid; })[0];
        if (!meta) return;
        var fut = subRes.curves[mid]; // 长度 maxH+1（index 0 为当前）
        // 衔接在历史最后一点：取 fut[1..90]
        var histPart = new Array(D.meta.day_count - 1).fill(null);
        var point = [histArr[histArr.length - 1]].concat(fut.slice(1, 91));
        ds2.push({
          label: meta.name + ' 外推', data: histPart.concat(point),
          borderColor: meta.color, borderWidth: 1.8, borderDash: [6, 4], pointRadius: 0, tension: .15, order: 5
        });
      });
      mkChart('fcCurveChart', {
        type: 'line', data: { labels: labels2, datasets: ds2 },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          interaction: { mode: 'index', intersect: false },
          plugins: { legend: { position: 'bottom' } },
          scales: { x: sc.x, y: Object.assign({}, sc.y, { title: { display: true, text: '累计个数', color: sc.x.ticks.color } }) } }
      });

      // 图 3：不同预测跨度（7, 14, 30, 60, 90, 120, 180, 270, 365）多方法分化
      var spanList = [7, 14, 30, 60, 90, 120, 180, 270, 365];
      var spanSeries = subKey === '__total' ? histArr : D.series[scope].companies[subKey];
      var spanRes = ForecastEngine.forecast(spanSeries, winDays, spanList);
      mkChart('fcHorizonChart', {
        type: 'line', data: { labels: spanList.map(function (x) { return x + ' 天'; }), datasets: ForecastEngine.MODELS.map(function (m) {
          var pts = spanList.map(function (H) {
            var mm = spanRes.byH[H].models.filter(function (x) { return x.id === m.id; })[0];
            return mm ? mm.delta : null;
          });
          return { label: m.name, data: pts, borderColor: m.color, borderWidth: 2, pointRadius: 2.5, tension: .2, spanGaps: false };
        }) },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          plugins: { legend: { position: 'bottom' } },
          scales: { x: sc.x, y: Object.assign({}, sc.y, { title: { display: true, text: '未来该跨度新增期望个数', color: sc.x.ticks.color } }) } }
      });

      // 图 4：三种计数口径对比（30 天 / 90 天，当前窗口）
      var scopeLabels = ['净宣称（剔 T0）', '全部宣称（含 T0）', '高置信核验（≥T2.5）'];
      var scopeKeys = ['net', 'all', 'high'];
      var d30s = [], d90s = [];
      scopeKeys.forEach(function (sk) {
        if (subKey === '__total') {
          var ids = selIds;
          var coList = ids.map(function (cid) { return ForecastEngine.forecast(D.series[sk].companies[cid], winDays, [30, 90]); });
          var t30 = ForecastEngine.aggregateBottomUp(coList, 30).medianDelta;
          var t90 = ForecastEngine.aggregateBottomUp(coList, 90).medianDelta;
          d30s.push(t30); d90s.push(t90);
        } else {
          var rr = ForecastEngine.forecast(D.series[sk].companies[subKey], winDays, [30, 90]);
          d30s.push(rr.byH[30].medianDelta); d90s.push(rr.byH[90].medianDelta);
        }
      });
      mkChart('fcScopeCompareChart', {
        type: 'bar',
        data: { labels: scopeLabels, datasets: [
          { label: '未来 30 天新增期望', data: d30s, backgroundColor: '#6366f1', borderRadius: 5 },
          { label: '未来 90 天新增期望', data: d90s, backgroundColor: '#0ea5e9', borderRadius: 5 }
        ] },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          plugins: { legend: { position: 'bottom' } },
          scales: { x: sc.x, y: Object.assign({}, sc.y, { title: { display: true, text: '新增个数（期望）', color: sc.x.ticks.color } }) } }
      });

      // 5) 动态文字总结
      var note = byId('fcAutoNote');
      if (note) {
        var t30b = R.total.byH[30], t90b = R.total.byH[90];
        note.innerHTML = '';
        note.appendChild(el('strong', null, '自动解读：'));
        note.appendChild(document.createTextNode(
          '在「' + sLabel + '」、当前窗口下，勾选主体合计当前共 ' + R.total.yEnd + ' 个：未来 1 个月预计新增约 ' +
          fmt1(t30b.medianDelta) + ' 个（95% 概率区间 ' + t30b.pi95Low + '~' + t30b.pi95High + ' 个），未来 1 个季度预计新增约 ' +
          fmt1(t90b.medianDelta) + ' 个（95% 概率区间 ' + t90b.pi95Low + '~' + t90b.pi95High + ' 个）。切换上方「拟合窗口」可观察敏感性：短窗口（近 60/90 天）会更多计入 12 月集中爆发，预测显著偏高；全窗口则平滑了早期低产阶段。'
        ));
      }
    }

    window.__renderForecast = renderAll;
    renderAll();
    var thBtn = byId('themeToggle');
    if (thBtn) thBtn.addEventListener('click', function () { setTimeout(renderAll, 30); });
    // 标签栏超宽时让激活标签自动滚入视野（支持 Hash 直达 #forecast 时自动定位）
    document.querySelectorAll('.tab').forEach(function (t) {
      t.addEventListener('click', function () {
        setTimeout(function () {
          try { t.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' }); } catch (e) {}
        }, 30);
      });
    });
    document.querySelectorAll('.tab[data-tab="forecast"]').forEach(function (t) {
      t.addEventListener('click', function () { setTimeout(renderAll, 0); });
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
