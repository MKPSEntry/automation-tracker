"""
Build dashboard/index.html: a single self-contained page (no external files or libraries).

The clean data is embedded in the page. All calculations run in the browser, so the filters
update every chart. Open the file in any browser, or host it on GitHub Pages.

Run from the project root:  python src/build_dashboard.py
"""

import json
from pathlib import Path

import pandas as pd

import build_exports as bx

ROOT = Path(__file__).resolve().parents[1]

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Automation and Improvement Tracker (synthetic data)</title>
<style>
:root{--ink:#191919;--muted:#666;--line:#e3e3e3;--surface:#fff;--page:#f6f7f9;
--blue:#257de0;--orange:#f47230;--aqua:#00b894;--red:#ec4647;
--c-high:#257de0;--c-med:#7ab3f0;--c-low:#cfe2f9;}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--page);line-height:1.45}
header,main{max-width:1180px;margin:0 auto;padding:0 20px}
header{padding-top:26px}
h1{font-size:1.55rem;margin:0 0 4px}
.sub{color:var(--muted);margin:0 0 16px;font-size:.92rem}
.banner{background:#fff4ec;border:1px solid #f9d3bb;border-radius:8px;padding:8px 12px;font-size:.85rem;margin-bottom:14px}
.filters{display:flex;gap:14px;flex-wrap:wrap;margin-bottom:16px}
.filters label{font-size:.8rem;color:var(--muted);display:flex;flex-direction:column;gap:3px}
select{font:inherit;padding:6px 8px;border:1px solid #cfcfcf;border-radius:6px;background:#fff;min-width:190px}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:14px}
.tile,.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.tile .label{font-size:.8rem;color:var(--muted)}
.tile .num{font-size:1.9rem;font-weight:650;margin:2px 0}
.tile .note{font-size:.78rem;color:var(--muted)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:14px}
.card h2{font-size:1rem;margin:0 0 2px}
.card p.sub2{margin:0 0 8px;font-size:.82rem;color:var(--muted)}
.wide{grid-column:1/-1}
svg{width:100%;height:auto;display:block;overflow:visible}
svg text{font-family:inherit;fill:var(--ink)}
.axis text{fill:var(--muted);font-size:11px}
.axis line,.axis path{stroke:var(--line)}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:.8rem;color:var(--muted);margin:4px 0 6px}
.legend span i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px;border:1px solid #9bbfe9}
.pipe{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.stage{border:1px solid var(--line);border-radius:8px;padding:10px 12px}
.stage h3{margin:0;font-size:.9rem}
.stage .big{font-size:1.5rem;font-weight:650}
.stage ul{margin:6px 0 0;padding-left:16px;font-size:.78rem;color:var(--muted)}
table{width:100%;min-width:1150px;border-collapse:collapse;font-size:.82rem}
td:nth-child(1),td:nth-child(6),td:nth-child(5){white-space:nowrap}td:nth-child(2){min-width:230px}td:nth-child(8){min-width:200px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{cursor:pointer;white-space:nowrap;background:#fafafa;position:sticky;top:0}
th.sorted::after{content:" \25B2"}th.sorted.desc::after{content:" \25BC"}
td.num,th.num{text-align:right}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;border:1px solid #6aa3e6}
.tablewrap{max-height:460px;overflow:auto}
#tip{position:fixed;pointer-events:none;background:#191919;color:#fff;padding:6px 9px;border-radius:6px;font-size:.78rem;max-width:280px;display:none;z-index:9}
footer{max-width:1180px;margin:0 auto;padding:6px 20px 30px;font-size:.78rem;color:var(--muted)}
@media(max-width:900px){.tiles{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}.pipe{grid-template-columns:1fr}}
</style>
</head>
<body>
<header>
<h1>Automation and Improvement Tracker</h1>
<p class="sub">Which improvements are live, what time they save, and how sure we are. Data as of <span id="asof"></span>.</p>
<div class="banner"><b>Synthetic data.</b> Every improvement, volume and saving here is invented for this portfolio. Hours saved are <b>estimates</b> (volume &times; minutes saved), each with a confidence rating.</div>
<div class="filters">
<label>Team<select id="f-team"></select></label>
<label>Status<select id="f-status"></select></label>
<label>Type<select id="f-type"></select></label>
</div>
</header>
<main>
<section class="tiles" id="tiles" aria-label="Headline figures"></section>
<section class="grid">
<div class="card wide"><h2>Cumulative hours saved</h2>
<p class="sub2">Running total across the selected improvements. Solid = to date, dashed = projected if launches stay on plan. The band shows the gap between the full estimate and the confidence-adjusted estimate.</p>
<div id="c-cum"></div></div>
<div class="card"><h2>Hours saved per month, by team</h2>
<p class="sub2">All selected improvements, split by how confident we are in each estimate.</p>
<div class="legend"><span><i style="background:var(--c-high)"></i>High</span><span><i style="background:var(--c-med)"></i>Medium</span><span><i style="background:var(--c-low)"></i>Low</span></div>
<div id="c-team"></div></div>
<div class="card"><h2>Does it pay back?</h2>
<p class="sub2">Build effort against monthly saving. Dashed lines show payback time: a point above a line repays its build effort faster than that.</p>
<div class="legend"><span><i style="background:var(--c-high)"></i>High</span><span><i style="background:var(--c-med)"></i>Medium</span><span><i style="background:var(--c-low)"></i>Low</span></div>
<div id="c-pay"></div></div>
<div class="card wide"><h2>Pipeline</h2>
<p class="sub2">Where the selected improvements are, and the monthly saving each stage represents.</p>
<div class="pipe" id="pipe"></div></div>
</section>
<section class="card" style="margin-bottom:14px"><h2>All improvements</h2>
<p class="sub2">Click a heading to sort. The same data is available as CSV files for Tableau.</p>
<div class="tablewrap"><table id="tbl"></table></div></section>
</main>
<footer>
<b>How to read the numbers.</b> Savings are assumed to start the month after launch. The confidence-adjusted figure weights each estimate by <span id="wtxt"></span>; these weights are assumptions, not measurements.
A saved hour is not always a reallocated hour, and some work may move to another team rather than disappear, so treat totals as indicative.
</footer>
<div id="tip"></div>
<script>
const DATA = __DATA__;
/*CALC-START*/
function monthIndex(s){const y=+s.slice(0,4),m=+s.slice(5,7)-1;return y*12+m;}
function monthsList(first,last){const out=[];for(let i=monthIndex(first);i<=monthIndex(last);i++)out.push(i);return out;}
function startIdx(row){return monthIndex(row.launch_date)+1;}
function monthlySeries(rows,weights,months){
  let cf=0,ca=0;const out=[];
  for(const m of months){
    let f=0,a=0;
    for(const r of rows){if(startIdx(r)<=m){f+=r.hours_saved_per_month;a+=r.hours_saved_per_month*weights[r.confidence];}}
    cf+=f;ca+=a;out.push({m,full:cf,adj:ca,rateFull:f,rateAdj:a});
  }
  return out;
}
function median(a){if(!a.length)return null;const s=[...a].sort((x,y)=>x-y),k=Math.floor(s.length/2);return s.length%2?s[k]:(s[k-1]+s[k])/2;}
/*CALC-END*/
const MON=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const mlabel=i=>MON[i%12]+" "+String(Math.floor(i/12)).slice(2);
const fmt=n=>Math.round(n).toLocaleString("en-GB");
const fmt1=n=>n.toLocaleString("en-GB",{maximumFractionDigits:1});
const W=DATA.weights,CONF=["High","Medium","Low"],CCOL={High:"var(--c-high)",Medium:"var(--c-med)",Low:"var(--c-low)"};
const ASOF=monthIndex(DATA.asOf);
const MONTHS=monthsList(DATA.firstMonth,DATA.lastMonth);
const state={team:"All",status:"All",type:"All",sort:"id",desc:false};
const uniq=k=>[...new Set(DATA.rows.map(r=>r[k]))];
const tip=document.getElementById("tip");
document.getElementById("asof").textContent=new Date(DATA.asOf+"T00:00:00").toLocaleDateString("en-GB",{day:"numeric",month:"long",year:"numeric"});
document.getElementById("wtxt").textContent=CONF.map(c=>c+" "+Math.round(W[c]*100)+"%").join(", ");
function fill(id,key,order){const el=document.getElementById(id);const vals=order||uniq(key).sort();el.innerHTML='<option>All</option>'+vals.map(v=>`<option>${v}</option>`).join("");el.onchange=()=>{state[key]=el.value;render();};}
fill("f-team","team");fill("f-status","status",["Live","In build","Planned"]);fill("f-type","type");
document.addEventListener("mousemove",e=>{const t=e.target.closest("[data-tip]");if(t){tip.style.display="block";tip.innerHTML=t.dataset.tip;tip.style.left=Math.min(e.clientX+14,innerWidth-300)+"px";tip.style.top=(e.clientY+14)+"px";}else tip.style.display="none";});
const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;");
const rowsF=()=>DATA.rows.filter(r=>(state.team==="All"||r.team===state.team)&&(state.status==="All"||r.status===state.status)&&(state.type==="All"||r.type===state.type));
const payback=r=>r.build_effort_hours/r.hours_saved_per_month;

function tiles(rows){
  const live=rows.filter(r=>r.status==="Live");
  const sum=(a,f)=>a.reduce((s,r)=>s+f(r),0);
  const by=c=>sum(live.filter(r=>r.confidence===c),r=>r.hours_saved_per_month);
  const adj=sum(live,r=>r.hours_saved_per_month*W[r.confidence]);
  const med=median(live.map(payback));
  const T=[
    ["Live improvements",live.length,`${rows.length} in the current selection`],
    ["Estimated hours saved per month",live.length?fmt(sum(live,r=>r.hours_saved_per_month)):"–",live.length?`High ${fmt(by("High"))} · Medium ${fmt(by("Medium"))} · Low ${fmt(by("Low"))}`:"No live improvements selected"],
    ["Confidence-adjusted hours per month",live.length?fmt(adj):"–","Weighted by confidence (assumed weights)"],
    ["Median payback of build effort",med==null?"–":fmt1(med)+" months",live.length?`${fmt(sum(live,r=>r.build_effort_hours))} build hours across live improvements`:""]
  ];
  document.getElementById("tiles").innerHTML=T.map(t=>`<div class="tile"><div class="label">${t[0]}</div><div class="num">${t[1]}</div><div class="note">${t[2]}</div></div>`).join("");
}

function cumChart(rows){
  const S=monthlySeries(rows,W,MONTHS),w=1000,h=330,L=56,R=200,T=14,B=30;
  const maxY=Math.max(10,...S.map(d=>d.full))*1.08,x=i=>L+(w-L-R)*i/(S.length-1),y=v=>T+(h-T-B)*(1-v/maxY);
  const nice=Math.pow(10,Math.floor(Math.log10(maxY))),step=[1,2,2.5,5,10].map(k=>k*nice/ (maxY/nice>5?1:2)).find(s=>maxY/s<=5)||nice;
  let g=`<g class="axis">`;
  for(let v=0;v<=maxY;v+=step){g+=`<line x1="${L}" x2="${w-R}" y1="${y(v)}" y2="${y(v)}"/><text x="${L-6}" y="${y(v)+4}" text-anchor="end">${fmt(v)}</text>`;}
  S.forEach((d,i)=>{if(i%2===0)g+=`<text x="${x(i)}" y="${h-10}" text-anchor="middle">${mlabel(d.m)}</text>`;});g+="</g>";
  const ai=S.findIndex(d=>d.m===ASOF);
  const pts=(k,from,to)=>S.slice(from,to+1).map((d,j)=>`${x(from+j)},${y(d[k])}`).join(" ");
  const band=pts("full",0,S.length-1)+" "+S.map((d,i)=>`${x(S.length-1-i)},${y(S[S.length-1-i].adj)}`).join(" ");
  let s=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Cumulative hours saved over time">${g}`;
  s+=`<polygon points="${band}" fill="var(--blue)" opacity=".13"/>`;
  s+=`<polyline points="${pts("full",0,ai)}" fill="none" stroke="var(--blue)" stroke-width="2.5" stroke-linejoin="round"/>`;
  s+=`<polyline points="${pts("full",ai,S.length-1)}" fill="none" stroke="var(--blue)" stroke-width="2.5" stroke-dasharray="6 5"/>`;
  s+=`<polyline points="${pts("adj",0,ai)}" fill="none" stroke="#666" stroke-width="1.6"/>`;
  s+=`<polyline points="${pts("adj",ai,S.length-1)}" fill="none" stroke="#666" stroke-width="1.6" stroke-dasharray="4 4"/>`;
  s+=`<line x1="${x(ai)}" x2="${x(ai)}" y1="${T}" y2="${h-B}" stroke="#999" stroke-dasharray="2 3"/><text x="${x(ai)+5}" y="${T+10}" font-size="11" style="fill:var(--muted)">as of ${mlabel(ASOF)}</text>`;
  const e=S[S.length-1];
  s+=`<text x="${w-R+8}" y="${y(e.full)+4}" font-size="12" font-weight="600">Full estimate ${fmt(e.full)} h</text>`;
  s+=`<text x="${w-R+8}" y="${y(e.adj)+16}" font-size="12" style="fill:var(--muted)">Adjusted ${fmt(e.adj)} h</text>`;
  const cw=(w-L-R)/(S.length-1);
  S.forEach((d,i)=>{s+=`<rect x="${x(i)-cw/2}" y="${T}" width="${cw}" height="${h-T-B}" fill="transparent" data-tip="<b>${mlabel(d.m)}</b>${d.m>ASOF?" (projected)":""}<br>Full: ${fmt(d.full)} h<br>Adjusted: ${fmt(d.adj)} h<br>Saving that month: ${fmt(d.rateFull)} h"/>`;});
  document.getElementById("c-cum").innerHTML=s+"</svg>";
}

function teamChart(rows){
  const teams=uniq("team").sort(),w=520,rowH=62,L=165,R=60,T=6,h=T+teams.length*rowH+8;
  const tot=t=>rows.filter(r=>r.team===t).reduce((s,r)=>s+r.hours_saved_per_month,0);
  const maxX=Math.max(10,...teams.map(tot))*1.05,x=v=>L+(w-L-R)*v/maxX;
  let s=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Hours saved per month by team">`;
  teams.forEach((t,i)=>{
    const y0=T+i*rowH;let cum=0;
    s+=`<text x="${L-8}" y="${y0+31}" text-anchor="end" font-size="12">${t}</text>`;
    CONF.forEach(c=>{
      const v=rows.filter(r=>r.team===t&&r.confidence===c).reduce((a,r)=>a+r.hours_saved_per_month,0);
      if(v>0){const x0=x(cum)+(cum>0?1:0),wd=Math.max(1,x(cum+v)-x(cum)-(cum>0?2:0));
        s+=`<rect x="${x0}" y="${y0+12}" width="${wd}" height="28" rx="3" fill="${CCOL[c]}" stroke="#7aa9e0" stroke-width="${c==="Low"?1:0}" data-tip="<b>${t}</b><br>${c} confidence: ${fmt1(v)} h per month"/>`;}
      cum+=v;});
    s+=`<text x="${x(cum)+6}" y="${y0+31}" font-size="12" font-weight="600">${fmt(cum)} h</text>`;
  });
  document.getElementById("c-team").innerHTML=s+"</svg>";
}

function payChart(rows){
  const w=520,h=330,L=48,R=70,T=12,B=40;
  const xs=rows.map(r=>r.build_effort_hours),ys=rows.map(r=>r.hours_saved_per_month);
  const xmin=8,xmax=300,ymin=2,ymax=100;
  const lx=v=>L+(w-L-R)*(Math.log(v)-Math.log(xmin))/(Math.log(xmax)-Math.log(xmin));
  const ly=v=>T+(h-T-B)*(1-(Math.log(v)-Math.log(ymin))/(Math.log(ymax)-Math.log(ymin)));
  let s=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Build effort against monthly saving">`;
  s+=`<g class="axis">`;
  [10,30,100,300].forEach(v=>{s+=`<line x1="${lx(v)}" x2="${lx(v)}" y1="${T}" y2="${h-B}"/><text x="${lx(v)}" y="${h-B+16}" text-anchor="middle">${v}</text>`;});
  [3,10,30,100].forEach(v=>{s+=`<line x1="${L}" x2="${w-R}" y1="${ly(v)}" y2="${ly(v)}"/><text x="${L-6}" y="${ly(v)+4}" text-anchor="end">${v}</text>`;});
  s+=`<text x="${(L+w-R)/2}" y="${h-6}" text-anchor="middle">build effort (hours, log scale)</text>`;
  s+=`<text transform="translate(12 ${(T+h-B)/2}) rotate(-90)" text-anchor="middle">hours saved per month (log scale)</text></g>`;
  [[3,"3 months"],[6,"6 months"],[12,"12 months"]].forEach(([m,label])=>{
    const x2=Math.min(xmax,ymax*m),y2=x2/m,x1=Math.max(xmin,ymin*m),y1=x1/m;
    s+=`<line x1="${lx(x1)}" y1="${ly(y1)}" x2="${lx(x2)}" y2="${ly(y2)}" stroke="#999" stroke-dasharray="4 4"/>`;
    s+=`<text x="${lx(x2)+5}" y="${ly(y2)+4}" font-size="10.5" style="fill:var(--muted)">${label}</text>`;});
  rows.forEach(r=>{
    const cx=lx(r.build_effort_hours),cy=ly(r.hours_saved_per_month);
    s+=`<circle cx="${cx}" cy="${cy}" r="${r.status==="Live"?7:5}" fill="${CCOL[r.confidence]}" stroke="${r.status==="Live"?"#fff":"#257de0"}" stroke-width="${r.status==="Live"?1.5:1.5}" ${r.status==="Live"?"":'stroke-dasharray="2 2"'} data-tip="<b>${esc(r.improvement)}</b><br>${r.team} · ${r.status}<br>${fmt1(r.hours_saved_per_month)} h/month for ${r.build_effort_hours} h build<br>Payback ${fmt1(payback(r))} months · ${r.confidence} confidence"/>`;
  });
  s+=`<text x="${L+4}" y="${T+10}" font-size="10.5" style="fill:var(--muted)">solid dot = live, dashed ring = in build or planned · hover for details</text>`;
  document.getElementById("c-pay").innerHTML=s+"</svg>";
}

function pipeline(rows){
  const stages=["Live","In build","Planned"];
  document.getElementById("pipe").innerHTML=stages.map(st=>{
    const r=rows.filter(x=>x.status===st),h=r.reduce((a,x)=>a+x.hours_saved_per_month,0);
    const list=[...r].sort((a,b)=>st==="Live"?b.launch_date.localeCompare(a.launch_date):a.launch_date.localeCompare(b.launch_date)).slice(0,3);
    const lab=st==="Live"?"Latest launches":"Next up";
    return `<div class="stage"><h3>${st}</h3><div class="big">${r.length} <span style="font-size:.85rem;font-weight:400;color:var(--muted)">improvements</span></div><div>${fmt(h)} h per month</div><ul>${list.length?`<li><b>${lab}</b></li>`+list.map(x=>`<li>${esc(x.improvement)} (${new Date(x.launch_date+"T00:00:00").toLocaleDateString("en-GB",{day:"numeric",month:"short",year:"numeric"})})</li>`).join(""):"<li>None in this selection</li>"}</ul></div>`;
  }).join("");
}

const COLS=[["id","ID"],["improvement","Improvement"],["team","Team"],["type","Type"],["status","Status"],["launch_date","Launch or target"],["hours_saved_per_month","Hours saved / month",1],["estimate_basis","How estimated"],["confidence","Confidence"],["build_effort_hours","Build effort (h)",1],["payback","Payback (months)",1]];
function table(rows){
  const rank={High:0,Medium:1,Low:2};
  const val=(r,k)=>k==="payback"?payback(r):k==="confidence"?rank[r.confidence]:r[k];
  const sorted=[...rows].sort((a,b)=>{const x=val(a,state.sort),y=val(b,state.sort);const c=typeof x==="number"?x-y:String(x).localeCompare(String(y));return state.desc?-c:c;});
  let s="<thead><tr>"+COLS.map(c=>`<th class="${c[2]?"num":""} ${state.sort===c[0]?"sorted"+(state.desc?" desc":""):""}" data-k="${c[0]}">${c[1]}</th>`).join("")+"</tr></thead><tbody>";
  s+=sorted.map(r=>`<tr><td>${r.id}</td><td>${esc(r.improvement)}</td><td>${r.team}</td><td>${r.type}</td><td>${r.status}</td><td>${r.launch_date}</td><td class="num">${fmt1(r.hours_saved_per_month)}</td><td>${esc(r.estimate_basis)}</td><td><span class="dot" style="background:${CCOL[r.confidence]}"></span>${r.confidence}</td><td class="num">${r.build_effort_hours}</td><td class="num">${fmt1(payback(r))}</td></tr>`).join("");
  const el=document.getElementById("tbl");el.innerHTML=s+"</tbody>";
  el.querySelectorAll("th").forEach(th=>th.onclick=()=>{const k=th.dataset.k;state.desc=state.sort===k?!state.desc:false;state.sort=k;render();});
}
function render(){const r=rowsF();tiles(r);cumChart(r);teamChart(r);payChart(r);pipeline(r);table(r);}
render();
</script>
</body>
</html>
"""


def build():
    imp = bx.improvements_table(pd.read_csv(ROOT / "data/clean/improvements.csv"))
    cols = ["id", "improvement", "team", "type", "status", "launch_date", "monthly_volume", "minutes_saved_each",
            "hours_saved_per_month", "build_effort_hours", "confidence", "estimate_basis"]
    payload = {
        "asOf": bx.AS_OF, "weights": bx.WEIGHTS,
        "firstMonth": str(bx.MONTHS[0]), "lastMonth": str(bx.MONTHS[-1]),
        "rows": json.loads(imp[cols].to_json(orient="records")),
    }
    html = TEMPLATE.replace("__DATA__", json.dumps(payload))
    out = ROOT / "dashboard" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out


if __name__ == "__main__":
    print("Wrote", build())
