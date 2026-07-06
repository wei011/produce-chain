'use strict';
const $=s=>document.querySelector(s);

const COLORS={
  farm:'#a5d6a7',n1:'#ffcc80',n2:'#ffe082',
  n3:'#ef9a9a',n4:'#ce93d8',n5:'#f48fb1'
};
const NODE_IDS=['farm','n1','n2','n3','n4','n5'];

async function init(){
  const meta=await fetch('/api/meta').then(r=>r.json());
  const sp=$('#sel-product'),so=$('#sel-origin'),sc=$('#sel-city');
  meta.products.forEach(p=>{const o=document.createElement('option');o.value=o.textContent=p;sp.appendChild(o);});
  meta.origins.forEach(p=>{const o=document.createElement('option');o.value=o.textContent=p;so.appendChild(o);});
  meta.cities.forEach(p=>{const o=document.createElement('option');o.value=o.textContent=p;sc.appendChild(o);});
  $('#btn-go').onclick=run;
  run();
}

async function run(){
  const p=$('#sel-product').value,o=$('#sel-origin').value,c=$('#sel-city').value;
  const btn=$('#btn-go');
  btn.disabled=true;btn.textContent='计算中…';
  try{
    const d=await fetch(`/api/analyze?product=${encodeURIComponent(p)}&origin=${encodeURIComponent(o)}&city=${encodeURIComponent(c)}`).then(r=>r.json());
    if(d.error){alert(d.error);return;}
    render(d);
    $('#result').style.display='block';
    $('#result').scrollIntoView({behavior:'smooth',block:'start'});
  }finally{btn.disabled=false;btn.textContent='拆解 →';}
}

function render(d){
  renderSummary(d.chain);
  renderWaterfall(d.chain);
  renderAttribution(d.chain);
  renderCounterfactual(d.counterfactual,d.chain.final);
  renderChannel(d.channel_compare);
}

function renderSummary(c){
  $('#summary-card').innerHTML=`
    <div class="summary-row">
      <div class="big-num"><div class="n">¥${c.farm}</div><div class="l">产地收购价<br>元/斤</div></div>
      <div class="arrow">→→→→→</div>
      <div class="big-num"><div class="n" style="color:var(--red)">¥${c.final}</div><div class="l">城市零售价<br>元/斤</div></div>
      <div style="flex:1;min-width:160px">
        <div style="font-size:22px;font-weight:900;color:var(--amber)">${c.markup_ratio}倍 差价</div>
        <div style="font-size:13px;color:var(--dim);margin-top:4px">
          ${c.origin} → ${c.city} · ${c.dist_km} km<br>
          差价 <b>¥${c.gap}</b>/斤
        </div>
      </div>
    </div>`;
}

function renderWaterfall(c){
  const maxVal=c.final;
  let html='';
  c.nodes.forEach(nd=>{
    const color=COLORS[nd.id]||'#ccc';
    const barW=Math.max(2,nd.cost/maxVal*100);
    const pct=(nd.cost/c.final*100).toFixed(1);
    html+=`<div class="wf-row">
      <div class="wf-label">${nd.name}</div>
      <div class="wf-val">+¥${nd.cost.toFixed(3)}</div>
      <div class="wf-bar-wrap"><div class="wf-bar" style="width:${barW}%;background:${color}"></div></div>
      <div class="wf-pct">${pct}%</div>
    </div>`;
    // sub items
    const entries=Object.entries(nd.components).filter(([,v])=>v>0.001);
    if(entries.length>1){
      html+='<div class="wf-sub">';
      entries.forEach(([k,v])=>{
        html+=`<div class="wf-sub-item"><span>${k}</span><span>¥${v.toFixed(3)}</span></div>`;
      });
      html+='</div>';
    }
  });
  $('#waterfall').innerHTML=html;
}

function renderAttribution(c){
  const attr=c.attribution;
  const total=Object.values(attr).reduce((a,b)=>a+b,0);
  const colors=['#ef9a9a','#ffe082','#ffcc80','#ce93d8','#a5d6a7'];
  let html='';
  Object.entries(attr).forEach(([k,v],i)=>{
    const pct=(v/total*100).toFixed(1);
    const barW=Math.max(1,v/total*100);
    html+=`<div class="attr-row">
      <div class="attr-label">${k}</div>
      <div class="attr-bar-wrap"><div class="attr-bar" style="width:${barW}%;background:${colors[i%colors.length]}"></div></div>
      <div class="attr-val">¥${v} (${pct}%)</div>
    </div>`;
  });
  html+=`<p style="font-size:12px;color:var(--dim);margin-top:12px">
    ⚠️ "经营者利润"含批发商+零售商毛利，其中<b>纯粹的中间商套利</b>仅占差价的约<b>6%</b>，
    剩余 94% 是真实运营成本。</p>`;
  $('#attribution').innerHTML=html;
}

function renderCounterfactual(cf,finalPrice){
  let html='';
  cf.forEach(s=>{
    const isWorse=s.savings<0;
    const isBest=s.verdict==='效果最明显';
    const badgeClass=isWorse?'badge-red':isBest?'badge-green':'badge-amber';
    const priceColor=isWorse?'up':'down';
    const pctStr=isWorse?`+${Math.abs(s.pct_drop).toFixed(1)}% 更贵`:`-${s.pct_drop.toFixed(1)}%`;
    html+=`<div class="cf-row">
      <div>
        <div class="cf-name">${s.name}<span class="cf-badge ${badgeClass}">${s.verdict}</span></div>
        <div class="cf-note">${s.note}</div>
      </div>
      <div>
        <div class="cf-price ${priceColor}">¥${s.new_price}</div>
        <div class="cf-pct">${pctStr}</div>
      </div>
    </div>`;
  });
  $('#counterfactual').innerHTML=html;
}

function renderChannel(comp){
  const prices=comp.channels.map(c=>c.price);
  const minPrice=Math.min(...prices);
  let html='';
  comp.channels.forEach(ch=>{
    const isBest=ch.price===minPrice;
    html+=`<div class="ch-row${isBest?' best':''}">
      <div>
        <div class="ch-name">${ch.name}${isBest?'<span class="ch-best-tag">最便宜</span>':''}</div>
        <div class="ch-note">${ch.note}</div>
      </div>
      <div class="ch-price" style="color:${isBest?'var(--green)':'var(--ink)'}">¥${ch.price}/斤</div>
    </div>`;
  });
  html+=`<p style="font-size:12px;color:var(--dim);margin-top:10px">
    社区团购通过预购降低损耗、共配减少最后一公里成本，在大多数品类上是性价比最优的新渠道。
    但"直播直销"重货（西瓜/南瓜等）反而更贵——快递费吃掉了省下的零售成本。</p>`;
  $('#channel').innerHTML=html;
}

init();
