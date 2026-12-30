/* 全站交互增强：主题切换、Hash 路由、表格滚动容器、快捷键、回到顶部、曲线标签页联动 */
(function () {
  'use strict';

  function byId(id) { return document.getElementById(id); }

  function wrapTables() {
    document.querySelectorAll('.panel:not(#special) table').forEach(function (t) {
      var p = t.parentElement;
      if (!p || p.classList.contains('table-scroll')) return;
      var st = window.getComputedStyle(p);
      if (st.overflowX === 'auto' || st.overflowX === 'scroll') return;
      var w = document.createElement('div');
      w.className = 'table-scroll';
      p.insertBefore(w, t);
      w.appendChild(t);
    });
  }

  function applyChartTheme(dark) {
    if (typeof Chart === 'undefined') return;
    Chart.defaults.color = dark ? '#94a3b8' : '#6b7280';
    Chart.defaults.borderColor = dark ? 'rgba(148,163,184,.14)' : 'rgba(120,120,140,.12)';
  }

  function currentDark() { return document.documentElement.getAttribute('data-theme') === 'dark'; }

  function toggleTheme() {
    var dark = !currentDark();
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    try { localStorage.setItem('aimath_theme', dark ? 'dark' : 'light'); } catch (e) {}
    var btn = byId('themeToggle');
    if (btn) btn.textContent = dark ? '☀ 浅色模式' : '☾ 深色模式';
    applyChartTheme(dark);
    var y = window.scrollY;
    var act = document.querySelector('.tab.active');
    if (act && act.getAttribute('data-tab') === 'dash') act.click();
    if (window.__rerenderGrowth) window.__rerenderGrowth();
    if (window.__rerenderLab) window.__rerenderLab();
    window.scrollTo(0, y);
  }

  function activateTab(key, updateHash) {
    var t = document.querySelector('.tab[data-tab="' + key + '"]');
    if (!t) return;
    t.click();
    if (updateHash !== false) {
      try { history.replaceState(null, '', '#' + key); } catch (e) {}
    }
  }

  function bootV16() {
    var dark = false;
    try { dark = localStorage.getItem('aimath_theme') === 'dark'; } catch (e) {}
    if (dark) {
      document.documentElement.setAttribute('data-theme', 'dark');
      var b0 = byId('themeToggle');
      if (b0) b0.textContent = '☀ 浅色模式';
    }
    applyChartTheme(dark);

    var themeBtn = byId('themeToggle');
    if (themeBtn) themeBtn.addEventListener('click', toggleTheme);

    document.querySelectorAll('[data-v16-tab]').forEach(function (b) {
      b.addEventListener('click', function (ev) {
        ev.preventDefault();
        activateTab(b.getAttribute('data-v16-tab'));
      });
    });

    var tabs = Array.prototype.slice.call(document.querySelectorAll('.tab'));
    tabs.forEach(function (t) {
      t.addEventListener('click', function () {
        var k = t.getAttribute('data-tab');
        try { history.replaceState(null, '', '#' + k); } catch (e) {}
        setTimeout(function () {
          wrapTables();
          if (k === 'growth' && window.__rerenderGrowth) window.__rerenderGrowth();
          if (k === 'lab' && window.__rerenderLab) window.__rerenderLab();
        }, 0);
      });
    });

    wrapTables();
    setTimeout(wrapTables, 800);

    // Hash 初始定位（支持 #growth、#lab、#score 等）
    function fromHash() {
      var h = (location.hash || '').replace(/^#/, '');
      if (h && document.querySelector('.tab[data-tab="' + h + '"]')) activateTab(h, false);
    }
    setTimeout(fromHash, 80);

    document.addEventListener('keydown', function (ev) {
      if (!ev.altKey || ev.ctrlKey || ev.metaKey) return;
      var idx = -1;
      if (ev.key >= '1' && ev.key <= '9') idx = parseInt(ev.key, 10) - 1;
      else if (ev.key === '0') idx = 9;
      if (idx >= 0 && tabs[idx]) {
        ev.preventDefault();
        activateTab(tabs[idx].getAttribute('data-tab'));
      }
    });

    var bt = byId('backTop');
    if (bt) {
      window.addEventListener('scroll', function () {
        bt.classList.toggle('show', window.scrollY > 420);
      }, { passive: true });
      bt.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
    }

    window.addEventListener('resize', function () {
      var a = document.querySelector('.panel.active');
      if (!a) return;
      if (a.id === 'growth' && window.__rerenderGrowth) window.__rerenderGrowth();
      if (a.id === 'lab' && window.__rerenderLab) window.__rerenderLab();
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bootV16);
  else bootV16();
})();
