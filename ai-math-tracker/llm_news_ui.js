/* 全公司数学动态（第 11 标签页 #llmnews）：公司覆盖矩阵 + 防漏筛选 + 卡片/表格视图 + FrontierMath T4 基准图 */
(function () {
  'use strict';
  var CAT_STYLE = {
    '形式化证明工具/开源模型': { bg: 'rgba(16,185,129,.14)', fg: '#059669' },
    '竞赛成绩（口径剔除）': { bg: 'rgba(239,68,68,.13)', fg: '#dc2626' },
    '研究级基准（口径剔除）': { bg: 'rgba(245,158,11,.16)', fg: '#b45309' },
    '开放问题探索（非顶级主口径）': { bg: 'rgba(139,92,246,.14)', fg: '#7c3aed' },
    '已证定理形式化（F 级）': { bg: 'rgba(100,116,139,.16)', fg: '#475569' },
    '专用数学模型/方法': { bg: 'rgba(59,130,246,.14)', fg: '#2563eb' },
    '泛数理推理/周边动态': { bg: 'rgba(6,182,212,.14)', fg: '#0891b2' }
  };

  function byId(id) { return document.getElementById(id); }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt !== undefined) e.textContent = txt; return e; }
  function catBadge(cat) {
    var s = CAT_STYLE[cat] || { bg: 'rgba(100,116,139,.14)', fg: '#64748b' };
    var b = el('span', 'ln-badge', cat);
    b.style.background = s.bg; b.style.color = s.fg;
    return b;
  }

  var view = 'cards';

  function filteredItems(D) {
    var comp = byId('lnCompany').value, cat = byId('lnCat').value, reg = byId('lnRegion').value;
    var q = (byId('lnSearch').value || '').trim().toLowerCase();
    var onlyOpen = byId('lnOnlyOpen').checked, onlyOss = byId('lnOnlyOss').checked;
    return D.items.filter(function (it) {
      if (comp && it.company !== comp) return false;
      if (cat && it.category !== cat) return false;
      if (reg && it.region !== reg) return false;
      if (onlyOpen && it.category !== '开放问题探索（非顶级主口径）') return false;
      if (onlyOss && it.oss.indexOf('开源') === -1) return false;
      if (q) {
        var hay = (it.company + ' ' + it.title + ' ' + it.summary + ' ' + it.category + ' ' + it.oss).toLowerCase();
        if (hay.indexOf(q) === -1) return false;
      }
      return true;
    });
  }

  function renderItems(D) {
    var list = filteredItems(D);
    var cEl = byId('lnCount');
    if (cEl) cEl.textContent = '显示 ' + list.length + ' / ' + D.items.length + ' 条';
    var cards = byId('lnCards'), tw = byId('lnTableWrap');
    if (view === 'cards') {
      cards.style.display = ''; tw.style.display = 'none';
      cards.innerHTML = '';
      list.forEach(function (it) {
        var c = el('div', 'ln-card');
        var head = el('div', 'ln-head');
        head.appendChild(catBadge(it.category));
        head.appendChild(el('span', 'ln-date', it.company + ' · ' + it.date));
        c.appendChild(head);
        c.appendChild(el('div', 'ln-title', it.title));
        c.appendChild(el('p', 'ln-sum', it.summary));
        var rbox = el('div', 'ln-reason');
        rbox.appendChild(el('strong', null, '为何未进顶级主榜：'));
        rbox.appendChild(document.createTextNode(it.exclude_reason));
        c.appendChild(rbox);
        var tags = el('div', 'ln-meta');
        tags.appendChild(el('span', 'ln-mtag', '开放情况：' + it.oss));
        tags.appendChild(el('span', 'ln-mtag', it.status));
        tags.appendChild(el('span', 'ln-mtag', it.top_level));
        c.appendChild(tags);
        var foot = el('div', 'ln-foot');
        it.links.forEach(function (l) {
          var a = el('a', null, l.label + ' ↗');
          a.href = l.url; a.target = '_blank'; a.rel = 'noopener noreferrer';
          foot.appendChild(a);
        });
        foot.appendChild(el('span', 'ln-rel', '关联：' + it.related));
        c.appendChild(foot);
        cards.appendChild(c);
      });
      if (!list.length) cards.appendChild(el('div', 'empty', '没有符合当前筛选条件的记录，点击「重置筛选」查看全部。'));
    } else {
      cards.style.display = 'none'; tw.style.display = '';
      var tb = byId('lnTableBody');
      tb.innerHTML = '';
      list.forEach(function (it) {
        var tr = el('tr');
        tr.appendChild(el('td', null, it.date));
        var tc = el('td'); tc.appendChild(el('strong', null, it.company)); tr.appendChild(tc);
        var tcat = el('td'); tcat.appendChild(catBadge(it.category)); tr.appendChild(tcat);
        var tt = el('td', 'ln-td-title'); tt.appendChild(el('div', null, it.title));
        tt.appendChild(el('div', 'footnote', it.summary.slice(0, 90) + (it.summary.length > 90 ? '…' : ''))); tr.appendChild(tt);
        var trs = el('td', 'ln-td-reason', it.exclude_reason); tr.appendChild(trs);
        var tl = el('td', 'ln-src');
        it.links.forEach(function (l, i) {
          if (i) tl.appendChild(document.createTextNode(' '));
          var a = el('a', null, l.label);
          a.href = l.url; a.target = '_blank'; a.rel = 'noopener noreferrer';
          tl.appendChild(a);
        });
        tr.appendChild(tl);
        tb.appendChild(tr);
      });
    }
  }

  function renderT4Chart(D) {
    if (typeof Chart === 'undefined') return;
    var cv = byId('lnT4Chart');
    if (!cv) return;
    if (cv._chart) cv._chart.destroy();
    var rows = D.companies.filter(function (c) { return c.t4_best !== null && c.t4_best !== undefined && c.name.indexOf('对照') === -1; })
      .sort(function (a, b) { return b.t4_best - a.t4_best; });
    var dark = document.documentElement.getAttribute('data-theme') === 'dark';
    var tick = dark ? '#94a3b8' : '#6b7280';
    var grid = dark ? 'rgba(148,163,184,.14)' : 'rgba(120,120,140,.12)';
    cv._chart = new Chart(cv.getContext('2d'), {
      type: 'bar',
      data: {
        labels: rows.map(function (r) { return r.t4_model.split('（')[0]; }),
        datasets: [{
          label: 'Epoch FrontierMath Tier 4 v2 官方得分（%）',
          data: rows.map(function (r) { return r.t4_best; }),
          backgroundColor: ['#2563eb', '#7c3aed', '#0d9488', '#f59e0b', '#10b981', '#3b82f6', '#8b5cf6', '#ef4444', '#64748b'],
          borderRadius: 6
        }]
      },
      options: {
        indexAxis: 'y', responsive: true, maintainAspectRatio: false, animation: false,
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { afterLabel: function (ctx) { return rows[ctx.dataIndex].company + ' · ' + rows[ctx.dataIndex].t4_model; } } }
        },
        scales: {
          x: { min: 0, max: 105, ticks: { color: tick }, grid: { color: grid } },
          y: { ticks: { color: tick, font: { size: 11 } }, grid: { display: false } }
        }
      }
    });
  }

  function init() {
    var root = byId('llmnews'), node = byId('llmNewsData');
    if (!root || !node || root.dataset.lnInit === '1') return;
    root.dataset.lnInit = '1';
    var D = JSON.parse(node.textContent);

    // KPI
    var kp = byId('lnKpis');
    if (kp) {
      var ossN = D.items.filter(function (i) { return i.oss.indexOf('开源') !== -1; }).length;
      var exclN = D.items.filter(function (i) { return i.category.indexOf('剔除') !== -1; }).length;
      var rows = [
        ['覆盖公司 / 机构', D.meta.company_count + ' 家', '含中外头部 LLM 与数学 AI 初创'],
        ['防漏记录条目', D.items.length + ' 条', '全部附来源链接与不计入原因'],
        ['含开源权重/代码条目', ossN + ' 条', 'Prover / Leanstral / Kimina 等'],
        ['明确因口径剔除条目', exclN + ' 条', '竞赛成绩 + 研究级基准测试']
      ];
      rows.forEach(function (r) {
        var d = el('div', 'gc-kpi');
        d.appendChild(el('div', 'l', r[0])); d.appendChild(el('div', 'n', r[1])); d.appendChild(el('div', 's', r[2]));
        kp.appendChild(d);
      });
    }

    // 公司筛选下拉
    var cSel = byId('lnCompany');
    D.companies.forEach(function (c) {
      var o = el('option', null, c.name + '（' + c.record_count + '）');
      o.value = c.name; cSel.appendChild(o);
    });
    var catSel = byId('lnCat');
    D.categories.forEach(function (cat) {
      var n = (D.meta.cat_counts[cat] || 0);
      var o = el('option', null, cat + '（' + n + '）');
      o.value = cat; catSel.appendChild(o);
    });

    ['lnCompany', 'lnCat', 'lnRegion', 'lnOnlyOpen', 'lnOnlyOss'].forEach(function (id) {
      byId(id).addEventListener('change', function () { renderItems(D); });
    });
    byId('lnSearch').addEventListener('input', function () { renderItems(D); });
    byId('lnReset').addEventListener('click', function () {
      cSel.value = ''; catSel.value = ''; byId('lnRegion').value = ''; byId('lnSearch').value = '';
      byId('lnOnlyOpen').checked = false; byId('lnOnlyOss').checked = false;
      renderItems(D);
    });
    byId('lnViewCards').addEventListener('click', function () {
      view = 'cards'; byId('lnViewCards').classList.add('primary'); byId('lnViewTable').classList.remove('primary'); renderItems(D);
    });
    byId('lnViewTable').addEventListener('click', function () {
      view = 'table'; byId('lnViewTable').classList.add('primary'); byId('lnViewCards').classList.remove('primary'); renderItems(D);
    });

    // 公司覆盖矩阵
    var cb = byId('lnCompanyBody');
    D.companies.forEach(function (c) {
      var tr = el('tr');
      var t0 = el('td'); t0.appendChild(el('strong', null, c.name)); t0.appendChild(el('span', 'v5-sub', c.region)); tr.appendChild(t0);
      tr.appendChild(el('td', 'ln-col-verdict', c.verdict));
      tr.appendChild(el('td', 'ln-col-assets', c.key_assets));
      tr.appendChild(el('td', null, c.open_status));
      tr.appendChild(el('td', 'ln-col-why', c.why_not_main));
      var btnTd = el('td');
      var b = el('button', 'btn', '看 ' + c.record_count + ' 条');
      b.type = 'button';
      b.style.whiteSpace = 'nowrap';
      b.addEventListener('click', function () {
        cSel.value = c.name; catSel.value = ''; renderItems(D);
        byId('lnFilterCard').scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
      btnTd.appendChild(b); tr.appendChild(btnTd);
      cb.appendChild(tr);
    });

    renderItems(D);
    var tbBtn = byId('themeToggle');
    if (tbBtn) tbBtn.addEventListener('click', function () { setTimeout(function () { renderT4Chart(D); }, 30); });
    window.__renderLlmNews = function () { renderT4Chart(D); renderItems(D); };
    renderT4Chart(D);
    document.querySelectorAll('.tab[data-tab="llmnews"]').forEach(function (t) {
      t.addEventListener('click', function () { setTimeout(function () { renderT4Chart(D); }, 0); });
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
