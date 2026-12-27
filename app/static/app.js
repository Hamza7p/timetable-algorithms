"use strict";
const DAYS=["sun","mon","tue","wed","thu"], SLOTS=9, SPECS=["AI","SE","NET"];
const $=s=>document.querySelector(s);
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const store={get(k,d){try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}}};
const emptyData=()=>({rooms:[],instructors:[],courses:[]});
const S={lang:store.get("lang","ar"),theme:store.get("theme",matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"),
  view:"dashboard",tab:"courses",data:store.get("draft",emptyData()),pid:store.get("pid",null),name:store.get("name",""),
  result:null,snapshot:null,cases:[],outcomes:{},filter:{year:"",spec:"",ins:"",room:""}};
const t=(k,params={})=>(I18N[S.lang][k]??k).replace(/\{(\w+)\}/g,(_,name)=>String(params[name]??`{${name}}`));
const validationMessage=error=>{
  const params={...error.params};
  if(params.section){
    params.section=t(params.section);
    if(S.lang==="en")params.section=params.section.toLowerCase();
  }
  return t(error.key,params);
};
const nm=o=>o?(S.lang==="ar"?o.name_ar||o.name_en:o.name_en||o.name_ar)||o.id:"—";
const time=i=>{const m=510+i*60;return `${Math.floor(m/60)}:${String(m%60).padStart(2,"0")}`};
const range=(s,d)=>`<bdi dir="ltr">${time(s)} – ${time(s+d)}</bdi>`;
const clone=o=>JSON.parse(JSON.stringify(o));

async function api(path,body){
  const r=await fetch(path,body?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}:undefined);
  const j=await r.json(); if(!r.ok) throw new Error(j.error?t(j.error):r.status); return j;
}
let toastTimer;
function toast(msg){const el=$("#toast");el.textContent=msg;el.classList.add("show");clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.classList.remove("show"),2600)}
function persist(){store.set("draft",S.data);store.set("name",S.name);store.set("pid",S.pid)}
function setProblem(data,name,pid=null){S.data={...emptyData(),...clone(data)};S.name=name;S.pid=pid;S.result=null;S.snapshot=null;persist()}

function chrome(){
  const h=document.documentElement;h.lang=S.lang;h.dir=S.lang==="ar"?"rtl":"ltr";h.dataset.theme=S.theme;
  document.querySelectorAll("[data-t]").forEach(e=>e.textContent=t(e.dataset.t));
  document.title=t("app");
  $("#lang").textContent=t("lang");$("#theme").textContent=t(S.theme==="dark"?"light":"dark");
  $("#nav").innerHTML=["dashboard","data","timetable","archive","team"].map(v=>`<button data-act="nav" data-v="${v}" ${S.view===v?'aria-current="page"':""}>${t(v)}</button>`).join("");
  $("#pname").value=S.name;
  $("#counts").textContent=["courses","instructors","rooms"].map(k=>`${S.data[k].length} ${t(k)}`).join(" · ");
}
async function render(){
  chrome();
  try{ $("#view").innerHTML=await VIEWS[S.view](); }
  catch(e){ $("#view").innerHTML=`<div class="notice bad">${esc(e.message)}</div>` }
}

