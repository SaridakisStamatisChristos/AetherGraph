'use strict';
const $=id=>document.getElementById(id);
let token='',project='',state=null,scene=null,cy=null,otherCy=null,result=null,runId=null,job=null,epoch=0,sceneEpoch=0,examples={},preview=null,replayRows=null,traceTimer=null;
async function api(url,body){
 const opt=body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-Aether-Token':token},body:JSON.stringify(body)};
 const response=await fetch('/api/v1'+url,opt),data=await response.json();if(!response.ok)throw Error(data.error||JSON.stringify(data.detail)||response.status);return data;
}
const purl=s=>'/projects/'+encodeURIComponent(project)+s;
const status=s=>$('status').textContent=s;
function opts(el,values){el.replaceChildren();for(const [v,label] of values){const o=document.createElement('option');o.value=v;o.textContent=label;el.append(o)}}
function exactJSON(raw){
 // Inspect numeric tokens outside quoted strings before native parsing. Large integers require canonical decimal strings.
 const tokens=raw.match(/"(?:\\.|[^"\\])*"|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/g)||[];
 for(const t of tokens){if(t[0]==='"')continue;const n=Number(t);if(!Number.isFinite(n)||(Number.isInteger(n)&&!Number.isSafeInteger(n)))throw Error('Unsafe number: quote exact int64 decimal values');}
 return JSON.parse(raw);
}
function guard(fn){return async()=>{try{await fn()}catch(e){status(e.message)}}}
function stopTrace(){if(traceTimer!==null){clearInterval(traceTimer);traceTimer=null}}
async function refresh(){const projects=await api('/projects');opts($('projects'),projects.map(x=>[x,x]));if(projects.includes(project))$('projects').value=project;else project=projects[0]||'';if(project)await load()}
function methodOptions(){if(!state)return;const m=$('methods').value,g=state.graph,ids=g.nodes.map(x=>x.id),fields=Object.keys(g.attribute_schema);let o={};
 if(m.startsWith('shortest.')||m.startsWith('traversal.')){o.source=ids[0];o.target=ids.at(-1)}
 if(m.startsWith('shortest.')||m==='spanning.kruskal')o.field=fields.find(k=>g.attribute_schema[k].role==='cost')||fields[0];
 if(m==='flow.maximum')o={source:ids[0],sink:ids.at(-1),field:fields.find(k=>g.attribute_schema[k].role==='capacity')||fields[0]};
 if(m.startsWith('community.'))o={seed:0,gamma:1};
 if(m==='metrics.pagerank')o={alpha:.85,tolerance:1e-10};
 const template=examples[g.id];if(template&&template.method===m)o=template.options;
 $('options').value=JSON.stringify(o,null,2);const cap=state.methods.find(x=>x.id===m);$('methodHint').textContent=cap?'Domain: '+cap.domain+' · '+cap.complexity+' · '+cap.evidence+' · required: '+cap.required.join(', ')+' · options: '+cap.options.join(', '):'';
}
async function load(revision='',keepResult=false){stopTrace();const e=++epoch;const data=await api(purl('/graph')+(revision?'?revision='+encodeURIComponent(revision):''));if(e!==epoch)return;state=data;replayRows=null;
 if(!keepResult){result=null;runId=null;$('traceState').textContent='';$('result').textContent='';$('charts').replaceChildren();$('frame').value=0;$('frame').max=0;$('frameLabel').textContent='';$('diff').textContent='';if(otherCy){otherCy.destroy();otherCy=null}}
 opts($('revisions'),data.manifest.revisions.map(x=>[x.hash,x.hash.slice(0,12)+(x.hash===data.manifest.active?' · active':'')]));$('revisions').value=data.hash;
 opts($('savedRuns'),data.manifest.runs.map(x=>[x,x.slice(0,12)]));opts($('savedAnalyses'),(data.manifest.analyses||[]).map(x=>[x,x.slice(0,12)]));opts($('methods'),data.methods.filter(x=>x.applicable).map(x=>[x.id,x.id]));
 const example=examples[data.graph.id];if(example&&data.methods.some(x=>x.id===example.method&&x.applicable))$('methods').value=example.method;
 methodOptions();const pref=data.manifest.scenes?.[data.hash];if(pref){$('layout').value=pref.layout||'circular';$('theme').value=pref.theme||'paper'}
 await refreshScene(pref?.pinned);if(e===epoch){table();matrix();$('revisionBadge').textContent=data.hash.slice(0,16);$('graphTitle').textContent=data.graph.id+' · '+data.graph.kind}
}
function elements(s,g,fixedExtent){
 const c=s.colors,ns=s.nodes.slice(0,2000),ids=new Set(ns.map(n=>n.id)),es=s.edges.filter(x=>ids.has(x.source)&&ids.has(x.target)).slice(0,10000),nodeMap=new Map(g.nodes.map(x=>[x.id,x])),edgeMap=new Map(g.edges.map(x=>[x.id,x]));
 const member=new Map(ns.filter(n=>n.community!==null&&n.community!==undefined).map(n=>[n.id,n.community]));
 const palette=['#327b8b','#a55d87','#c68e37','#647dbe','#799a50','#9f6b58','#4f9eae','#9a87af'];
 const maxExtent=Math.max(1,...ns.map(n=>Math.max(Math.abs(n.position[0]),Math.abs(n.position[1])))),factor=180/(fixedExtent||maxExtent);
 return [...ns.map(n=>({group:'nodes',data:{id:'n:'+n.id,raw:n.id,label:ns.length<=100?n.label:'',record:nodeMap.get(n.id),size:Math.sqrt(n.area)*2.3,color:n.selected?c.highlight:member.has(n.id)?palette[member.get(n.id)%palette.length]:c.node},position:{x:n.position[0]*factor,y:-n.position[1]*factor}})),
 ...es.map(e=>({group:'edges',data:{id:'e:'+e.id,raw:e.id,source:'n:'+e.source,target:'n:'+e.target,record:edgeMap.get(e.id),color:e.cut?c.foreground:e.selected?c.highlight:c.edge,width:e.selected?3.5:1.6,cut:e.cut?'dashed':'solid',label:e.flow!==undefined&&e.flow!==null?String(e.flow)+'/'+String(e.capacity):s.edge_field&&es.length<=40?String(e.attributes?.[s.edge_field]??''):'',arrow:g.kind.startsWith('directed')?'triangle':'none'}}))];
}
function showGraph(s,g,container,old,fixedExtent){
 if(old)old.destroy();container.style.backgroundColor=s.colors.background;
 const inst=cytoscape({container,elements:elements(s,g,fixedExtent),layout:{name:'preset',fit:true,padding:40},minZoom:.05,maxZoom:8,wheelSensitivity:.2,style:[
 {selector:'node',style:{'background-color':'data(color)',width:'data(size)',height:'data(size)',label:'data(label)','font-size':11,color:s.colors.foreground,'text-valign':'top','text-margin-y':-5,'border-color':s.colors.foreground,'border-width':.8}},
 {selector:'edge',style:{width:'data(width)','line-color':'data(color)','target-arrow-color':'data(color)','target-arrow-shape':'data(arrow)','curve-style':'bezier','control-point-step-size':40,'arrow-scale':.9,'line-style':'data(cut)',label:'data(label)','font-size':10,color:s.colors.foreground,'text-background-color':s.colors.background,'text-background-opacity':1,'text-background-padding':2}},
 {selector:':selected',style:{'border-width':3,'border-color':'#eea145','line-color':'#eea145','target-arrow-color':'#eea145'}},
 {selector:'.trace',style:{'background-color':'#e18a43','line-color':'#e18a43','target-arrow-color':'#e18a43','border-width':3}}
 ]});
 inst.on('tap','node,edge',e=>inspect(e.target.data('record'),e.target.group()==='edges'));
 return inst;
}
async function refreshScene(pinned){
 if(!state)return;const e=epoch,sid=++sceneEpoch,g=state.graph;
 // Preview cap is explicit; scientific operations always use complete graph.
 let s;
 if(g.nodes.length>2000||g.edges.length>10000){
  const ns=g.nodes.slice(0,2000),ids=new Set(ns.map(x=>x.id)),es=g.edges.filter(x=>ids.has(x.source)&&ids.has(x.target)).slice(0,10000);
  const c={background:'#faf7ef',foreground:'#243447',node:'#327b8b',edge:'#8b9ca4',highlight:'#bd632f'};
  s={colors:c,nodes:ns.map((n,i)=>({id:n.id,label:n.label,position:[Math.cos(2*Math.PI*i/ns.length),Math.sin(2*Math.PI*i/ns.length)],area:90})),edges:es.map(x=>({id:x.id,source:x.source,target:x.target})),status:'Visual preview only'};
 }else{s=await api(purl('/scene'),{revision:state.hash,run_id:runId,options:{layout:$('layout').value,theme:$('theme').value,seed:0,pinned:pinned||{}}})}
 if(e!==epoch||sid!==sceneEpoch)return;scene=s;cy=showGraph(s,g,$('canvas'),cy);
 $('counts').textContent=s.nodes.length+'/'+g.nodes.length+' nodes · '+s.edges.length+'/'+g.edges.length+' edges displayed';
 $('legend').textContent=s.status+' · '+(s.legend||'highlight: selected result/trace')+' · layout coordinates are abstract';
}
function inspect(x,isEdge){if(!x)return;$('inspect').textContent=JSON.stringify(x,null,2);$('editId').value=x.id;if(isEdge){$('source').value=x.source;$('target').value=x.target;$('op').value='set_edge_attribute'}else $('op').value='set_node_attribute'}
function table(){if(!state)return;const q=$('search').value.toLowerCase(),el=$('table');el.replaceChildren();const matches=[...state.graph.nodes.map(x=>['n',x]),...state.graph.edges.map(x=>['e',x])].filter(([k,x])=>x.id.toLowerCase().includes(q));$('tableCounts').textContent=Math.min(matches.length,500)+'/'+matches.length+' matches · '+(state.graph.nodes.length+state.graph.edges.length)+' total records';
 for(const [kind,x] of matches.slice(0,500)){const b=document.createElement('button');b.textContent=(kind==='n'?'Node ':'Edge ')+x.id+(kind==='e'?' · '+x.source+' → '+x.target:'');b.onclick=()=>{inspect(x,kind==='e');if(cy){cy.elements().unselect();const item=cy.getElementById(kind+':'+x.id);item.select();if(item.nonempty())cy.center(item)}};el.append(b)}
}
function matrix(){const el=$('matrix');el.replaceChildren();if(!state)return;const g=state.graph,ns=g.nodes;if(ns.length>40){el.textContent='Matrix preview capped at 40 nodes; export graph for complete sparse analysis.';return}
 const counts=new Map();for(const e of g.edges){const key=JSON.stringify([e.source,e.target]);counts.set(key,(counts.get(key)||0)+1);if(!g.kind.startsWith('directed')&&e.source!==e.target){const rev=JSON.stringify([e.target,e.source]);counts.set(rev,(counts.get(rev)||0)+1)}}
 const t=document.createElement('table');for(const [i,n] of [null,...ns].entries()){const tr=document.createElement('tr');for(const [j,m] of [null,...ns].entries()){const cell=document.createElement(i===0||j===0?'th':'td');cell.textContent=i===0?(m?.id||'→'):j===0?n.id:String(counts.get(JSON.stringify([n.id,m.id]))||0);tr.append(cell)}t.append(tr)}el.append(t)
}
function chart(data){const root=$('charts');root.replaceChildren();if(!data)return;
 const candidates=data.degree_histogram?['Degree histogram (count)',Object.entries(data.degree_histogram)]:data.values?['PageRank (probability)',Object.entries(data.values).sort((a,b)=>Number(b[1])-Number(a[1]))]:data.betweenness?['Normalized betweenness',Object.entries(data.betweenness)]:data.groups?['Community sizes (nodes)',data.groups.map((g,i)=>['C'+i,g.length])]:data.flows?['Edge flow (capacity units)',Object.entries(data.flows)]:null;
 if(!candidates)return;const [label,all]=candidates,rows=all.slice(0,12),max=Math.max(1e-20,...rows.map(x=>Number(x[1])));const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 600 '+(42+rows.length*20));
 function item(tag,attr,text){const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attr))e.setAttribute(k,v);if(text!==undefined)e.textContent=text;svg.append(e)}
 item('text',{x:10,y:15},label+' · '+rows.length+'/'+all.length+' displayed');rows.forEach(([k,v],i)=>{const y=30+i*20;item('text',{x:10,y:y+11},String(k).slice(0,18));item('rect',{x:145,y,width:Math.max(0,Number(v)/max*350),height:13});item('text',{x:505,y:y+11},String(v).slice(0,16))});root.append(svg);if(Array.isArray(data.history)&&data.history.length)seriesChart(root,data.history.map((v,i)=>[i+1,v]),'PageRank convergence · L1 iterate change','Iteration','L1 change')
}
function seriesChart(root,rows,title,xLabel,yLabel){const valid=rows.filter(x=>x[1]!==null&&Number.isFinite(Number(x[1])));if(!valid.length)return;const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 600 200');const ys=valid.map(x=>Number(x[1])),lo=Math.min(...ys),hi=Math.max(...ys),span=hi-lo||1;function item(tag,a,t){const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(a))e.setAttribute(k,v);if(t!==undefined)e.textContent=t;svg.append(e)}item('text',{x:10,y:15},title+' · '+valid.length+'/'+rows.length+' observed');item('text',{x:10,y:30},yLabel+' range '+lo.toPrecision(4)+' … '+hi.toPrecision(4));let points=[];function flush(){if(points.length)item('polyline',{points:points.join(' '),fill:'none',stroke:'#57bdc4','stroke-width':2});points=[]}rows.forEach((r,i)=>{if(r[1]===null||!Number.isFinite(Number(r[1]))){flush();return}const x=55+515*i/Math.max(1,rows.length-1),y=166-119*(Number(r[1])-lo)/span;points.push(x+','+y);if(rows.length<=30)item('circle',{cx:x,cy:y,r:3,fill:'#57bdc4'})});flush();item('text',{x:220,y:190},xLabel);root.append(svg)}
function experimentTable(report){const root=$('charts');root.replaceChildren();const t=document.createElement('table');
 const heading=document.createElement('caption');heading.textContent='Observed trials · '+report.counts.completed+' completed / '+report.counts.planned+' planned';t.append(heading);
 const head=document.createElement('tr');for(const v of ['Index','Seed','Status','Parameters']){const c=document.createElement('th');c.textContent=v;head.append(c)}t.append(head);
 for(const row of report.trials){const tr=document.createElement('tr');for(const v of [row.index+':'+row.replicate,row.seed,row.status,JSON.stringify(row.parameters)]){const c=document.createElement('td');c.textContent=String(v);tr.append(c)}t.append(tr)}root.append(t)}
async function displayResult(r,id){if(r.input_hash!==state.hash){await load(r.input_hash,true);if(r.input_hash!==state?.hash)return}result=r;runId=id;const t=state.manifest.timelines?.[id];if(t){$('timelineFrames').value=t.frames;$('timelineFPS').value=t.fps;$('keyframes').value=JSON.stringify(t.keyframes,null,2)}else{$('keyframes').value='[]'}
 $('result').textContent=JSON.stringify(r,null,2);chart(r.data);const trace=r.data.trace||[];$('frame').max=Math.max(0,trace.length);$('frame').value=trace.length;
 $('frameLabel').textContent=trace.length?'Recorded '+trace.length+' events'+(r.data.trace_truncated?' (truncated)':''):'Final result only; no fabricated trace';
 await refreshScene();
}
async function run(kind,options){if(!state)throw Error('Choose a project');const e=epoch,hash=state.hash,owner=project;
 const path=kind==='runs'?'/runs':kind==='experiments'?'/experiments':'/replay';const body={revision:hash,options};if(kind==='runs')body.method=$('methods').value;
 const q=await api('/projects/'+encodeURIComponent(owner)+path,body);if(e!==epoch||owner!==project)return;job=q.job;const id=job;
 for(;;){const r=await api('/jobs/'+id);if(e!==epoch||job!==id)return;status(r.status+(['queued','running'].includes(r.status)?' '+(r.progress?.done||0)+'/'+(r.progress?.total||'?'):''));if(!['queued','running'].includes(r.status)){
  if(r.status==='completed'&&kind==='runs'){await load(hash,true);await displayResult(r.detail,r.run_id)}
  else if(r.status==='completed'&&kind==='replay'){if(r.analysis_id){const list=$('savedAnalyses');const o=document.createElement('option');o.value=r.analysis_id;o.textContent=r.analysis_id.slice(0,12);list.append(o);list.value=r.analysis_id}replayRows=r.detail;$('result').textContent=JSON.stringify(r.detail,null,2);$('frame').max=r.detail.length-1;$('frame').value=0;$('frameLabel').textContent='Snapshot replay · exact event boundaries'}
  else {$('result').textContent=JSON.stringify(r.detail,null,2);if(r.status==='completed'&&kind==='experiments'){if(r.analysis_id){const list=$('savedAnalyses'),o=document.createElement('option');o.value=r.analysis_id;o.textContent=r.analysis_id.slice(0,12);list.append(o);list.value=r.analysis_id}experimentTable(r.detail)}}return}
 await new Promise(r=>setTimeout(r,300))}
}
$('projects').onchange=guard(async()=>{project=$('projects').value;await load()});$('revisions').onchange=guard(()=>load($('revisions').value));$('methods').onchange=methodOptions;
$('create').onclick=guard(async()=>{project=$('name').value;await api('/projects',{id:project,template:$('templates').value});await refresh()});
$('navigate').onclick=guard(async()=>{if(!state)return;await api(purl('/navigate'),{revision:state.hash,expected_hash:state.manifest.active});await load();status('Active revision changed')});
$('stage').onclick=guard(async()=>{if(!state)return;const kind=$('op').value,id=$('editId').value,field=$('field').value;let op={kind};
 if(kind==='add_node')op.node={id,attributes:{}};
 else if(kind==='add_edge')op.edge={id,source:$('source').value,target:$('target').value,attributes:field?{[field]:exactJSON($('value').value)}:{}};
 else {const edge=kind.includes('edge'),rec=(edge?state.graph.edges:state.graph.nodes).find(x=>x.id===id);if(!rec)throw Error('Unknown ID');op[edge?'edge_id':'node_id']=id;
 if(kind.startsWith('set')){op.field=field;op.new=exactJSON($('value').value);if(Object.hasOwn(rec.attributes,field))op.old=rec.attributes[field];else op.old_missing=true}
 if(kind==='remove_node'&&state.graph.edges.some(x=>x.source===id||x.target===id)){if(!confirm('Remove incident edges too?'))return;op.cascade=true}}
 const staged=exactJSON($('operations').value);staged.push(op);$('operations').value=JSON.stringify(staged,null,2)
});
$('commit').onclick=guard(async()=>{if(!state)return;await api(purl('/edits'),{expected_hash:state.hash,operations:exactJSON($('operations').value)});$('operations').value='[]';await load();status('Revision committed')});
$('preview').onclick=guard(async()=>{const file=$('importFile').files[0];if(!file||!state)throw Error('Choose project and file');if(file.size>3_000_000)throw Error('Import exceeds browser budget');preview={format:$('format').value,content:await file.text(),options:exactJSON($('importOptions').value),expected_hash:state.hash};const n=$('nodeFile').files[0];if(n)preview.node_content=await n.text();const r=await api(purl('/imports'),preview);$('inspect').textContent=JSON.stringify({hash:r.hash,nodes:r.nodes,edges:r.edges,kind:r.graph.kind},null,2);status('Validated import preview; confirm commit')});
$('importCommit').onclick=guard(async()=>{if(!preview)throw Error('Preview first');await api(purl('/imports'),{...preview,commit:true});preview=null;await load();status('Import committed')});
$('run').onclick=guard(()=>run('runs',exactJSON($('options').value)));$('sweep').onclick=guard(()=>run('experiments',exactJSON($('experiment').value)));$('replay').onclick=guard(()=>run('replay',{events:exactJSON($('events').value),queries:exactJSON($('queries').value)}));
$('cancel').onclick=guard(async()=>{if(job){const r=await api('/jobs/'+job+'/cancel',{});status(r.status)}});
$('openAnalysis').onclick=guard(async()=>{const id=$('savedAnalyses').value,e=epoch;if(!id)return;const a=await api(purl('/analyses/'+id));if(e!==epoch)return;if(a.graph_hash!==state.hash){await load(a.graph_hash);if(state.hash!==a.graph_hash)return}result=null;runId=null;$('result').textContent=JSON.stringify(a.result,null,2);if(a.kind==='experiment')experimentTable(a.result);else{replayRows=a.result;$('frame').max=replayRows.length-1;$('frame').value=0;$('frame').oninput()}status('Saved analysis opened')});
$('openRun').onclick=guard(async()=>{const id=$('savedRuns').value,e=epoch;if(id){const r=await api(purl('/results/'+id));if(e===epoch)await displayResult(r,id)}});
$('compareRun').onclick=guard(async()=>{if(!result||!scene)throw Error('Open a first result');const e=epoch,owner=project,id=$('savedRuns').value,r=await api(purl('/results/'+id));if(e!==epoch)return;const g=(await api('/projects/'+encodeURIComponent(owner)+'/graph?revision='+r.input_hash)).graph;if(e!==epoch)return;
 const ids=new Set(g.nodes.map(n=>n.id));const pinned=Object.fromEntries(scene.nodes.filter(n=>ids.has(n.id)).map(n=>[n.id,n.position]));
 const s=await api(purl('/scene'),{revision:r.input_hash,run_id:id,options:{layout:$('layout').value,theme:$('theme').value,pinned}});if(e!==epoch)return;const extent=Math.max(1,...[...scene.nodes,...s.nodes].map(n=>Math.max(Math.abs(n.position[0]),Math.abs(n.position[1]))));cy=showGraph(scene,state.graph,$('canvas'),cy,extent);otherCy=showGraph(s,g,$('compareCanvas'),otherCy,extent);otherCy.zoom(cy.zoom());otherCy.pan(cy.pan());
 const a=new Map(state.graph.edges.map(e=>[e.id,e])),b=new Map(g.edges.map(e=>[e.id,e]));$('diff').textContent=JSON.stringify({first:result.input_hash,second:r.input_hash,same_graph_and_view:result.input_hash===r.input_hash&&result.view_hash===r.view_hash,comparison_note:result.input_hash===r.input_hash?'Same graph revision; method meanings may differ':'Different revisions; semantic change, not identical-input method comparison',shared_layout_nodes:Object.keys(pinned).length,added:[...b.keys()].filter(k=>!a.has(k)),removed:[...a.keys()].filter(k=>!b.has(k)),changed:[...a.keys()].filter(k=>b.has(k)&&JSON.stringify(a.get(k))!==JSON.stringify(b.get(k))),first_outcome:result.data.outcome,second_outcome:r.data.outcome,first_distance:result.data.distance,second_distance:r.data.distance},null,2)
});
function timelineBody(){if(!state||!runId)throw Error('Open a recorded result first');return {run_id:runId,frames:Number($('timelineFrames').value),fps:Number($('timelineFPS').value),keyframes:exactJSON($('keyframes').value),scene:{layout:$('layout').value,theme:$('theme').value}}}
$('saveTimeline').onclick=guard(async()=>{const body=timelineBody();await api(purl('/timeline'),{...body,frame:0,save:true});state.manifest.timelines??={};state.manifest.timelines[runId]={frames:body.frames,fps:body.fps,keyframes:body.keyframes,scene:body.scene};status('Timeline saved to project')});
$('previewFrame').onclick=guard(async()=>{const s=await api(purl('/timeline'),{...timelineBody(),frame:Number($('timelineFrame').value)});cy=showGraph(s,state.graph,$('canvas'),cy);if(s.camera){const extent=Math.max(1,...s.nodes.map(n=>Math.max(Math.abs(n.position[0]),Math.abs(n.position[1])))),factor=180/extent;cy.zoom(s.camera.zoom);cy.pan({x:cy.width()/2-s.camera.center[0]*factor*cy.zoom(),y:cy.height()/2+s.camera.center[1]*factor*cy.zoom()})}$('frameLabel').textContent=s.annotation||'Presentation frame';if(s.layers?.edges===false)cy.edges().hide();if(s.layers?.labels===false)cy.nodes().style('label','')});
async function exportAnimation(video){const e=epoch,q=await api(purl('/animation'),{...timelineBody(),video});job=q.job;const id=job;for(;;){const r=await api('/jobs/'+id);if(e!==epoch||job!==id)return;status(r.status+' '+(r.progress?.done||0)+'/'+(r.progress?.total||'?'));if(!['queued','running'].includes(r.status)){if(r.status==='completed'){const a=document.createElement('a');a.href=r.detail.url;a.textContent='Download animation ZIP · '+r.detail.video;$('downloads').replaceChildren(a)}else if(r.detail)status(r.detail.reason||r.status);return}await new Promise(r=>setTimeout(r,500))}}
$('exportFrames').onclick=guard(()=>exportAnimation(false));$('exportVideo').onclick=guard(()=>exportAnimation(true));
function showRecordedState(trace,index,method){const labels=new Map(),parents=new Map(),frontier=[],finished=[];for(const e of trace.slice(0,index)){if(e.operation==='discover'){labels.set(e.node,e.distance);if(e.parent!==undefined)parents.set(e.node,[e.parent,e.edge]);frontier.push(e.node)}if(e.operation==='relax'){labels.set(e.node,e.after);if(e.parent!==undefined)parents.set(e.node,[e.parent,e.edge])}if(e.operation==='visit'||e.operation==='settle'||e.operation==='finish'){if(method==='traversal.bfs'&&e.operation==='visit'||method==='traversal.dfs'&&e.operation==='finish'){const i=frontier.indexOf(e.node);if(i>=0)frontier.splice(i,1)}if(e.operation==='finish')finished.push(e.node)}}$('traceState').textContent=JSON.stringify({event:index,frontier_kind:method==='traversal.bfs'?'queue':method==='traversal.dfs'?'stack':'not recorded',frontier:method.startsWith('traversal.')?frontier.slice(0,100):null,labels:Object.fromEntries([...labels].slice(0,100)),parents:Object.fromEntries([...parents].slice(0,100)),finished:finished.slice(0,100),display_cap:100},null,2)}
$('frame').oninput=()=>{if(replayRows){const row=replayRows[Number($('frame').value)];$('frameLabel').textContent='Snapshot tick '+row.tick+' / sequence '+row.sequence+' · '+row.hash.slice(0,12);$('result').textContent=JSON.stringify(row.results,null,2);$('traceState').textContent=JSON.stringify(row.diff||{},null,2);const root=$('charts');root.replaceChildren();seriesChart(root,replayRows.map((r,i)=>[i,r.results[0]?.data?.distance??null]),'Observed path distance by snapshot','Snapshot index','Distance');
 const ns=row.graph.nodes,es=row.graph.edges,colors=scene.colors,prior=new Map(scene.nodes.map(n=>[n.id,n.position]));const s={colors,nodes:ns.slice(0,2000).map((n,i)=>({id:n.id,label:n.label,position:prior.get(n.id)||[Math.cos(2*Math.PI*i/Math.max(1,ns.length)),Math.sin(2*Math.PI*i/Math.max(1,ns.length))],area:90})),edges:es};cy=showGraph(s,row.graph,$('canvas'),cy);return}
 if(!result||!cy)return;const trace=result.data.trace||[],idx=Number($('frame').value);if(!trace.length)return;cy=showGraph({...scene,nodes:scene.nodes.map(n=>({...n,selected:false})),edges:scene.edges.map(e=>({...e,selected:false}))},state.graph,$('canvas'),cy);cy.elements().removeClass('trace');for(const event of trace.slice(0,idx)){if(event.node&&['discover','settle','relax','visit'].includes(event.operation))cy.getElementById('n:'+event.node).addClass('trace');if(event.edge&&['discover','relax'].includes(event.operation))cy.getElementById('e:'+event.edge).addClass('trace')}
 showRecordedState(trace,idx,result.method);$('frameLabel').textContent=idx+'/'+trace.length+' recorded events'+(idx?' · '+trace[idx-1].operation:'')+(result.data.trace_truncated?' · bounded prefix':'')
};
$('play').onclick=()=>{if(traceTimer!==null){stopTrace();return}const el=$('frame');el.value=0;el.oninput();traceTimer=setInterval(()=>{if(Number(el.value)>=Number(el.max)){stopTrace();return}el.value=Number(el.value)+1;el.oninput()},180)};
$('focusView').onclick=guard(async()=>{if(!state||!scene)return;const q=$('search').value.toLowerCase();if(!q)throw Error('Enter a node or edge ID');const g=state.graph,ids=new Set(g.nodes.filter(n=>n.id.toLowerCase().includes(q)).map(n=>n.id));for(const e of g.edges)if(e.id.toLowerCase().includes(q)){ids.add(e.source);ids.add(e.target)}const seeds=new Set(ids);for(const e of g.edges)if(seeds.has(e.source)||seeds.has(e.target)){ids.add(e.source);ids.add(e.target)}const ns=g.nodes.filter(n=>ids.has(n.id)).slice(0,2000),keep=new Set(ns.map(n=>n.id)),es=g.edges.filter(e=>keep.has(e.source)&&keep.has(e.target)).slice(0,10000),prior=new Map(scene.nodes.map(n=>[n.id,n]));const s={...scene,nodes:ns.map((n,i)=>prior.get(n.id)||{id:n.id,label:n.label,position:[Math.cos(2*Math.PI*i/Math.max(1,ns.length)),Math.sin(2*Math.PI*i/Math.max(1,ns.length))],area:90}),edges:es.map(e=>scene.edges.find(x=>x.id===e.id)||e)};cy=showGraph(s,g,$('canvas'),cy);$('counts').textContent=ns.length+'/'+g.nodes.length+' nodes · '+es.length+'/'+g.edges.length+' edges displayed (focused visual subset; scientific revision unchanged)'});
$('resetView').onclick=guard(()=>refreshScene());
$('search').oninput=table;$('fit').onclick=()=>cy?.fit(undefined,35);$('zoomIn').onclick=()=>cy?.zoom(Math.min(8,cy.zoom()*1.25));$('zoomOut').onclick=()=>cy?.zoom(Math.max(.05,cy.zoom()/1.25));$('layout').onchange=guard(()=>refreshScene());$('theme').onchange=guard(()=>refreshScene());
$('saveLayout').onclick=guard(async()=>{if(!cy||!scene)return;const extent=Math.max(1,...scene.nodes.map(n=>Math.max(Math.abs(n.position[0]),Math.abs(n.position[1])))),factor=180/extent,pinned={};cy.nodes().forEach(n=>{const p=n.position();pinned[n.data('raw')]=[p.x/factor,-p.y/factor]});await api(purl('/scene'),{revision:state.hash,options:{layout:$('layout').value,theme:$('theme').value,seed:0,pinned},save:true});status('Display positions saved without graph mutation')});
for(const [id,format] of [['svgExport','svg'],['pngExport','png'],['jsonExport','json']])$(id).onclick=guard(async()=>{if(!state)return;const r=await api(purl('/exports'),{revision:state.hash,run_id:runId,format,options:{layout:$('layout').value,theme:$('theme').value}});const a=document.createElement('a');a.href=r.url;a.textContent='Download '+format.toUpperCase()+' · '+r.sha256.slice(0,10);$('downloads').replaceChildren(a)});
(async()=>{try{token=(await api('/health')).token;examples=await api('/examples');opts($('templates'),Object.keys(examples).map(x=>[x,x]));await refresh();if(!project){project='network-lab';await api('/projects',{id:project,template:'shortest-paths'});await refresh()}status('Offline workspace ready')}catch(e){status(e.message)}})();
