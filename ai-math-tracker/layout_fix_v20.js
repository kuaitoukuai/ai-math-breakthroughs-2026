/* v2.13.2 表格自适应全览列宽与模式切换、消息卡片序号徽标 */
(function () {
  'use strict';

  var CONFIG = {
    dataTable: {
      widths: [4, 8, 8.5, 5, 19.5, 9.5, 7.5, 8.5, 24.5, 5],
      btnWrapId: 'listModeWrap'
    },
    claimsTable: {
      widths: [4.5, 6.5, 5.5, 10, 17.5, 4, 12.5, 8, 21.5, 10],
      btnWrapId: 'claimsModeWrap'
    },
    unsolvedTable: {
      widths: [4, 6, 6, 13, 7, 9, 12, 16, 8, 7, 12],
      btnWrapId: 'unsolvedModeWrap'
    },
    scoreTable: {
      widths: [5, 10, 6, 6, 5, 5.5, 5.5, 5.5, 6, 5, 40],
      btnWrapId: null
    }
  };

  function setColgroup(table, widths) {
    var ths = table.querySelectorAll('thead th');
    if (!ths.length || (widths && widths.length !== ths.length)) {
      if (widths) widths = null;
    }
    var cg = table.querySelector('colgroup');
    if (!cg) {
      cg = document.createElement('colgroup');
      table.insertBefore(cg, table.firstChild);
    }
    cg.innerHTML = '';
    for (var i = 0; i < ths.length; i++) {
      var col = document.createElement('col');
      if (widths) col.style.width = widths[i] + '%';
      else {
        var eq = widthsEqual(ths.length);
        if (!ths._eq) {
          // 等分或由表头宽度属性决定
        }
      }
      if (!widths) {
        var eqPct = (100 / ths.length).toFixed(3);
        // 给最后一列更多空间的通用回退
        col.style.width = (i === ths.length - 1 && ths.length > 6) ? '24%' : eqPct + '%';
      }
      cg.appendChild(col);
    }
    if (!widths && ths.length > 6) {
      // 重算非末列平分剩余 76%
      var rest = (76 / (ths.length - 1)).toFixed(3);
      var cols = cg.querySelectorAll('col');
      for (var j = 0; j < cols.length - 1; j++) cols[j].style.width = rest + '%';
    }
  }
  function widthsEqual(n) { return 100 / n; }

  function applyFitMode(id) {
    var table = document.getElementById(id);
    if (!table) return;
    var cfg = CONFIG[id] || {};
    table.classList.remove('wide-mode');
    table.classList.add('fit-table');
    setColgroup(table, cfg.widths);
    var wrap = cfg.btnWrapId && document.getElementById(cfg.btnWrapId);
    if (wrap) {
      wrap.querySelectorAll('.ms-btn').forEach(function (b) {
        b.classList.toggle('active', b.getAttribute('data-mode') === 'fit');
      });
    }
  }

  function applyWideMode(id) {
    var table = document.getElementById(id);
    if (!table) return;
    table.classList.remove('fit-table');
    table.classList.add('wide-mode');
    var cg = table.querySelector('colgroup');
    if (cg) cg.innerHTML = '';
    var cfg = CONFIG[id] || {};
    var wrap = cfg.btnWrapId && document.getElementById(cfg.btnWrapId);
    if (wrap) {
      wrap.querySelectorAll('.ms-btn').forEach(function (b) {
        b.classList.toggle('active', b.getAttribute('data-mode') === 'wide');
      });
    }
  }

  function buildSwitch(id, parentToolbar) {
    var cfg = CONFIG[id] || {};
    var boxId = cfg.btnWrapId || (id + 'ModeWrap');
    if (!parentToolbar || document.getElementById(boxId)) return;
    var box = document.createElement('span');
    box.className = 'mode-switch-wrap';
    box.id = boxId;
    var b1 = document.createElement('button');
    b1.type = 'button'; b1.className = 'ms-btn active'; b1.textContent = '自适应全览'; b1.setAttribute('data-mode', 'fit');
    b1.title = '所有列在页面宽度内换行完整显示，无需左右滑动';
    var b2 = document.createElement('button');
    b2.type = 'button'; b2.className = 'ms-btn'; b2.textContent = '宽表横滚'; b2.setAttribute('data-mode', 'wide');
    b2.title = '宽表单行显示，可左右滑动查看';
    b1.addEventListener('click', function () { applyFitMode(id); });
    b2.addEventListener('click', function () { applyWideMode(id); });
    box.appendChild(b1); box.appendChild(b2);
    var pill = parentToolbar.querySelector('.pill');
    if (pill) parentToolbar.insertBefore(box, pill);
    else parentToolbar.appendChild(box);
  }

  function tagNewsCards() {
    [['newsMath', 1], ['newsEcon', 1]].forEach(function (pair) {
      var box = document.getElementById(pair[0]);
      if (!box) return;
      var cards = box.querySelectorAll('.news-card');
      cards.forEach(function (c, idx) {
        var nt = c.querySelector('.nt');
        if (!nt) return;
        var badge = nt.querySelector('.news-seq-badge');
        if (!badge) {
          badge = document.createElement('span');
          badge.className = 'news-seq-badge';
          nt.insertBefore(badge, nt.firstChild);
        }
        var isAihot = c.querySelector('.nl a[href*="aihot.news"]') !== null;
        badge.textContent = '#' + String(idx + 1);
        badge.title = (pair[0] === 'newsMath' ? '数学来源第 ' : '经济来源第 ') + (idx + 1) + ' 条';
      });
    });
  }

  function tagDataAndClaimsSeq() {
    // 确保排序/筛选后序号单元格样式一致（序号单元格由渲染函数生成，这里补 class）
    document.querySelectorAll('#claimsBody tr').forEach(function (tr) {
      var first = tr.firstElementChild;
      if (first && !first.classList.contains('v5-q')) first.classList.add('seq-cell');
    });
    document.querySelectorAll('#tbody tr').forEach(function (tr) {
      var first = tr.firstElementChild;
      if (first && tr.children.length > 3) first.classList.add('seq-cell');
    });
    document.querySelectorAll('#unsolvedBody tr').forEach(function (tr) {
      var first = tr.firstElementChild;
      if (first && tr.children.length > 5) first.classList.add('seq-cell');
    });
  }

  function applyOthersFit() {
    // 能力榜明细表、其他表统一防裁切换行
    document.querySelectorAll('#score .sc-ev table, #rBoard table, #score table').forEach(function (t) {
      if (t.id === 'scoreTable') return;
      if (!t.classList.contains('fit-table')) {
        t.classList.add('fit-table');
        setColgroup(t, null);
      }
    });
  }

  function initAll() {
    // 1. 按钮开关
    ['dataTable', 'claimsTable', 'unsolvedTable'].forEach(function (id) {
      var t = document.getElementById(id);
      if (t) buildSwitch(id, t.closest('.panel').querySelector('.toolbar'));
      applyFitMode(id);
    });
    applyFitMode('scoreTable');
    applyOthersFit();
    tagNewsCards();
    tagDataAndClaimsSeq();

    // 监听表格内容变动自动补 class（轻量防抖）
    var timer = null;
    function scheduleFix() {
      clearTimeout(timer);
      timer = setTimeout(function () {
        tagDataAndClaimsSeq();
      }, 60);
    }
    ['tbody', 'claimsBody', 'unsolvedBody'].forEach(function (id) {
      var el = document.getElementById(id);
      if (el && window.MutationObserver) {
        new MutationObserver(scheduleFix).observe(el, { childList: true });
      }
    });
    document.querySelectorAll('.tab[data-tab="sources"]').forEach(function (t) {
      t.addEventListener('click', function () { setTimeout(tagNewsCards, 30); });
    });
  }

  window.LayoutFixV20 = { applyFitMode: applyFitMode, applyWideMode: applyWideMode };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(initAll, 20); });
  else setTimeout(initAll, 20);
})();