/* ---------- dashboard ---------- */
const statusClass=s=>s==="not_implemented"?"warn":(s==="error"||s==="timeout")?"bad":"";
const VIEWS={
async dashboard(){
  if(!S.cases.length) S.cases=await api("/api/cases");
  const tasks=await api("/api/tasks"), done=tasks.filter(x=>x.done).length;
  return `<div class="card"><div class="head"><h3>${t("progress")}</h3><span class="badge"><bdi dir="ltr">${done} / ${tasks.length}</bdi></span></div>
  <div class="bar"><i style="width:${done/tasks.length*100}%"></i></div></div>
  <div class="head"><div><h2>${t("cases")}</h2><small>${t("casesHint")}</small></div><button class="btn" data-act="runAll">${t("runAll")}</button></div>
  <div class="grid">${S.cases.map((c,i)=>{
    const o=S.outcomes[c.id]; let verdict="";
    if(o){const ok=o===c.expected, wait=o==="not_implemented";
      verdict=`<div class="row"><span class="muted">${t("actual")}:</span><span class="badge ${statusClass(o)}">${t(o)}</span>${wait?"":`<span class="badge ${ok?"ok":"bad"}">${t(ok?"pass":"fail")}</span>`}</div>`}
    return `<div class="case"><article class="card case" style="height:100%"><h3>${t(c.title_key)}</h3>
    <p class="muted">${t(c.description_key)}</p>
    <div class="row"><span class="muted">${t("expected")}:</span><span class="badge ${c.expected==="solved"?"ok":"bad"}">${t(c.expected)}</span></div>${verdict}
    <div class="row"><button class="btn small primary" data-act="runCase" data-i="${i}">${t("run")}</button><button class="btn small" data-act="loadCase" data-i="${i}">${t("load")}</button></div></article></div>`}).join("")}</div>`;
},

/* ---------- inputs ---------- */
data(){
  const D=S.data, tab=S.tab, who=id=>esc(nm(D.instructors.find(x=>x.id===id)));
  const cols={courses:[[t("name"),c=>`<b>${esc(nm(c))}</b><br><small>${esc(c.id)}</small>`],[t("year"),c=>c.year],
      [t("spec"),c=>c.specializations.map(s=>`<span class="badge ${esc(s)}">${esc(t(s))}</span>`).join(" ")],
      [t("lecturer"),c=>`${who(c.lecture.instructor)} <small>(${esc(c.lecture.duration)} ${t("hours")})</small>`],
      [t("groups"),c=>c.lab.groups?`${esc(c.lab.groups)} × ${esc(c.lab.duration)} ${t("hours")}<br><small>${c.lab.instructors.map(who).join(t("listSeparator"))}</small>`:"0"]],
    instructors:[[t("name"),x=>`<b>${esc(nm(x))}</b><br><small>${esc(x.id)}</small>`],[t("role"),x=>esc(t(x.role))],[t("availability"),availSummary]],
    rooms:[[t("name"),x=>`<b>${esc(nm(x))}</b><br><small>${esc(x.id)}</small>`],[t("type"),x=>esc(t(x.type))],[t("availability"),availSummary]]}[tab];
  return `<div class="head"><div class="row">${["courses","instructors","rooms"].map(k=>`<button class="btn ${k===tab?"primary":""}" data-act="tab" data-v="${k}">${t(k)} (${D[k].length})</button>`).join("")}</div>
  <div class="row"><button class="btn" data-act="new">${t("newEmpty")}</button><button class="btn" data-act="import">${t("importJson")}</button><button class="btn" data-act="export">${t("exportJson")}</button><input type="file" id="file" accept=".json,application/json" hidden></div></div>
  <div class="card"><div class="head"><h3>${t(tab)}</h3><button class="btn primary" data-act="edit" data-i="-1">${t("add")}</button></div>
  ${D[tab].length?`<div class="scroll"><table><thead><tr>${cols.map(c=>`<th>${c[0]}</th>`).join("")}<th></th></tr></thead><tbody>
  ${D[tab].map((x,i)=>`<tr>${cols.map(c=>`<td>${c[1](x)}</td>`).join("")}<td><div class="row"><button class="btn small" data-act="edit" data-i="${i}">${t("edit")}</button><button class="btn small danger" data-act="remove" data-i="${i}">${t("del")}</button></div></td></tr>`).join("")}
  </tbody></table></div>`:`<p class="muted">${t("empty")}</p>`}</div>`;
},

/* ---------- timetable ---------- */
timetable(){
  const r=S.result;
  if(!r) return `<div class="card">${t("noResult")}</div>`;
  if(r.status==="invalid") return `<div class="notice bad">${t("invalid")}<ul>${r.errors.map(e=>`<li>${esc(validationMessage(e))}</li>`).join("")}</ul></div>`;
  if(r.status==="infeasible") return `<div class="notice bad">${t("infeasible")}</div>${statCards(r)}`;
  if(r.status==="timeout") return `<div class="notice">${t("timeout")}</div>${statCards(r)}`;
  if(r.status==="error") return `<div class="notice bad">${t("error")}: <bdi dir="ltr">${esc(r.message)}</bdi></div>`;
  if(r.status==="not_implemented") return `<div class="notice">${t("pending")} ${t("nextTask")}: <bdi dir="ltr">${esc(r.task)}</bdi></div>
    <div class="card">${r.sample?`<button class="btn primary" data-act="sample">${t("showSample")}</button>`:`<p class="muted">${t("noSample")}</p>`}</div>`;

  const D=S.snapshot, F=S.filter, byId=(k,id)=>D[k].find(x=>x.id===id), sess=Object.fromEntries(r.sessions.map(s=>[s.id,s]));
  const all=r.placements.map(p=>({...p,s:sess[p.session_id]}));
  const rows=all.filter(e=>(!F.year||e.s.year==F.year)&&(!F.spec||e.s.specializations.includes(F.spec))&&(!F.ins||e.s.instructor_id===F.ins)&&(!F.room||e.room_id===F.room))
    .sort((a,b)=>DAYS.indexOf(a.day)-DAYS.indexOf(b.day)||a.start-b.start||a.room_id.localeCompare(b.room_id));
  const sel=(key,label,opts)=>`<label class="row"><b>${label}</b><select data-filter="${key}"><option value="">${t("all")}</option>${opts.map(([v,l])=>`<option value="${esc(v)}" ${F[key]==v?"selected":""}>${esc(l)}</option>`).join("")}</select></label>`;
  const color=s=>s.specializations.length>1?"c-mix":"c-"+s.specializations[0];
  const card=e=>`<button class="ev ${color(e.s)} ${e.s.kind}" data-act="detail" data-id="${esc(e.session_id)}"><b>${esc(nm(byId("courses",e.s.course_id)))}</b>${t(e.s.kind==="lab"?"lab":"lecture")}${e.s.group?` · ${t("group")} ${e.s.group}`:""}<br>${esc(nm(byId("instructors",e.s.instructor_id)))} · ${esc(nm(byId("rooms",e.room_id)))}<br><small>${range(e.start,e.s.duration)}</small></button>`;
  /* Use parallel lanes so each session spans its full duration without overlap. */
  const body=DAYS.map(d=>{
    const lanes=[];
    rows.filter(e=>e.day===d).forEach(e=>{let l=lanes.find(l=>l.end<=e.start);if(!l){l={end:0,items:[]};lanes.push(l)}l.items.push(e);l.end=e.start+e.s.duration});
    if(!lanes.length) lanes.push({items:[]});
    return lanes.map((l,n)=>{let cells="",i=0;
      while(i<SLOTS){const e=l.items.find(x=>x.start===i);if(e){cells+=`<td colspan="${e.s.duration}">${card(e)}</td>`;i+=e.s.duration}else{cells+="<td></td>";i++}}
      return `<tr>${n?"":`<th rowspan="${lanes.length}">${t(d)}</th>`}${cells}</tr>`}).join("");
  }).join("");
  const viol=r.violations?.length?`<div class="notice bad">${t("violations")}<ul>${r.violations.map(v=>`<li>${esc(v)}</li>`).join("")}</ul></div>`:`<div class="notice ok">${t("valid")}</div>`;
  return `${r.sample_view?`<div class="notice">${t("sampleNote")}</div>`:viol}${statCards(r,all)}
  <div class="row noprint" style="margin-bottom:12px">${sel("year",t("filterYear"),[[4,4],[5,5]])}${sel("spec",t("filterSpec"),SPECS.map(s=>[s,t(s)]))}${sel("ins",t("filterIns"),D.instructors.map(x=>[x.id,nm(x)]))}${sel("room",t("filterRoom"),D.rooms.map(x=>[x.id,nm(x)]))}
  <span class="grow"></span><button class="btn primary" data-act="pdf">${t("pdf")}</button><button class="btn" data-act="csv">${t("csv")}</button><button class="btn" data-act="print">${t("print")}</button></div>
  <div class="card"><div class="head"><h3>${esc(S.name)}</h3><div class="row">${SPECS.map(s=>`<span class="badge ${s}">■ ${t(s)}</span>`).join("")}</div></div>
  <div class="scroll"><table class="week"><thead><tr><th>${t("day")}</th>${[...Array(SLOTS)].map((_,i)=>`<th>${range(i,1)}</th>`).join("")}</tr></thead><tbody>${body}</tbody></table></div></div>
  <div class="card"><div class="head"><h3>${t("details")}</h3><span class="badge">${rows.length}</span></div><div class="scroll"><table><thead><tr>${["day","time","course","kind","group","year","spec","teacher","place"].map(k=>`<th>${t(k)}</th>`).join("")}</tr></thead><tbody>
  ${rows.map(e=>`<tr><td>${t(e.day)}</td><td>${range(e.start,e.s.duration)}</td><td>${esc(nm(byId("courses",e.s.course_id)))}</td><td>${t(e.s.kind==="lab"?"lab":"lecture")}</td><td>${e.s.group??"—"}</td><td>${e.s.year}</td><td>${e.s.specializations.map(s=>`<span class="badge ${s}">${t(s)}</span>`).join(" ")}</td><td>${esc(nm(byId("instructors",e.s.instructor_id)))}</td><td>${esc(nm(byId("rooms",e.room_id)))}</td></tr>`).join("")}
  </tbody></table></div></div>`;
},

/* ---------- archive ---------- */
async archive(){
  const [problems,runs]=await Promise.all([api("/api/problems"),api("/api/runs")]);
  S.arch={problems,runs};
  const date=d=>`<bdi>${esc(new Date(d).toLocaleString(S.lang==="ar"?"ar-SY":"en-GB"))}</bdi>`;
  const table=(kind,list,extra)=>list.length?`<div class="scroll"><table><thead><tr><th>${t("name")}</th>${kind==="runs"?`<th>${t("status")}</th>`:""}<th>${t("courses")}</th><th>${t("date")}</th><th></th></tr></thead><tbody>
    ${list.map((x,i)=>`<tr><td><b>${esc(x.name)}</b></td>${extra?extra(x):""}<td>${x.data.courses?.length??0}</td><td>${date(x.updated||x.created)}</td><td><div class="row"><button class="btn small" data-act="openArch" data-k="${kind}" data-i="${i}">${t("open")}</button><button class="btn small danger" data-act="delArch" data-k="${kind}" data-i="${i}">${t("del")}</button></div></td></tr>`).join("")}</tbody></table></div>`:`<p class="muted">${t("empty")}</p>`;
  return `<div class="card"><div class="head"><h3>${t("savedProblems")}</h3></div>${table("problems",problems)}</div>
  <div class="card"><div class="head"><h3>${t("runs")}</h3></div>${table("runs",runs,x=>`<td><span class="badge ${statusClass(x.result.status)}">${t(x.result.status)}</span></td>`)}</div>`;
},

/* ---------- team ---------- */
async team(){
  const tasks=await api("/api/tasks"), owners=[...new Set(tasks.map(x=>x.owner))];
  return `<div class="grid">${owners.map(o=>{const mine=tasks.filter(x=>x.owner===o), done=mine.filter(x=>x.done).length;
    return `<div class="card" style="margin:0"><div class="head"><h3><bdi>${esc(o)}</bdi></h3><span class="badge"><bdi dir="ltr">${done} / ${mine.length}</bdi></span></div>
    <div class="bar"><i style="width:${done/mine.length*100}%"></i></div><p class="muted"><bdi dir="ltr">app/core/${esc(mine[0].file)}</bdi></p>
    ${mine.map(x=>`<div style="border-top:1px solid var(--line);padding-top:8px;margin-top:8px"><div class="row"><span class="badge ${x.done?"ok":"warn"}">${t(x.done?"done":"todo")}</span><code dir="ltr">${esc(x.function)}</code></div><div>${t(x.title_key)}</div></div>`).join("")}</div>`}).join("")}</div>`;
}
};

