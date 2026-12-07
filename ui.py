HOME_HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Smart Support</title>
<style>
:root{--bg:#0c0d1a;--panel:#161830;--panel2:#1d1f3d;--line:#2b2e55;--txt:#e9e9f8;--mut:#9496bf;--pur:#7c4dff;--pur2:#a37bff;--ok:#2fd18b;--bad:#ff5d73;--warn:#ffb84d}
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,Arial,sans-serif;background:var(--bg);color:var(--txt);display:flex;min-height:100vh}
aside{width:220px;background:var(--panel);border-right:1px solid var(--line);padding:18px 12px;position:sticky;top:0;height:100vh;flex-shrink:0}
.logo{font-weight:800;font-size:18px;padding:6px 10px 18px}.logo span{color:var(--pur2)}
.nav{display:flex;align-items:center;gap:10px;padding:11px 12px;border-radius:10px;color:var(--mut);cursor:pointer;margin-bottom:4px;font-size:14px}
.nav:hover{background:var(--panel2)}.nav.on{background:var(--pur);color:#fff}
main{flex:1;padding:22px;min-width:0}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}
.top h1{margin:0;font-size:22px}.pill{background:var(--panel2);border:1px solid var(--line);border-radius:20px;padding:6px 12px;font-size:12px;color:var(--mut)}
.view{display:none}.view.on{display:block}
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:16px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px}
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
@media(max-width:900px){body{flex-direction:column}aside{width:100%;height:auto;position:static;display:flex;gap:6px;overflow-x:auto;padding:10px}.logo{display:none}.nav{white-space:nowrap}
.grid4{grid-template-columns:1fr 1fr}.grid2,.chatwrap{grid-template-columns:1fr}.chatwrap{height:auto}.conv{display:none}#msgs{height:55vh}}
</style></head><body>
<aside><div class="logo">&#9889; Smart<span>Support</span></div>
<div class="nav on" data-v="dash" onclick="show('dash')">&#128202; Dashboard</div>
<div class="nav" data-v="chat" onclick="show('chat')">&#128172; AI Inbox</div>
<div class="nav" data-v="orders" onclick="show('orders')">&#128230; Orders</div></aside>
<main>
<div class="top"><h1 id="title">Dashboard</h1><div class="pill" id="sys">checking system...</div></div>

<section class="view on" id="v-dash">
 <div class="grid4">
  <div class="card kpi"><div class="l">Total Queries</div><div class="v" id="k1">-</div></div>
  <div class="card kpi"><div class="l">AI Resolution Rate</div><div class="v" id="k2">-</div></div>
  <div class="card kpi"><div class="l">Avg Confidence</div><div class="v" id="k3">-</div></div>
  <div class="card kpi"><div class="l">Total Orders</div><div class="v" id="k4">-</div></div>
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
  <div class="card chat"><h3>Customer Chat <span class="tag" style="font-weight:400">Live via Web Chat</span></h3>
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
</main>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const md=s=>esc(s).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>');
async function api(path,opt){const r=await fetch(path,opt);let d=null;try{d=await r.json()}catch(e){}
 if(!r.ok)throw new Error((d&&d.detail)||('HTTP '+r.status));return d}
const J=(m,b)=>({method:m,headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});
const titles={dash:'Dashboard',chat:'AI Inbox',orders:'Orders'};
function show(v){document.querySelectorAll('.view').forEach(e=>e.classList.remove('on'));$('v-'+v).classList.add('on');
 document.querySelectorAll('.nav').forEach(e=>e.classList.toggle('on',e.dataset.v===v));$('title').textContent=titles[v];
 if(v==='dash')loadDash();if(v==='orders')loadOrders();if(v==='chat')loadConv()}

async function loadSys(){try{const h=await api('/health');
 $('sys').textContent='DB: '+(h.supabase?'Supabase':'temporary memory')+' | AI: '+(h.gemini?'Gemini on':'Gemini off');}catch(e){$('sys').textContent='backend error'}}

function bars(obj){const e=Object.entries(obj).sort((a,b)=>b[1]-a[1]);if(!e.length)return 'No data yet';const m=e[0][1];
 return e.map(([k,v])=>'<div class="bar"><div class="n">'+esc(k)+'</div><div class="t"><div class="f" style="width:'+(v/m*100)+'%"></div></div><div>'+v+'</div></div>').join('')}
function convHtml(list){if(!list.length)return 'No conversations yet';
 return list.map(c=>'<div class="ci"><b>'+esc(c.predicted_intent)+' ('+Math.round((c.confidence||0)*100)+'%)</b>'+esc(c.query)+'</div>').join('')}
async function loadDash(){try{const a=await api('/analytics');
 $('k1').textContent=a.total_queries;$('k2').textContent=a.resolution_rate+'%';$('k3').textContent=a.avg_confidence+'%';$('k4').textContent=a.total_orders;
 $('intents').innerHTML=bars(a.intents);$('fu').textContent=a.feedback_up;$('fd').textContent=a.feedback_down;
 $('tickets').innerHTML=a.tickets.length?a.tickets.map(t=>'<div class="ci"><b>'+esc(t.ticket_id)+'</b>'+esc(t.query)+'</div>').join(''):'None';
 $('recent').innerHTML=convHtml(a.recent)}catch(e){$('intents').textContent='Error: '+e.message}}
async function loadConv(){try{const a=await api('/analytics');$('convlist').innerHTML=convHtml(a.recent)}catch(e){}}

let last={q:'',a:''};
function add(cls,html){const d=document.createElement('div');d.className='msg '+cls;d.innerHTML=html;$('msgs').appendChild(d);$('msgs').scrollTop=1e9;return d}
function ask(t){show('chat');$('q').value=t;send()}
async function send(){const t=$('q').value.trim();if(!t)return;$('q').value='';add('me',esc(t));const w=add('bot','...');
 try{const d=await api('/support/query',J('POST',{query:t}));last={q:t,a:d.answer};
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
loadSys();loadProducts();loadDash();
</script></body></html>"""
