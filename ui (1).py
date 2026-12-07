HOME_HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Ecommerce Intelligent Support &amp; Knowledge Pipeline 2.0</title>
<style>
:root{--bg:#0c0d1a;--panel:#161830;--panel2:#1d1f3d;--line:#2b2e55;--txt:#e9e9f8;--mut:#9496bf;--pur:#7c4dff;--pur2:#a37bff;--ok:#2fd18b;--bad:#ff5d73;--warn:#ffb84d}
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,Arial,sans-serif;background:radial-gradient(1100px 600px at 85% -10%,#2d1b69 0%,transparent 60%),radial-gradient(900px 500px at -10% 110%,#16306e 0%,transparent 55%),var(--bg);background-attachment:fixed;color:var(--txt);display:flex;min-height:100vh}
aside{width:220px;background:rgba(14,15,34,.85);border-right:1px solid var(--line);padding:18px 12px;position:sticky;top:0;height:100vh;flex-shrink:0}
.logo{font-weight:800;font-size:18px;padding:6px 10px 18px}.logo span{color:var(--pur2)}
.nav{display:flex;align-items:center;gap:10px;padding:11px 12px;border-radius:10px;color:var(--mut);cursor:pointer;margin-bottom:4px;font-size:14px}
.nav:hover{background:var(--panel2)}.nav.on{background:linear-gradient(90deg,#6a3df0,#8d5cff);color:#fff;box-shadow:0 4px 16px rgba(124,77,255,.45)}
main{flex:1;padding:22px;min-width:0}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}
.top h1{margin:0;font-size:22px}.pill{background:var(--panel2);border:1px solid var(--line);border-radius:20px;padding:6px 12px;font-size:12px;color:var(--mut)}
.view{display:none}.view.on{display:block}
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:16px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.card{background:linear-gradient(160deg,rgba(46,40,98,.72),rgba(20,22,46,.86));backdrop-filter:blur(8px);border:1px solid rgba(124,77,255,.28);border-radius:16px;padding:16px;box-shadow:0 10px 30px rgba(0,0,0,.35)}
.card h3{margin:0 0 10px;font-size:15px}.sub{color:var(--mut);font-size:13px;margin-bottom:10px}
.kpi .l{color:var(--mut);font-size:12px}.kpi .v{font-size:30px;font-weight:800;margin-top:4px;color:var(--pur2)}
.bar{display:flex;align-items:center;gap:8px;margin:7px 0;font-size:12px}.bar .n{width:130px;color:var(--mut)}
.bar .t{flex:1;background:var(--panel2);border-radius:6px;height:10px}.bar .f{height:10px;border-radius:6px;background:linear-gradient(90deg,var(--pur),var(--pur2))}
.chatwrap{display:grid;grid-template-columns:280px 1fr;gap:14px;height:calc(100vh - 110px)}
.conv{overflow-y:auto}.ci{padding:10px;border-radius:10px;border:1px solid transparent;font-size:13px;margin-bottom:6px;background:var(--panel2)}
.ci b{display:block;font-size:12px;color:var(--pur2);margin-bottom:3px}
.chat{display:flex;flex-direction:column;min-height:0}#msgs{flex:1;overflow-y:auto;display:flex;flex-direction:column;gap:12px;padding:4px}
.msg{max-width:78%;padding:10px 14px;border-radius:14px;font-size:14px;line-height:1.55;white-space:pre-wrap}
.me{align-self:flex-end;background:var(--pur)}.bot{align-self:flex-start;background:var(--panel2);border:1px solid var(--line)}
.meta{font-size:11px;color:var(--mut);margin-top:8px;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.tag{background:#262957;border-radius:10px;padding:2px 8px}.tag.low{background:#4a2a1c;color:var(--warn)}
.act{background:none;border:1px solid var(--line);color:var(--mut);border-radius:8px;padding:2px 8px;font-size:12px;cursor:pointer}
.act:hover{border-color:var(--pur2);color:#fff}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.chips button{background:var(--panel2);border:1px solid var(--line);color:var(--txt);border-radius:20px;padding:6px 12px;font-size:12px;cursor:pointer}
.row{display:flex;gap:8px}input,select{width:100%;padding:10px 12px;border-radius:10px;border:1px solid var(--line);background:#101128;color:#fff;font-size:14px}
button.p{background:var(--pur);border:0;color:#fff;border-radius:10px;padding:10px 18px;font-weight:700;cursor:pointer;white-space:nowrap}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{padding:9px 8px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--mut);font-weight:500}
.st{padding:3px 9px;border-radius:10px;font-size:12px;background:#262957}
.note{background:#12351f;border:1px solid #1f6b3a;border-radius:10px;padding:10px;margin-top:10px;font-size:13px}.note.err{background:#3a1515;border-color:#7a2a2a}
.form{display:grid;gap:8px}

.av{color:#fff;width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,#7c4dff,#47c2ff);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14px;flex-shrink:0}
.chathead{display:flex;gap:10px;align-items:center;padding:10px 12px;margin-bottom:10px;border-radius:12px;background:linear-gradient(90deg,#6a3df0,#8d5cff)}
.ringc{display:flex;justify-content:space-between;align-items:center}.srch{width:200px;border-radius:20px}
.src{font-size:10px;background:#1c3a5e;color:#7fd0ff;border-radius:8px;padding:1px 6px;margin-left:6px}
.me{background:linear-gradient(135deg,#7c4dff,#9a6bff)}
@media(max-width:900px){.srch{display:none}body{flex-direction:column}aside{width:100%;height:auto;position:static;display:flex;gap:6px;overflow-x:auto;padding:10px}.logo{display:none}.nav{white-space:nowrap}
.grid4{grid-template-columns:1fr 1fr}.grid2,.chatwrap{grid-template-columns:1fr}.chatwrap{height:auto}.conv{display:none}#msgs{height:55vh}}
</style></head><body>
<aside><div class="logo" style="font-size:14px;line-height:1.3">&#9889; Ecommerce Intelligent Support<span> &amp; Knowledge Pipeline 2.0</span></div>
<div class="nav on" data-v="dash" onclick="show('dash')">&#128202; Dashboard</div>
<div class="nav" data-v="chat" onclick="show('chat')">&#128172; AI Inbox</div>
<div class="nav" data-v="orders" onclick="show('orders')">&#128230; Orders</div>
<div class="nav" data-v="pipe" onclick="show('pipe')">&#129504; Pipeline</div></aside>
<main>
<div class="top"><h1 id="title">Dashboard</h1><div style="display:flex;gap:10px;align-items:center"><input class="srch" placeholder="Search..."><div class="pill" id="sys">checking...</div><div class="av">A</div><span style="font-size:13px">Enterprise Admin</span></div></div>

<section class="view on" id="v-dash">
 <div class="grid4">
  <div class="card kpi"><div class="l">Total Queries</div><div class="v" id="k1">-</div><svg id="sp1" viewBox="0 0 200 50" preserveAspectRatio="none" style="width:100%;height:46px"></svg></div>
  <div class="card kpi ringc"><div><div class="l">AI Resolution Rate</div><div class="sub" style="margin:6px 0 0">Target: 90%</div></div>
   <svg width="100" height="100" viewBox="0 0 100 100"><defs><linearGradient id="rg"><stop offset="0" stop-color="#7c4dff"/><stop offset="1" stop-color="#47c2ff"/></linearGradient></defs>
   <circle cx="50" cy="50" r="40" stroke="#2b2e55" stroke-width="9" fill="none"/><circle id="ring" cx="50" cy="50" r="40" stroke="url(#rg)" stroke-width="9" fill="none" stroke-linecap="round" stroke-dasharray="251.3" stroke-dashoffset="251.3" transform="rotate(-90 50 50)"/>
   <text id="k2" x="50" y="57" text-anchor="middle" fill="#fff" font-size="20" font-weight="800">0%</text></svg></div>
  <div class="card kpi"><div class="l">Avg Confidence</div><div class="v" id="k3">-</div><svg id="sp2" viewBox="0 0 200 50" preserveAspectRatio="none" style="width:100%;height:46px"></svg></div>
  <div class="card kpi"><div class="l">Total Orders</div><div class="v" id="k4">-</div><div class="sub" style="margin:6px 0 0">Live from order database</div></div>
 </div>
 <div class="grid2">
  <div class="card"><h3>Intent Distribution</h3><div id="intents" class="sub">No data yet</div></div>
  <div class="card"><h3>Customer Feedback &amp; Escalations</h3>
   <div class="grid2" style="margin-bottom:10px"><div class="kpi"><div class="l">&#128077; Helpful</div><div class="v" id="fu">0</div></div><div class="kpi"><div class="l">&#128078; Not helpful</div><div class="v" id="fd">0</div></div></div>
   <div class="sub">Human escalation tickets</div><div id="tickets" class="sub">None</div></div>
 </div>
 <div class="card" style="margin-top:14px"><h3>Recent Conversations</h3><div id="recent" class="sub">No conversations yet</div></div>
</section>

<section class="view" id="v-chat">
 <div class="chatwrap">
  <div class="card conv"><h3>Conversations</h3><div id="convlist" class="sub">No history yet</div></div>
  <div class="card chat"><div class="chathead"><div class="av">C</div><div><b>Customer</b><div style="font-size:12px;opacity:.85">Live via Web Chat</div></div></div>
   <div id="msgs"><div class="msg bot">Hi! I can track orders and answer questions about shipping, returns, refunds and payments. How can I help?</div></div>
   <div class="chips"><button onclick="ask('Where is my order ORD-1001?')">ORD-1001 status</button><button onclick="ask('What is your return policy?')">Return policy</button><button onclick="ask('How long does shipping take? Is COD available?')">Shipping &amp; COD</button><button onclick="ask('How can I cancel my order?')">Cancel order</button></div>
   <div class="row"><input id="q" placeholder="Type your message..." onkeydown="if(event.key==='Enter')send()"><button class="p" onclick="send()">Send</button></div>
  </div>
 </div>
</section>

<section class="view" id="v-orders">
 <div class="grid2">
  <div class="card"><h3>Place Test Order</h3><div class="sub">Creates a real order (COD). Then ask the AI Inbox for its status.</div>
   <div class="form"><input id="n" placeholder="Customer name"><input id="p" placeholder="Phone"><input id="a" placeholder="Address">
   <select id="prod"></select><input id="qty" type="number" min="1" value="1"><button class="p" onclick="order()">Place Order (COD)</button></div><div id="res"></div></div>
  <div class="card"><h3>Admin: Manage Orders</h3><div class="sub">Change a status here, then ask the chat about that order - it answers with the new status.</div>
   <div style="overflow-x:auto"><table id="otable"></table></div></div>
 </div>
</section>

<section class="view" id="v-pipe">
 <div class="sub">8 steps: data comes in &rarr; gets cleaned and cut into pieces &rarr; turned into numbers &rarr; searched by meaning &rarr; AI writes the answer &rarr; customer sees it.</div>
 <div class="grid2" id="pipecards"></div>
</section>
</main>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const md=s=>esc(s).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>');
async function api(path,opt){const r=await fetch(path,opt);let d=null;try{d=await r.json()}catch(e){}
 if(!r.ok)throw new Error((d&&d.detail)||('HTTP '+r.status));return d}
const J=(m,b)=>({method:m,headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});
const titles={dash:'Dashboard',chat:'AI Inbox',orders:'Orders',pipe:'Knowledge Pipeline'};
function show(v){document.querySelectorAll('.view').forEach(e=>e.classList.remove('on'));$('v-'+v).classList.add('on');
 document.querySelectorAll('.nav').forEach(e=>e.classList.toggle('on',e.dataset.v===v));$('title').textContent=titles[v];
 if(v==='dash')loadDash();if(v==='orders')loadOrders();if(v==='chat')loadConv();if(v==='pipe')loadPipe()}

async function loadSys(){try{const h=await api('/health');
 $('sys').textContent='DB: '+(h.supabase?'Supabase':'temporary memory')+' | AI: '+(h.gemini?'Gemini on':'Gemini off');}catch(e){$('sys').textContent='backend error'}}

function bars(obj){const e=Object.entries(obj).sort((a,b)=>b[1]-a[1]);if(!e.length)return 'No data yet';const m=e[0][1];
 return e.map(([k,v])=>'<div class="bar"><div class="n">'+esc(k)+'</div><div class="t"><div class="f" style="width:'+(v/m*100)+'%"></div></div><div>'+v+'</div></div>').join('')}
function spark(id,arr){const el=$(id);if(!el)return;arr=(arr&&arr.length>1)?arr:[0,0];const mx=Math.max(...arr,1),mn=Math.min(...arr,0);
 const pts=arr.map((v,i)=>[i/(arr.length-1)*200,46-((v-mn)/((mx-mn)||1))*40]);const d=pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' ');
 el.innerHTML='<defs><linearGradient id="'+id+'g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7c4dff" stop-opacity=".55"/><stop offset="1" stop-color="#7c4dff" stop-opacity="0"/></linearGradient></defs><path d="'+d+' L200 50 L0 50 Z" fill="url(#'+id+'g)"/><path d="'+d+'" fill="none" stroke="#a37bff" stroke-width="2"/>'}
function convHtml(list){if(!list.length)return 'No conversations yet';
 return list.map(c=>'<div class="ci" style="display:flex;gap:10px;align-items:center"><div class="av">'+esc((c.query||'?')[0].toUpperCase())+'</div><div style="min-width:0"><b>'+esc(c.predicted_intent)+' ('+Math.round((c.confidence||0)*100)+'%)<span class="src">Web Chat</span></b>'+esc((c.query||'').slice(0,60))+'</div></div>').join('')}
async function loadDash(){try{const a=await api('/analytics');
 $('k1').textContent=a.total_queries;$('k2').textContent=a.resolution_rate+'%';$('ring').setAttribute('stroke-dashoffset',251.3*(1-a.resolution_rate/100));$('k3').textContent=a.avg_confidence+'%';$('k4').textContent=a.total_orders;spark('sp1',a.trend_count);spark('sp2',a.trend);
 $('intents').innerHTML=bars(a.intents);$('fu').textContent=a.feedback_up;$('fd').textContent=a.feedback_down;
 $('tickets').innerHTML=a.tickets.length?a.tickets.map(t=>'<div class="ci"><b>'+esc(t.ticket_id)+'</b>'+esc(t.query)+'</div>').join(''):'None';
 $('recent').innerHTML=convHtml(a.recent)}catch(e){$('intents').textContent='Error: '+e.message}}
async function loadConv(){try{const a=await api('/analytics');$('convlist').innerHTML=convHtml(a.recent)}catch(e){}}

let last={q:'',a:''};let HIST=[];
function add(cls,html){const d=document.createElement('div');d.className='msg '+cls;d.innerHTML=html;$('msgs').appendChild(d);$('msgs').scrollTop=1e9;return d}
function ask(t){show('chat');$('q').value=t;send()}
async function send(){const t=$('q').value.trim();if(!t)return;$('q').value='';add('me',esc(t));const w=add('bot','...');
 try{const d=await api('/support/query',J('POST',{query:t,history:HIST.slice(-6)}));last={q:t,a:d.answer};HIST.push({role:'user',text:t},{role:'bot',text:d.answer});
  const low=d.routed_action==='clarify_or_escalate';
  w.innerHTML=md(d.answer)+'<div class="meta"><span class="tag '+(low?'low':'')+'">'+esc(d.predicted_intent)+' '+Math.round(d.confidence*100)+'%</span><span class="tag">'+esc(d.routed_action)+'</span>'
   +'<button class="act" onclick="fb(this,\'up\')">&#128077;</button><button class="act" onclick="fb(this,\'down\')">&#128078;</button><button class="act" onclick="human(this)">&#128100; Talk to human</button></div>';
  w.dataset.q=t;w.dataset.a=d.answer;loadConv()}catch(e){w.textContent='Error: '+e.message}}
async function fb(btn,r){const m=btn.closest('.msg');try{await api('/feedback',J('POST',{query:m.dataset.q,answer:m.dataset.a,rating:r}));
 btn.parentElement.querySelectorAll('.act').forEach(b=>{if(b.textContent.trim().length<3)b.disabled=true});btn.style.borderColor='var(--ok)'}catch(e){alert(e.message)}}
async function human(btn){const m=btn.closest('.msg');try{const d=await api('/escalate',J('POST',{query:m.dataset.q,answer:m.dataset.a}));
 btn.disabled=true;btn.textContent='Ticket '+d.ticket_id+' created';add('bot','A human agent will review your case. Your ticket number is <b>'+esc(d.ticket_id)+'</b>.')}catch(e){alert(e.message)}}

async function loadProducts(){try{(await api('/products')).forEach(p=>{const o=document.createElement('option');o.value=p.name;o.textContent=p.name+' - PKR '+p.price;$('prod').appendChild(o)})}catch(e){}}
const STATUSES=['pending','processing','shipped','delivered','cancelled'];
async function loadOrders(){try{const o=await api('/orders');
 $('otable').innerHTML='<tr><th>Order</th><th>Items</th><th>Total</th><th>Status</th></tr>'+o.map(x=>'<tr><td><b>'+esc(x.order_number)+'</b></td><td>'+esc((x.items||[]).map(i=>i.qty+'x '+i.name).join(', '))+'</td><td>'+esc(x.total_amount)+'</td><td><select onchange="setStatus(\''+x.order_number+'\',this.value)">'
  +STATUSES.map(s=>'<option '+(s===x.status?'selected':'')+'>'+s+'</option>').join('')+'</select></td></tr>').join('')}catch(e){$('otable').innerHTML='<tr><td>Error: '+esc(e.message)+'</td></tr>'}}
async function setStatus(n,s){try{await api('/orders/'+n+'/status',J('PATCH',{status:s}))}catch(e){alert(e.message);loadOrders()}}
async function order(){const b={customer_name:$('n').value.trim(),phone:$('p').value.trim(),address:$('a').value.trim(),product:$('prod').value,quantity:+$('qty').value||1};
 try{const d=await api('/orders',J('POST',b));$('res').innerHTML='<div class="note">Order placed: <b>'+esc(d.order_number)+'</b> (PKR '+esc(d.total_amount)+'). Now open AI Inbox and ask: "Status of '+esc(d.order_number)+'?"</div>';loadOrders()}
 catch(e){$('res').innerHTML='<div class="note err">Please fill all fields ('+esc(e.message)+')</div>'}}

const PINTENTS=['','Shipping Information','Return Request','Refund Inquiry','Order Cancellation','Payment Inquiry','Order Tracking','Stock Availability','Price Inquiry','Product Inquiry','General Support'];
function mod(n,t,easy,body){return '<div class="card"><h3><span class="tag">'+n+'</span> '+t+'</h3><div class="sub">'+easy+'</div>'+body+'</div>'}
async function loadPipe(){let s;try{s=await api('/pipeline/status')}catch(e){$('pipecards').innerHTML='<div class="card">Error: '+esc(e.message)+'</div>';return}
 const st=Object.entries(s.orders_by_status||{}).map(([k,v])=>k+': '+v).join(' | ')||'-';
 const prev=(s.chunk_preview||[]).map(c=>'<div class="ci"><b>'+esc(c.chunk_id)+' - '+esc(c.title)+'</b>'+esc(c.text)+'</div>').join('');
 $('pipecards').innerHTML=
 mod(1,'Product Catalog Ingestion','Shop ke products (naam + price) system mein daalo. One line = one product.',
  '<div class="kpi"><div class="v">'+s.products+'</div><div class="l">products in catalog</div></div><textarea id="ptxt" rows="3" style="width:100%;margin-top:8px;border-radius:10px;border:1px solid var(--line);background:#101128;color:#fff;padding:8px" placeholder="Wireless Mouse, 1800&#10;Water Bottle, 900"></textarea><button class="p" style="margin-top:8px" onclick="addProducts()">Add products</button><div id="pmsg"></div>')+
 mod(2,'Order Data Processing','Order aata hai, check hota hai (product, quantity, total), phir save hota hai. Status admin badal sakta hai.',
  '<div class="kpi"><div class="v">'+s.orders+'</div><div class="l">orders processed</div></div><div class="sub" style="margin-top:8px">'+esc(st)+'</div><button class="act" onclick="show(\'orders\')">Open Orders</button>')+
 mod(3,'Policy Document Pipeline','Return, shipping jaisi policies ka text yahan daalo. Bot isi se jawab dega.',
  '<div class="kpi"><div class="v">'+s.policy_docs+'</div><div class="l">policy documents</div></div><input id="ptitle" placeholder="Title e.g. Warranty Policy" style="margin-top:8px"><select id="pint" style="margin-top:6px">'+PINTENTS.map(i=>'<option value="'+i+'">'+(i||'General (no intent)')+'</option>').join('')+'</select><textarea id="pcont" rows="3" style="width:100%;margin-top:6px;border-radius:10px;border:1px solid var(--line);background:#101128;color:#fff;padding:8px" placeholder="Policy text..."></textarea><button class="p" style="margin-top:8px" onclick="addPolicy()">Add policy</button><div id="pomsg"></div>')+
 mod(4,'Intelligent Chunking Engine','Lambi policy ko chhote tukdon (chunks) mein todta hai, sentence ke hisaab se.',
  '<div class="kpi"><div class="v">'+s.chunks+'</div><div class="l">chunks created</div></div><div style="max-height:170px;overflow:auto;margin-top:8px">'+prev+'</div>')+
 mod(5,'Vector Embedding System','Har chunk ko numbers (vector) mein badalta hai, taake computer matlab samjhe.',
  '<div class="kpi"><div class="v" style="font-size:18px">'+esc(s.embedding_method)+'</div><div class="l">vector size: '+s.vector_size+'</div></div><button class="p" style="margin-top:10px" onclick="rebuild()">Rebuild index</button><div id="rmsg"></div>')+
 mod(6,'Semantic Retrieval Layer','Sawal ke matlab se milte chunks dhoondhta hai. Neeche try karo.',
  '<div class="row"><input id="sq" placeholder="e.g. paisa wapas milega?" onkeydown="if(event.key===\'Enter\')sTest()"><button class="p" onclick="sTest()">Search</button></div><div id="sres" style="margin-top:8px"></div>')+
 mod(7,'LLM Reasoning Core','Gemini chunks + order + products dekh kar customer ki zubaan mein jawab likhta hai.',
  '<div class="kpi"><div class="v" style="font-size:18px">'+esc(s.llm)+'</div><div class="l">'+(s.llm==='off'?'GEMINI_API_KEY missing: bot will only copy policy text':'AI answers are active')+'</div></div>')+
 mod(8,'Customer Support Interface','Ye wo chat page hai jahan customer sawal poochta hai (feedback aur human escalation ke saath).',
  '<button class="p" onclick="show(\'chat\')">Open AI Inbox</button>')}
async function addProducts(){try{const d=await api('/pipeline/products',J('POST',{text:$('ptxt').value}));$('pmsg').innerHTML='<div class="note">Added '+d.added+'. Total: '+d.total_products+'</div>';loadProducts();setTimeout(loadPipe,900)}catch(e){$('pmsg').innerHTML='<div class="note err">'+esc(e.message)+'</div>'}}
async function addPolicy(){try{const d=await api('/pipeline/policy',J('POST',{title:$('ptitle').value,content:$('pcont').value,intent_category:$('pint').value||null}));$('pomsg').innerHTML='<div class="note">Added. Chunks now: '+d.chunks+'</div>';setTimeout(loadPipe,900)}catch(e){$('pomsg').innerHTML='<div class="note err">Title and text needed ('+esc(e.message)+')</div>'}}
async function rebuild(){$('rmsg').innerHTML='<div class="sub">Building...</div>';try{await api('/pipeline/rebuild',{method:'POST'});loadPipe()}catch(e){$('rmsg').innerHTML='<div class="note err">'+esc(e.message)+'</div>'}}
async function sTest(){const q=$('sq').value.trim();if(!q)return;$('sres').textContent='Searching...';try{const r=await api('/pipeline/search?q='+encodeURIComponent(q));
 $('sres').innerHTML=r.map(c=>'<div class="ci"><b>'+esc(c.title)+' &middot; score '+c.similarity+'</b>'+esc(c.content)+'</div>').join('')}catch(e){$('sres').textContent='Error: '+e.message}}
loadSys();loadProducts();loadDash();
</script></body></html>"""