function availSummary(x){
  if(!x.available) return `<span class="badge ok">${t("always")}</span>`;
  const lines=DAYS.filter(d=>x.available[d]?.length).map(d=>{
    const s=[...x.available[d]].sort((a,b)=>a-b), blocks=[];
    s.forEach(i=>{const last=blocks[blocks.length-1];if(last&&last[1]===i)last[1]=i+1;else blocks.push([i,i+1])});
    return `${t(d)}: ${blocks.map(([a,b])=>range(a,b-a)).join(" , ")}`});
  return lines.join("<br>")||`<span class="badge bad">${t("limited")}: 0 ${t("hours")}</span>`;
}
function statCards(r,all){
  const items=[];
  if(all) items.push([t("sessions"),all.length],[t("teachDays"),new Set(all.map(e=>e.day)).size]);
  if(!r.sample_view&&r.stats) items.push([t("nodes"),r.stats.nodes],[t("backtracks"),r.stats.backtracks],[t("timeMs"),r.stats.time_ms.toFixed(1)],[t("memory"),r.stats.memory_kb.toFixed(0)]);
  return `<div class="stats">${items.map(([k,v])=>`<div class="stat"><small>${k}</small><b>${esc(v)}</b></div>`).join("")}</div>`;
}

/* ---------- editor dialog ---------- */
function editor(i){
  const tab=S.tab, D=S.data, isNew=i<0;
  const x=isNew?(tab==="courses"?{year:4,specializations:["AI"],lecture:{duration:2},lab:{groups:1,duration:2,instructors:[]}}:tab==="rooms"?{type:"hall",available:null}:{role:"doctor",available:null,preferred:null}):clone(D[tab][i]);
  const field=(n,label,v,extra="")=>`<label>${label}<input name="${n}" value="${esc(v)}" ${extra}></label>`;
  const select=(n,label,v,opts)=>`<label>${label}<select name="${n}">${opts.map(([val,l])=>`<option value="${esc(val)}" ${val==v?"selected":""}>${esc(l)}</option>`).join("")}</select></label>`;
  let html=`<div class="form">${field("id",t("id"),x.id||"",isNew?'maxlength="30" dir="ltr"':'readonly dir="ltr"')}${field("name_ar",t("nameAr"),x.name_ar||"")}${field("name_en",t("nameEn"),x.name_en||"")}`;
  if(tab==="courses"){
    const people=D.instructors.map(p=>[p.id,nm(p)]), dur=[[2,2],[3,3]];
    html+=`${select("year",t("year"),x.year,[[4,4],[5,5]])}${select("lec_ins",t("lecturer"),x.lecture.instructor,people)}${select("lec_dur",t("lecDur"),x.lecture.duration,dur)}
    ${field("groups",t("groups"),x.lab.groups,'type="number" min="0" max="10"')}${select("lab_dur",t("labDur"),x.lab.duration||2,dur)}</div>
    <fieldset><legend>${t("spec")}</legend>${SPECS.map(s=>`<label class="check"><input type="checkbox" name="spec" value="${s}" ${x.specializations.includes(s)?"checked":""}>${t(s)}</label>`).join("")}</fieldset>
    <fieldset><legend>${t("engineers")}</legend>${people.map(([id,l])=>`<label class="check"><input type="checkbox" name="eng" value="${esc(id)}" ${x.lab.instructors?.includes(id)?"checked":""}>${esc(l)}</label>`).join("")}</fieldset>`;
  }else{
    const room=tab==="rooms";
    html+=room?select("type",t("type"),x.type,[["hall",t("hall")],["lab",t("lab")]]):select("role",t("role"),x.role,[["doctor",t("doctor")],["engineer",t("engineer")]]);
    const val=(d,s)=>x.available&&!x.available[d]?.includes(s)?0:(x.preferred?.[d]?.includes(s)?2:1);
    html+=`</div><fieldset><legend>${t("availability")}</legend><p class="muted">${t(room?"legendRoom":"legendIns")}</p><div class="scroll"><table class="avail"><tr><th></th>${[...Array(SLOTS)].map((_,s)=>`<th dir="ltr">${time(s)}</th>`).join("")}</tr>
    ${DAYS.map(d=>`<tr><th>${t(d)}</th>${[...Array(SLOTS)].map((_,s)=>{const v=val(d,s);return `<td><button type="button" data-cell="${d}:${s}" data-v="${v}" data-max="${room?2:3}" aria-label="${t(d)} ${time(s)}">${"✕✓★"[v]}</button></td>`}).join("")}</tr>`).join("")}</table></div></fieldset>`;
  }
  const dlg=$("#dlg");
  dlg.innerHTML=`<form><h3 style="margin-bottom:12px">${t(isNew?"add":"edit")} — ${t(tab)}</h3>${html}<div class="row" style="margin-top:16px;justify-content:flex-end"><button type="button" class="btn" data-close>${t("cancel")}</button><button class="btn primary">${t("ok")}</button></div></form>`;
  dlg.querySelector("form").onsubmit=e=>{
    e.preventDefault();const f=e.target.elements, id=f.id.value.trim();
    if(!/^[A-Za-z0-9_-]{1,30}$/.test(id)) return toast(t("badId"));
    if(isNew&&D[tab].some(y=>y.id===id)) return toast(t("dupId"));
    const o={id,name_ar:f.name_ar.value.trim(),name_en:f.name_en.value.trim()};
    if(tab==="courses"){
      const checked=n=>[...dlg.querySelectorAll(`[name=${n}]:checked`)].map(c=>c.value);
      Object.assign(o,{year:+f.year.value,specializations:checked("spec"),lecture:{instructor:f.lec_ins.value,duration:+f.lec_dur.value},
        lab:{groups:+f.groups.value,duration:+f.lab_dur.value,instructors:checked("eng")}});
    }else{
      const av={},pref={};DAYS.forEach(d=>{av[d]=[];pref[d]=[]});
      dlg.querySelectorAll("[data-cell]").forEach(b=>{const [d,s]=b.dataset.cell.split(":");if(+b.dataset.v>0)av[d].push(+s);if(+b.dataset.v===2)pref[d].push(+s)});
      o.available=DAYS.every(d=>av[d].length===SLOTS)?null:av;
      if(tab==="rooms")o.type=f.type.value; else{o.role=f.role.value;o.preferred=DAYS.some(d=>pref[d].length)?pref:null}
    }
    if(isNew)D[tab].push(o);else D[tab][i]=o;
    S.result=null;persist();dlg.close();render();
  };
  dlg.showModal();
}
$("#dlg").addEventListener("click",e=>{
  const c=e.target.closest("[data-cell]");
  if(c){const v=(+c.dataset.v+1)%+c.dataset.max;c.dataset.v=v;c.textContent="✕✓★"[v]}
  if(e.target.closest("[data-close]"))$("#dlg").close();
});

