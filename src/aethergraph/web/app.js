'use strict';
const $=id=>document.getElementById(id);
let token='',project='',state=null,job=null,epoch=0,zoom=1,selected=null;
async function api(url,body){
 const opt=body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-Aether-Token':token},body:JSON.stringify(body)};
 const response=await fetch('/api/v1'+url,opt),data=await response.json();if(!response.ok)throw Error(data.error||data.detail||response.status);return data;
}
function status(s){$('status').textContent=s}
function opts(el,values){el.replaceChildren();for(const [v,label] of values){const o=document.createElement('option');o.value=v;o.textContent=label;el.append(o)}}
async function refresh(){const projects=await api('/projects');opts($('projects'),projects.map(x=>[x,x]));if(projects.includes(project))$('projects').value=project;else project=projects[0]||'';if(project)await load()}
async function load(revision=''){const e=++epoch;const data=await api('/projects/'+encodeURIComponent(project)+'/graph'+(revision?'?revision='+encodeURIComponent(revision):''));if(e!==epoch)return;state=data;selected=null;$('result').textContent='';opts($('revisions'),data.manifest.revisions.map(x=>[x.hash,x.hash.slice(0,12)]));$('revisions').value=data.hash;opts($('methods'),data.methods.filter(x=>x.applicable).map(x=>[x.id,x.id]));draw()}
function svg(tag,attrs){const el=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);return el}
function inspect(x){selected=x.id;$('inspect').textContent=JSON.stringify(x,null,2);draw()}
function draw(){if(!state)return;const g=state.graph,canvas=$('canvas'),search=$('search').value.toLowerCase();canvas.replaceChildren();canvas.setAttribute('viewBox',[(800-800/zoom)/2,(520-520/zoom)/2,800/zoom,520/zoom].join(' '));
 const defs=svg('defs',{}),marker=svg('marker',{id:'arrow',markerWidth:8,markerHeight:8,refX:7,refY:4,orient:'auto'});marker.append(svg('path',{d:'M0 0 L8 4 L0 8 Z',fill:'#8da7b7'}));defs.append(marker);canvas.append(defs);
 const ns=g.nodes.slice(0,2000),pos=new Map(ns.map((n,i)=>[n.id,[400+300*Math.cos(i*2*Math.PI/Math.max(1,ns.length)),260+190*Math.sin(i*2*Math.PI/Math.max(1,ns.length))]]));
 const es=g.edges.filter(e=>pos.has(e.source)&&pos.has(e.target)).slice(0,10000),pairs=new Map();
 for(const e of es){const pair=JSON.stringify([e.source,e.target].sort());if(!pairs.has(pair))pairs.set(pair,[]);pairs.get(pair).push(e.id)}
 for(const e of es){let [x,y]=pos.get(e.source),[a,b]=pos.get(e.target);const pair=JSON.stringify([e.source,e.target].sort()),siblings=pairs.get(pair),idx=siblings.indexOf(e.id);let d;
 if(e.source===e.target){const r=24+idx*12;d='M '+x+' '+(y-10)+' C '+(x-r)+' '+(y-r*2)+' '+(x+r)+' '+(y-r*2)+' '+(x+10)+' '+y}
 else {const dx=a-x,dy=b-y,len=Math.hypot(dx,dy)||1,off=(idx-(siblings.length-1)/2)*24*(e.source>e.target?-1:1);d='M '+(x+dx/len*10)+' '+(y+dy/len*10)+' Q '+((x+a)/2-dy/len*off)+' '+((y+b)/2+dx/len*off)+' '+(a-dx/len*12)+' '+(b-dy/len*12)}
 const attrs={d,class:'edge'+(selected===e.id?' selected':''),tabindex:0,'aria-label':'Edge '+e.id};if(g.kind.startsWith('directed'))attrs['marker-end']='url(#arrow)';const path=svg('path',attrs);path.addEventListener('click',()=>inspect(e));path.addEventListener('keydown',v=>{if(v.key==='Enter')inspect(e)});canvas.append(path)}
 for(const n of ns){const [x,y]=pos.get(n.id),circle=svg('circle',{cx:x,cy:y,r:10,class:selected===n.id?'selected':'',tabindex:0,'aria-label':'Node '+n.id});circle.addEventListener('click',()=>inspect(n));circle.addEventListener('keydown',v=>{if(v.key==='Enter')inspect(n)});canvas.append(circle);if(ns.length<=100){const t=svg('text',{x,y:y-15,'text-anchor':'middle'});t.textContent=n.label;canvas.append(t)}}
 $('graphTitle').textContent=g.id+' · '+g.kind;$('counts').textContent=ns.length+'/'+g.nodes.length+' nodes · '+es.length+'/'+g.edges.length+' edges displayed';const table=$('table');table.replaceChildren();for(const x of [...g.nodes,...g.edges].filter(x=>x.id.toLowerCase().includes(search)).slice(0,500)){const b=document.createElement('button');b.textContent=(x.source?'Edge ':'Node ')+x.id+(x.source?' · '+x.source+' → '+x.target:'');b.addEventListener('click',()=>inspect(x));table.append(b)}
}
function guard(fn){return async()=>{try{await fn()}catch(e){status(e.message)}}}
$('projects').onchange=guard(async()=>{project=$('projects').value;await load()});$('revisions').onchange=guard(()=>load($('revisions').value));
$('create').onclick=guard(async()=>{project=$('name').value;await api('/projects',{id:project,template:$('templates').value});await refresh()});
$('commit').onclick=guard(async()=>{if(!state)throw Error('Choose a project');await api('/projects/'+project+'/edits',{expected_hash:state.hash,operations:JSON.parse($('operations').value)});await load();status('Revision committed')});
$('run').onclick=guard(async()=>{if(!state)throw Error('Choose a project');const e=epoch,hash=state.hash;const q=await api('/projects/'+project+'/runs',{revision:hash,method:$('methods').value,options:JSON.parse($('options').value)});job=q.job;const id=job;for(;;){const r=await api('/jobs/'+id);if(e!==epoch||job!==id)return;status(r.status);if(!['queued','running'].includes(r.status)){$('result').textContent=JSON.stringify(r.detail,null,2);return}await new Promise(r=>setTimeout(r,300))}});
$('cancel').onclick=guard(async()=>{if(job){const r=await api('/jobs/'+job+'/cancel',{});status(r.status)}});
$('search').oninput=draw;$('fit').onclick=()=>{zoom=1;draw()};$('zoomIn').onclick=()=>{zoom=Math.min(5,zoom*1.25);draw()};$('zoomOut').onclick=()=>{zoom=Math.max(.5,zoom/1.25);draw()};
(async()=>{try{token=(await api('/health')).token;opts($('templates'),(await api('/examples')).map(x=>[x,x]));await refresh();if(!project)status('Create an editable example to begin.')}catch(e){status(e.message)}})();
