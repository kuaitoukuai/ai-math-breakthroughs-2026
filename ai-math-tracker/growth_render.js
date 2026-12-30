/* 发展曲线渲染（按天间隔 + 多种拟合）；依赖 Chart.js 与页面内 <script id="growthData"> */
function renderGrowthPage(){
  var node=document.getElementById('growthData');
  if(!node || typeof Chart==='undefined') return;
  var G=JSON.parse(node.textContent);
  var meta=G.meta, dates=G.dates, NODE=null;
  function el(tag,cls,txt){var e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e;}
  function mkChart(id,cfg){
    var c=document.getElementById(id);
    if(!c) return;
    if(c._chart && c._chart.destroy) c._chart.destroy();
    c._chart=new Chart(c.getContext('2d'),cfg);
  }
  var m=document.getElementById('gcMeta');
  if(m){
    m.innerHTML='';
    m.appendChild(el('strong',null,'口径：'));
    m.appendChild(document.createTextNode(meta.date_normalization+' 事件 '+meta.events_used+' 条，截止 '+meta.end_date+' 主榜累计总分 '+meta.total_score+' 分；最佳拟合为「'+meta.best_fit+'」。'+meta.caveat));
  }
  var colors=['#2563eb','#dc2626','#16a34a','#d97706','#7c3aed','#0891b2','#db2777'];
  var fitDs=G.fits.map(function(f,i){
    return {label:f.name+' (R²='+f.r2+')',data:f.series,borderColor:colors[i%colors.length],
            borderWidth:1.6,borderDash:i===5?[]:[6,4],pointRadius:0,tension:0,fill:false};
  });
  mkChart('gcMainChart',{type:'line',data:{labels:dates,datasets:[
    {label:'主榜累计总分（实际）',data:G.total_cum,borderColor:'#111827',backgroundColor:'rgba(17,24,39,.08)',
     borderWidth:2.6,pointRadius:0,stepped:true,fill:true}
  ].concat(fitDs)},options:{responsive:true,maintainAspectRatio:false,animation:false,
    interaction:{mode:'index',intersect:false},
    plugins:{legend:{position:'bottom'},tooltip:{callbacks:{title:function(items){return '第 '+items[0].dataIndex+' 天 · '+dates[items[0].dataIndex];}}}},
    scales:{x:{ticks:{maxTicksLimit:12}},y:{beginAtZero:true,title:{display:true,text:'累计得分'}}}}});

  mkChart('gcCompanyChart',{type:'line',data:{labels:dates,datasets:G.companies.map(function(n,i){
    return {label:n,data:G.company_cum[n],borderColor:colors[i%colors.length],borderWidth:2,
            pointRadius:0,stepped:true,fill:false};
  })},options:{responsive:true,maintainAspectRatio:false,animation:false,
    interaction:{mode:'index',intersect:false},plugins:{legend:{position:'bottom'}},
    scales:{x:{ticks:{maxTicksLimit:12}},y:{beginAtZero:true,title:{display:true,text:'累计得分'}}}}});

  mkChart('gcIncChart',{type:'bar',data:{labels:dates,datasets:[
    {label:'当日新增分',data:G.daily_inc,backgroundColor:'rgba(37,99,235,.45)',borderWidth:0,order:2},
    {label:'7 日移动平均（平滑）',data:G.inc_ma7,type:'line',borderColor:'#dc2626',borderWidth:2.2,
     pointRadius:0,tension:.25,fill:false,order:1}
  ]},options:{responsive:true,maintainAspectRatio:false,animation:false,
    plugins:{legend:{position:'bottom'}},scales:{x:{ticks:{maxTicksLimit:12}},y:{beginAtZero:true}}}});

  var tb=document.getElementById('gcFitBody');
  if(tb){
    tb.innerHTML='';
    G.fits.forEach(function(f){
      var tr=el('tr');
      [f.name,f.formula,f.r2,f.rmse,f.mae,f.value_at_end,f.value_plus30].forEach(function(v,i){
        var td=el('td',null,typeof v==='number'?String(v):v);
        if(i===0) td.style.fontWeight='600';
        tr.appendChild(td);
      });
      tb.appendChild(tr);
    });
  }
  var sb=document.getElementById('gcSlopeBody');
  if(sb){
    sb.innerHTML='';
    G.company_slopes.forEach(function(s){
      var tr=el('tr');
      [s.name,s.score,s.share+'%',s.slope_per_day,s.linear_r2].forEach(function(v){tr.appendChild(el('td',null,String(v)));});
      sb.appendChild(tr);
    });
  }
}
if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',renderGrowthPage);}
else{renderGrowthPage();}