/* ---------- PDF ---------- */
function pdfDialog(){
  const r=S.result, data=S.snapshot, F=S.filter, list=PDF.cohorts(r), opts=store.get("pdfOpts",{academicYear:"2026-2027",semester:"sem1"});
  const dlg=$("#dlg");
  dlg.innerHTML=`<form><h3 style="margin-bottom:12px">${t("pdfTitle")}</h3><div class="form">
  <label>${t("academicInput")}<input name="academicYear" dir="ltr" maxlength="20" value="${esc(opts.academicYear)}"></label>
  <label>${t("semesterInput")}<select name="semester">${["sem1","sem2"].map(v=>`<option value="${v}" ${opts.semester===v?"selected":""}>${t(v)}</option>`).join("")}</select></label></div>
  <fieldset><legend>${t("pdfPages")}</legend>${list.map((c,i)=>`<label class="check"><input type="checkbox" name="page" value="${i}" ${(!F.year||F.year==c.year)&&(!F.spec||F.spec===c.spec)?"checked":""}>${t("yearName")} ${t("y"+c.year)} — ${t(c.spec)}</label>`).join("")}</fieldset>
  <div class="row" style="margin-top:16px;justify-content:flex-end"><button type="button" class="btn" data-close>${t("cancel")}</button><button class="btn primary">${t("download")}</button></div></form>`;
  dlg.querySelector("form").onsubmit=async e=>{
    e.preventDefault();
    const pages=[...dlg.querySelectorAll("[name=page]:checked")].map(x=>list[x.value]);
    if(!pages.length) return toast(t("choosePage"));
    const f=e.target.elements, chosen={academicYear:f.academicYear.value.trim(),semester:f.semester.value};
    store.set("pdfOpts",chosen);
    try{
      const blob=await PDF.create(pages,r,data,{academicYear:chosen.academicYear,semester:t(chosen.semester),
        note:r.sample_view?t("sampleStamp"):r.violations?.length?t("violStamp"):""});
      download(pages.length===1?`timetable_Y${pages[0].year}_${pages[0].spec}.pdf`:"timetable.pdf",blob,"application/pdf");
      dlg.close();
    }catch(err){toast(err.message)}
  };
  dlg.showModal();
}

/* ---------- actions ---------- */
async function solve(data,name){
  const snapshot=clone(data), result=await api("/api/solve",{data:snapshot,name});
  return {snapshot,result};
}
async function runCase(c){const x=await solve(c.data,caseTitle(c));S.outcomes[c.id]=x.result.status;return x}
function download(name,text,type){
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
const caseTitle=c=>t(c.title_key);
const replaceOk=()=>!S.data.courses.length||confirm(t("unsaved"));
const ACT={
  nav:el=>{S.view=el.dataset.v},
  tab:el=>{S.tab=el.dataset.v},
  loadCase:el=>{const c=S.cases[el.dataset.i];if(!replaceOk())return;setProblem(c.data,caseTitle(c));S.view="data";toast(t("loaded"))},
  runCase:async el=>{const c=S.cases[el.dataset.i];if(!replaceOk())return;const x=await runCase(c);setProblem(c.data,caseTitle(c));Object.assign(S,x);S.view="timetable"},
  runAll:async()=>{for(const c of S.cases)await runCase(c)},
  new:()=>{if(replaceOk())setProblem(emptyData(),"")},
  edit:el=>{editor(+el.dataset.i);return false},
  remove:el=>{const list=S.data[S.tab], item=list[el.dataset.i];
    if(S.tab==="instructors"&&S.data.courses.some(c=>c.lecture.instructor===item.id||c.lab.instructors.includes(item.id)))return toast(t("inUse"));
    if(!confirm(t("confirmDel")))return;list.splice(el.dataset.i,1);S.result=null;persist()},
  export:()=>{download("problem.json",JSON.stringify(S.data,null,2),"application/json");return false},
  import:()=>{$("#file").click();return false},
  sample:()=>{const s=S.result.sample;S.result={status:"solved",sample_view:true,...s}},
  print:()=>{window.print();return false},
  pdf:()=>{pdfDialog();return false},
  csv:()=>{
    const r=S.result, D=S.snapshot, sess=Object.fromEntries(r.sessions.map(s=>[s.id,s])), find=(k,id)=>nm(D[k].find(x=>x.id===id));
    const q=v=>{v=String(v);if(/^[=+\-@]/.test(v))v="'"+v;return `"${v.replace(/"/g,'""')}"`};
    const lines=[["day","time","course","kind","group","year","spec","teacher","place"].map(t),
      ...r.placements.map(p=>{const s=sess[p.session_id];return [t(p.day),`${time(p.start)}-${time(p.start+s.duration)}`,find("courses",s.course_id),t(s.kind),s.group??"",s.year,s.specializations.map(t).join(" / "),find("instructors",s.instructor_id),find("rooms",p.room_id)]})];
    download("timetable.csv","\ufeff"+lines.map(l=>l.map(q).join(",")).join("\r\n"),"text/csv;charset=utf-8");return false},
  detail:el=>{
    const r=S.result,D=S.snapshot,p=r.placements.find(x=>x.session_id===el.dataset.id),s=r.sessions.find(x=>x.id===p.session_id),find=(k,id)=>D[k].find(x=>x.id===id);
    const rows=[[t("day"),t(p.day)],[t("time"),range(p.start,s.duration)],[t("kind"),t(s.kind)],[t("group"),s.group?`<bdi dir="ltr">${s.group} / ${s.groups_total}</bdi>`:"—"],[t("year"),s.year],[t("spec"),s.specializations.map(t).join(t("listSeparator"))],[t("teacher"),esc(nm(find("instructors",s.instructor_id)))],[t("place"),esc(nm(find("rooms",p.room_id)))]];
    $("#dlg").innerHTML=`<h3 style="margin-bottom:12px">${esc(nm(find("courses",s.course_id)))}</h3><dl>${rows.map(([k,v])=>`<dt>${k}</dt><dd>${v}</dd>`).join("")}</dl><div class="row" style="justify-content:flex-end;margin-top:14px"><button class="btn" data-close>${t("close")}</button></div>`;
    $("#dlg").showModal();return false},
  openArch:el=>{const x=S.arch[el.dataset.k][el.dataset.i];if(!replaceOk())return;
    setProblem(x.data,x.name,el.dataset.k==="problems"?x.id:null);
    if(el.dataset.k==="runs"){S.snapshot=clone(x.data);S.result=x.result;S.view="timetable"}else S.view="data";toast(t("loaded"))},
  delArch:async el=>{const x=S.arch[el.dataset.k][el.dataset.i];if(!confirm(t("confirmDel")))return;
    await api("/api/delete",{table:el.dataset.k,id:x.id});if(el.dataset.k==="problems"&&S.pid===x.id){S.pid=null;persist()}}
};
document.addEventListener("click",async e=>{
  const el=e.target.closest("[data-act]");if(!el)return;
  el.disabled=true;
  try{ if(await ACT[el.dataset.act](el)!==false) await render(); }
  catch(err){toast(err.message)}
  finally{el.disabled=false}
});
document.addEventListener("change",async e=>{
  if(e.target.dataset.filter){S.filter[e.target.dataset.filter]=e.target.value;render()}
  if(e.target.id==="file"&&e.target.files[0]){
    try{const data=JSON.parse(await e.target.files[0].text());
      const {errors}=await api("/api/validate",{data});
      if(errors.length)return toast(validationMessage(errors[0]));
      if(replaceOk()){setProblem(data,e.target.files[0].name.replace(/\.json$/i,""));render()}
    }catch{toast(t("badFile"))}
  }
});
$("#pname").addEventListener("input",e=>{S.name=e.target.value;persist()});
$("#lang").onclick=()=>{S.lang=S.lang==="ar"?"en":"ar";store.set("lang",S.lang);render()};
$("#theme").onclick=()=>{S.theme=S.theme==="dark"?"light":"dark";store.set("theme",S.theme);render()};
$("#save").onclick=async()=>{
  if(!S.name.trim())return toast(t("needName"));
  try{S.pid=(await api("/api/problems",{id:S.pid,name:S.name,data:S.data})).id;persist();toast(t("saved"));if(S.view==="archive")render()}
  catch(e){toast(e.message)}
};
$("#solve").onclick=async e=>{
  const b=e.currentTarget;b.disabled=true;b.textContent=t("solving");
  try{Object.assign(S,await solve(S.data,S.name||"-"));S.view="timetable"}catch(err){toast(err.message)}
  b.disabled=false;render();
};
I18N_READY.then(render).catch(error=>{$("#view").textContent=error.message});
