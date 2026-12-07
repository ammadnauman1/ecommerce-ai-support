HOME_HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Ecommerce Intelligent Support &amp; Knowledge Pipeline 2.0</title>
<style>
:root{--bg:#0a0b18;--panel:#161830;--panel2:#1d1f3d;--line:#2b2e55;--txt:#e9e9f8;--mut:#9496bf;--pur:#7c4dff;--pur2:#a37bff;--ok:#2fd18b;--bad:#ff5d73;--warn:#ffb84d}
*{box-sizing:border-box}
body{margin:0;font-family:Inter,system-ui,Arial,sans-serif;color:var(--txt);display:flex;min-height:100vh;background:radial-gradient(1100px 600px at 85% -10%,#2d1b69 0%,transparent 60%),radial-gradient(900px 500px at -10% 110%,#16306e 0%,transparent 55%),var(--bg);background-attachment:fixed}
aside{width:224px;background:rgba(12,13,30,.88);border-right:1px solid var(--line);padding:16px 12px;position:sticky;top:0;height:100vh;flex-shrink:0;display:flex;flex-direction:column}
.logo{font-weight:800;font-size:14px;line-height:1.35;padding:6px 10px 16px}.logo span{color:var(--pur2)}
.nav{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:10px;color:var(--mut);cursor:pointer;margin-bottom:4px;font-size:14px;user-select:none}
.nav:hover{background:var(--panel2)}.nav.on{background:linear-gradient(90deg,#6a3df0,#8d5cff);color:#fff;box-shadow:0 4px 16px rgba(124,77,255,.45)}
.nav .bd{margin-left:auto;background:var(--bad);color:#fff;border-radius:10px;font-size:11px;padding:1px 7px;display:none}
main{flex:1;padding:20px 22px 90px;min-width:0}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;gap:10px;flex-wrap:wrap}
.top h1{margin:0;font-size:22px}.tr{display:flex;gap:10px;align-items:center}
.pill{background:var(--panel2);border:1px solid var(--line);border-radius:20px;padding:6px 12px;font-size:12px;color:var(--mut)}
.bell{position:relative;cursor:pointer;font-size:18px}.bell i{position:absolute;top:-6px;right:-8px;background:var(--bad);color:#fff;font-style:normal;font-size:10px;border-radius:9px;padding:0 5px;display:none}
.view{display:none}.view.on{display:block}
.card{background:linear-gradient(160deg,rgba(46,40,98,.72),rgba(20,22,46,.86));backdrop-filter:blur(8px);border:1px solid rgba(124,77,255,.28);border-radius:16px;padding:16px;box-shadow:0 10px 30px rgba(0,0,0,.35)}
.card h3{margin:0 0 10px;font-size:15px;display:flex;align-items:center;gap:8px}.sub{color:var(--mut);font-size:13px;margin-bottom:10px}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:14px}.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.dgrid{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:14px;margin-bottom:14px}
.kpi .l{color:var(--mut);font-size:12px}.kpi .v{font-size:30px;font-weight:800;margin-top:2px;color:var(--pur2)}
.tile{background:rgba(255,255,255,.04);border:1px solid var(--line);border-radius:14px;padding:12px}
.ringc{display:flex;justify-content:space-between;align-items:center}
.av{color:#fff;width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,#7c4dff,#47c2ff);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14px;flex-shrink:0}
.ci{display:flex;gap:10px;align-items:center;padding:9px;border-radius:12px;border:1px solid transparent;margin-bottom:6px;background:rgba(255,255,255,.04);cursor:pointer;font-size:13px}
.ci:hover{border-color:var(--line)}.ci.sel{background:rgba(124,77,255,.28);border-color:var(--pur)}
.ci .t{min-width:0;flex:1}.ci b{display:flex;justify-content:space-between;gap:6px;font-size:13px}.ci .p{color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:12px;margin-top:2px}
.src{font-size:10px;background:#1c3a5e;color:#7fd0ff;border-radius:8px;padding:1px 6px;margin-left:4px;font-weight:500}
.dot{width:8px;height:8px;border-radius:50%;background:var(--bad);display:inline-block}
.tag{background:#262957;border-radius:10px;padding:2px 8px;font-size:11px}.tag.low{background:#4a2a1c;color:var(--warn)}
.inbox{display:grid;grid-template-columns:320px 1fr;gap:14px;height:calc(100vh - 120px);min-height:520px}
.list{overflow-y:auto}.tabs{display:flex;gap:6px;margin-bottom:10px;flex-wrap:wrap}
.tab{background:var(--panel2);border:1px solid var(--line);border-radius:16px;padding:4px 12px;font-size:12px;color:var(--mut);cursor:pointer}.tab.on{background:var(--pur);color:#fff;border-color:var(--pur)}
.chat{display:flex;flex-direction:column;min-height:0}
.chathead{display:flex;gap:10px;align-items:center;padding:10px 12px;margin-bottom:10px;border-radius:12px;background:linear-gradient(90deg,#6a3df0,#8d5cff);flex-wrap:wrap}
.chathead .sp{margin-left:auto;display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.msgs{flex:1;overflow-y:auto;display:flex;flex-direction:column;gap:10px;padding:4px}
.msg{max-width:78%;padding:10px 14px;border-radius:14px;font-size:14px;line-height:1.55;white-space:pre-wrap;word-break:break-word}
.me{align-self:flex-end;background:linear-gradient(135deg,#7c4dff,#9a6bff)}
.bot{align-self:flex-start;background:var(--panel2);border:1px solid var(--line)}
.agent{align-self:flex-start;background:#1d3b36;border:1px solid #2a6b5a}
.who{font-size:11px;color:var(--pur2);margin-bottom:3px;font-weight:600}.agent .who{color:var(--ok)}
.meta{font-size:11px;color:var(--mut);margin-top:7px;display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.act{background:none;border:1px solid var(--line);color:var(--mut);border-radius:8px;padding:2px 8px;font-size:12px;cursor:pointer}.act:hover{border-color:var(--pur2);color:#fff}
.row{display:flex;gap:8px;align-items:center}.row>*{flex:1}.row>button{flex:0 0 auto}
input,select,textarea{width:100%;padding:10px 12px;border-radius:10px;border:1px solid var(--line);background:#101128;color:#fff;font-size:14px;font-family:inherit}
textarea{resize:vertical}label{font-size:12px;color:var(--mut);display:block;margin:10px 0 4px}
button.p{background:linear-gradient(90deg,#6a3df0,#8d5cff);border:0;color:#fff;border-radius:10px;padding:10px 18px;font-weight:700;cursor:pointer;white-space:nowrap}
button.s{background:var(--panel2);border:1px solid var(--line);color:#fff;border-radius:10px;padding:8px 14px;cursor:pointer;font-size:13px}
button.d{background:#3a1515;border:1px solid #7a2a2a;color:#ffb3bd;border-radius:10px;padding:8px 14px;cursor:pointer;font-size:13px}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.chips button{background:var(--panel2);border:1px solid var(--line);color:var(--txt);border-radius:20px;padding:6px 12px;font-size:12px;cursor:pointer}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{padding:9px 8px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--mut);font-weight:500}
.note{background:#12351f;border:1px solid #1f6b3a;border-radius:10px;padding:10px;margin-top:10px;font-size:13px}.note.err{background:#3a1515;border-color:#7a2a2a}
.bar{display:flex;align-items:center;gap:8px;margin:7px 0;font-size:12px}.bar .n{width:140px;color:var(--mut)}.bar .t{flex:1;background:var(--panel2);border-radius:6px;height:10px}.bar .f{height:10px;border-radius:6px;background:linear-gradient(90deg,var(--pur),var(--pur2))}
.sw{display:flex;align-items:center;gap:10px;margin-top:10px;font-size:14px}.sw input{width:auto}
/* customer widget */
#wbtn{position:fixed;right:22px;bottom:22px;z-index:30;background:linear-gradient(90deg,#6a3df0,#8d5cff);color:#fff;border:0;border-radius:30px;padding:13px 20px;font-weight:700;cursor:pointer;box-shadow:0 8px 28px rgba(124,77,255,.55)}
#wbox{position:fixed;right:22px;bottom:78px;z-index:30;width:360px;max-width:calc(100vw - 24px);height:500px;max-height:calc(100vh - 100px);display:none;flex-direction:column;background:#12132b;border:1px solid var(--pur);border-radius:18px;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.6)}
#wbox.on{display:flex}#whead{padding:12px 14px;background:linear-gradient(90deg,#6a3df0,#8d5cff);display:flex;gap:10px;align-items:center}
#wmsgs{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:9px}#wbox .msg{max-width:88%;font-size:13px;padding:8px 12px}
#wfoot{padding:10px;border-top:1px solid var(--line)}
@media(max-width:1000px){.dgrid>.card>div[style*='grid-template-columns']{grid-template-columns:1fr!important}body{flex-direction:column}aside{width:100%;height:auto;position:static;flex-direction:row;overflow-x:auto;padding:8px}.logo{display:none}.nav{white-space:nowrap;margin:0 4px 0 0}
.dgrid,.g2,.g3,.inbox{grid-template-columns:1fr}.g4{grid-template-columns:1fr 1fr}.inbox{height:auto}.list{max-height:260px}.msgs{height:50vh}.srch{display:none}}
</style></head><body>
<aside>
 <div class="logo">&#9889; Ecommerce Intelligent<br>Support <span>&amp; Knowledge<br>Pipeline 2.0</span></div>
 <div class="nav on" data-v="dash" onclick="show('dash')">&#128202; Dashboard</div>
 <div class="nav" data-v="inbox" onclick="show('inbox')">&#128172; Unified Inbox<span class="bd" id="nbd"></span></div>
 <div class="nav" data-v="builder" onclick="show('builder')">&#129302; Chatbot Builder</div>
 <div class="nav" data-v="analytics" onclick="show('analytics')">&#128200; Analytics</div>
 <div class="nav" data-v="orders" onclick="show('orders')">&#128230; Orders</div>
 <div class="nav" data-v="team" onclick="show('team')">&#128101; Team</div>
 <div class="nav" data-v="settings" onclick="show('settings')">&#9881;&#65039; Settings</div>
</aside>
<main>
<div class="top"><h1 id="title">Dashboard</h1>
 <div class="tr"><input class="srch" id="gsearch" placeholder="Search conversations..." style="width:220px;border-radius:20px" oninput="QS=this.value.toLowerCase();if(!$('v-inbox').classList.contains('on'))show('inbox');else renderList()">
 <div class="bell" title="Escalated chats" onclick="FILTER='esc';show('inbox')">&#128276;<i id="bellc"></i></div>
 <div class="pill" id="sys">checking...</div><div class="av">A</div><span style="font-size:13px">Enterprise Admin</span></div></div>

<!-- DASHBOARD -->
<section class="view on" id="v-dash">
 <div class="dgrid">
  <div class="card"><h3>Unified Inbox <button class="act" style="margin-left:auto" onclick="show('inbox')">Open</button></h3>
   <div style="display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:12px"><div id="dlist" style="min-width:0"></div><div class="tile" id="dprev" style="min-height:220px;min-width:0;overflow:hidden"></div></div></div>
  <div class="card"><h3>AI Chatbot Builder <button class="act" style="margin-left:auto" onclick="show('builder')">Configure</button></h3>
   <div class="sub" style="margin-bottom:8px">Live Performance Metrics</div>
   <div class="g2" style="margin-bottom:12px">
    <div class="tile kpi"><div class="l">Active Sessions</div><div class="v" id="d_act">-</div><svg id="sp1" viewBox="0 0 200 50" preserveAspectRatio="none" style="width:100%;height:42px"></svg></div>
    <div class="tile ringc"><div><div class="l" style="color:var(--mut);font-size:12px">AI Resolution Rate</div><div class="sub" style="margin:4px 0 0">Target: 90%</div></div>
     <svg width="92" height="92" viewBox="0 0 100 100"><defs><linearGradient id="rg"><stop offset="0" stop-color="#7c4dff"/><stop offset="1" stop-color="#47c2ff"/></linearGradient></defs><circle cx="50" cy="50" r="40" stroke="#2b2e55" stroke-width="9" fill="none"/><circle id="ring" cx="50" cy="50" r="40" stroke="url(#rg)" stroke-width="9" fill="none" stroke-linecap="round" stroke-dasharray="251.3" stroke-dashoffset="251.3" transform="rotate(-90 50 50)"/><text id="d_res" x="50" y="57" text-anchor="middle" fill="#fff" font-size="20" font-weight="800">0%</text></svg></div></div>
   <div class="tile kpi"><div class="l">Customer Sentiment (helpful votes) &nbsp;<b id="d_sent" style="color:var(--ok)">-</b></div><svg id="sp2" viewBox="0 0 200 50" preserveAspectRatio="none" style="width:100%;height:56px"></svg></div>
  </div>
 </div>
 <div class="g4"><div class="card kpi"><div class="l">Total Queries</div><div class="v" id="d_q">-</div></div><div class="card kpi"><div class="l">Avg Confidence</div><div class="v" id="d_c">-</div></div>
  <div class="card kpi"><div class="l">Total Orders</div><div class="v" id="d_o">-</div></div><div class="card kpi"><div class="l">Open Escalations</div><div class="v" id="d_e">-</div></div></div>
</section>

<!-- UNIFIED INBOX -->
<section class="view" id="v-inbox">
 <div class="inbox">
  <div class="card list"><h3>AI Inbox</h3>
   <div class="tabs" id="tabs"></div><div id="clist"></div></div>
  <div class="card chat" id="cpanel"><div class="sub">Select a conversation. No chats yet? Click the purple <b>Customer Chat</b> button (bottom-right) and talk as a customer, or load demo chats from Settings.</div></div>
 </div>
</section>

<!-- CHATBOT BUILDER -->
<section class="view" id="v-builder">
 <div class="tabs"><div class="tab on" id="bt1" onclick="bt(1)">Bot Settings</div><div class="tab" id="bt2" onclick="bt(2)">Knowledge Pipeline</div></div>
 <div id="b1" class="g2">
  <div class="card"><h3>Bot Personality</h3>
   <label>Business name</label><input id="s_biz"><label>Bot name</label><input id="s_bot">
   <label>Greeting message</label><textarea id="s_greet" rows="3"></textarea>
   <label>Tone</label><select id="s_tone"><option value="friendly">Friendly</option><option value="formal">Formal</option><option value="concise">Concise</option></select>
   <label>Confidence threshold: <b id="s_thv"></b> (below this the bot asks a clarifying question)</label><input id="s_th" type="range" min="0.3" max="0.95" step="0.05" oninput="$('s_thv').textContent=Math.round(this.value*100)+'%'">
   <div class="sw"><input type="checkbox" id="s_hand"><span>Offer "Talk to human" handoff</span></div>
   <div class="row" style="margin-top:14px"><button class="p" onclick="saveSettings()">Save bot</button></div><div id="s_msg"></div></div>
  <div class="card"><h3>Live Preview</h3><div class="sub">This is how your bot greets customers in the Customer Chat widget.</div>
   <div class="chathead"><div class="av">&#129302;</div><div><b id="pv_name">Bot</b><div style="font-size:12px;opacity:.85" id="pv_biz"></div></div></div>
   <div class="msg bot" id="pv_greet"></div><div class="sub" style="margin-top:12px">Try it for real: open the <b>Customer Chat</b> button (bottom-right) after saving.</div></div>
 </div>
 <div id="b2" style="display:none"><div class="sub">Data comes in &rarr; cut into pieces &rarr; turned into numbers &rarr; searched by meaning &rarr; AI writes the answer &rarr; customer sees it.</div><div class="g2" id="pipecards"></div></div>
</section>

<!-- ANALYTICS -->
<section class="view" id="v-analytics">
 <div class="g4" style="margin-bottom:14px"><div class="card kpi"><div class="l">Total Queries</div><div class="v" id="a_q">-</div></div><div class="card kpi"><div class="l">AI Resolution Rate</div><div class="v" id="a_r">-</div></div>
  <div class="card kpi"><div class="l">Avg Confidence</div><div class="v" id="a_c">-</div></div><div class="card kpi"><div class="l">Conversations</div><div class="v" id="a_v">-</div></div></div>
 <div class="g2"><div class="card"><h3>Intent Distribution</h3><div id="a_int" class="sub">No data yet</div></div>
  <div class="card"><h3>Confidence Trend</h3><svg id="sp3" viewBox="0 0 200 50" preserveAspectRatio="none" style="width:100%;height:120px"></svg>
   <div class="g3" style="margin-top:10px"><div class="kpi"><div class="l">&#128077; Helpful</div><div class="v" id="a_fu">0</div></div><div class="kpi"><div class="l">&#128078; Not helpful</div><div class="v" id="a_fd">0</div></div><div class="kpi"><div class="l">Escalations</div><div class="v" id="a_e">0</div></div></div></div></div>
 <div class="card" style="margin-top:14px"><h3>Human Escalation Tickets</h3><div id="a_t" class="sub">None</div></div>
</section>

<!-- ORDERS -->
<section class="view" id="v-orders">
 <div class="g2">
  <div class="card"><h3>Place Test Order</h3><div class="sub">Creates a real order (COD). Then ask the Customer Chat for its status.</div>
   <input id="n" placeholder="Customer name" style="margin-top:8px"><input id="p" placeholder="Phone" style="margin-top:8px"><input id="a" placeholder="Address" style="margin-top:8px">
   <select id="prod" style="margin-top:8px"></select><input id="qty" type="number" min="1" value="1" style="margin-top:8px"><button class="p" style="margin-top:10px" onclick="order()">Place Order (COD)</button><div id="res"></div></div>
  <div class="card"><h3>Manage Orders</h3><div class="sub">Change a status, then ask the chat about that order. It answers with the new status.</div><div style="overflow-x:auto"><table id="otable"></table></div></div>
 </div>
</section>

<!-- TEAM -->
<section class="view" id="v-team">
 <div class="g2"><div class="card"><h3>Team Members</h3><div id="tlist"></div></div>
  <div class="card"><h3>Add Member</h3><label>Name</label><input id="t_name" placeholder="e.g. Ayesha"><label>Role</label><select id="t_role"><option>Agent</option><option>Manager</option></select>
   <button class="p" style="margin-top:12px" onclick="addMember()">Add member</button><div id="t_msg"></div><div class="sub" style="margin-top:14px">Members appear in the Unified Inbox "Assign to" list.</div></div></div>
</section>

<!-- SETTINGS -->
<section class="view" id="v-settings">
 <div class="g2"><div class="card"><h3>System Status</h3><div id="set_sys" class="sub">...</div></div>
  <div class="card"><h3>Demo Data</h3><div class="sub">Load a few sample conversations (marked "Demo") so the inbox is not empty, or clear all chats, tickets and feedback.</div>
   <div class="row"><button class="s" onclick="loadDemo()">Load demo conversations</button><button class="d" onclick="resetDemo()">Reset chats &amp; analytics</button></div><div id="set_msg"></div></div></div>
</section>
</main>

<!-- CUSTOMER CHAT WIDGET -->
<button id="wbtn" onclick="toggleW()">&#128172; Customer Chat</button>
<div id="wbox"><div id="whead"><div class="av">&#129302;</div><div><b id="w_name">Support</b><div style="font-size:11px;opacity:.85">Online &middot; Web Chat</div></div></div>
 <div id="wmsgs"></div>
 <div id="wfoot"><div class="chips" style="margin-top:0"><button onclick="wask('Where is my order ORD-1001?')">ORD-1001</button><button onclick="wask('What is your return policy?')">Returns</button><button onclick="wask('Is cash on delivery available?')">COD</button></div>
  <div class="row"><input id="wq" placeholder="Type a message..." onkeydown="if(event.key==='Enter')wsend()"><button class="p" onclick="wsend()">Send</button></div></div></div>

<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const md=s=>esc(s).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>');
async function api(path,opt){const r=await fetch(path,opt);let d=null;try{d=await r.json()}catch(e){}
 if(!r.ok)throw new Error((d&&(d.detail&&(d.detail.message||JSON.stringify(d.detail))))||('HTTP '+r.status));return d}
const J=(m,b)=>({method:m,headers:{'Content-Type':'application/json'},body:JSON.stringify(b||{})});
function rel(ts){if(!ts)return'';const s=(Date.now()-new Date(ts).getTime())/1000;if(s<60)return'now';if(s<3600)return Math.floor(s/60)+'m';if(s<86400)return Math.floor(s/3600)+'h';return Math.floor(s/86400)+'d'}
const titles={dash:'Dashboard',inbox:'Unified Inbox',builder:'Chatbot Builder',analytics:'Analytics',orders:'Orders',team:'Team',settings:'Settings'};
let CUR=null,FILTER='all',QS='',CONVS=[],TEAM=[],VIEW='dash';
function show(v){VIEW=v;document.querySelectorAll('.view').forEach(e=>e.classList.remove('on'));$('v-'+v).classList.add('on');
 document.querySelectorAll('.nav').forEach(e=>e.classList.toggle('on',e.dataset.v===v));$('title').textContent=titles[v];refresh()}
function refresh(){({dash:loadDash,inbox:loadInbox,builder:loadBuilder,analytics:loadAnalytics,orders:loadOrders,team:loadTeam,settings:loadSettings}[VIEW])()}

/* ---------- shared drawing ---------- */
function spark(id,arr){const el=$(id);if(!el)return;arr=(arr&&arr.length>1)?arr:[0,0];const mx=Math.max(...arr,1),mn=Math.min(...arr,0);
 const pts=arr.map((v,i)=>[i/(arr.length-1)*200,46-((v-mn)/((mx-mn)||1))*40]);const d=pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' ');
 el.innerHTML=`<defs><linearGradient id="${id}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7c4dff" stop-opacity=".55"/><stop offset="1" stop-color="#7c4dff" stop-opacity="0"/></linearGradient></defs><path d="${d} L200 50 L0 50 Z" fill="url(#${id}g)"/><path d="${d}" fill="none" stroke="#a37bff" stroke-width="2"/>`}
function bars(obj){const e=Object.entries(obj||{}).sort((a,b)=>b[1]-a[1]);if(!e.length)return'No data yet';const m=e[0][1];
 return e.map(([k,v])=>`<div class="bar"><div class="n">${esc(k)}</div><div class="t"><div class="f" style="width:${v/m*100}%"></div></div><div>${v}</div></div>`).join('')}
function msgHtml(m){const who=m.role==='bot'?'<div class="who">'+esc(BOTNAME)+'</div>':m.role==='agent'?'<div class="who">Agent '+esc((m.meta&&m.meta.agent)||'')+'</div>':'';
 const meta=(m.role==='bot'&&m.meta&&m.meta.intent&&m.meta.intent!=='demo')?`<div class="meta"><span class="tag ${m.meta.action==='clarify_or_escalate'?'low':''}">${esc(m.meta.intent)} ${Math.round((m.meta.confidence||0)*100)}%</span></div>`:'';
 return `<div class="msg ${m.role==='user'?'me':m.role}">${who}${md(m.text)}${meta}</div>`}
let BOTNAME='Support AI';

async function loadSys(){try{const h=await api('/health');$('sys').textContent='DB: '+(h.supabase?'Supabase':'temporary memory')+' | AI: '+(h.gemini?'Gemini on':'Gemini off');window.H=h}catch(e){$('sys').textContent='backend error'}
 try{const s=await api('/settings');BOTNAME=s.bot_name;$('w_name').textContent=s.bot_name}catch(e){}}

/* ---------- dashboard ---------- */
function convItem(c,sel){return `<div class="ci ${sel?'sel':''}" onclick="openConv('${c.id}')"><div class="av">${esc((c.name||'?')[0].toUpperCase())}</div><div class="t"><b><span>${esc(c.name)}<span class="src">${esc(c.source)}${c.demo?' &middot; Demo':''}</span></span><span style="color:var(--mut);font-weight:400;font-size:11px">${rel(c.updated)}</span></b><div class="p">${c.escalated&&c.status!=='resolved'?'<span class="dot"></span> ':''}${esc(c.last.replace(/\*\*/g,''))}</div></div></div>`}
async function loadDash(){try{const [a,cs]=await Promise.all([api('/analytics'),api('/conversations')]);CONVS=cs;
 $('d_act').textContent=a.active_sessions;$('d_res').textContent=a.resolution_rate+'%';$('ring').setAttribute('stroke-dashoffset',251.3*(1-a.resolution_rate/100));
 $('d_sent').textContent=a.sentiment==null?'no votes yet':a.sentiment+'% positive';spark('sp1',a.trend_count);spark('sp2',a.trend);
 $('d_q').textContent=a.total_queries;$('d_c').textContent=a.avg_confidence+'%';$('d_o').textContent=a.total_orders;$('d_e').textContent=a.escalated_open;badges(a);
 $('dlist').innerHTML=cs.length?cs.slice(0,4).map((c,i)=>convItem(c,i===0)).join(''):'<div class="sub">No conversations yet. Use the Customer Chat button or load demo chats in Settings.</div>';
 if(cs.length){const c=await api('/conversations/'+cs[0].id);$('dprev').innerHTML=`<div class="who" style="margin-bottom:8px">${esc(c.name)} &middot; ${esc(c.source)}</div><div class="msgs" style="max-height:230px">`+c.messages.slice(-4).map(msgHtml).join('')+'</div>'}
 else $('dprev').innerHTML='<div class="sub">Select a conversation to preview.</div>'}catch(e){$('dlist').textContent='Error: '+e.message}}
function badges(a){const n=a.escalated_open||0;$('bellc').style.display=n?'block':'none';$('bellc').textContent=n;$('nbd').style.display=n?'block':'none';$('nbd').textContent=n}

/* ---------- inbox ---------- */
function openConv(id){CUR=id;show('inbox')}
async function loadInbox(){try{if(!TEAM.length)TEAM=await api('/team');CONVS=await api('/conversations');renderList();
 if(!CUR&&CONVS.length)CUR=CONVS[0].id;if(CUR)await loadConv()}catch(e){$('clist').textContent='Error: '+e.message}}
function renderList(){const T=[['all','All'],['esc','Escalated'],['ai','AI handled'],['res','Resolved']];
 $('tabs').innerHTML=T.map(t=>`<div class="tab ${FILTER===t[0]?'on':''}" onclick="FILTER='${t[0]}';renderList()">${t[1]}</div>`).join('');
 let l=CONVS.filter(c=>FILTER==='all'?true:FILTER==='esc'?(c.escalated&&c.status!=='resolved'):FILTER==='ai'?c.mode==='ai':c.status==='resolved');
 if(QS)l=l.filter(c=>(c.name+' '+c.last).toLowerCase().includes(QS));
 $('clist').innerHTML=l.length?l.map(c=>convItem(c,c.id===CUR)).join(''):'<div class="sub">Nothing here.</div>'}
async function loadConv(){if(!CUR)return;try{const c=await api('/conversations/'+CUR);const box=$('cpanel');const keep=document.getElementById('rq')?$('rq').value:'';
 const atBottom=!$('cm')||($('cm').scrollHeight-$('cm').scrollTop-$('cm').clientHeight<80);
 box.innerHTML=`<div class="chathead"><div class="av">${esc((c.name||'?')[0].toUpperCase())}</div><div><b>${esc(c.name)}</b><div style="font-size:12px;opacity:.9">Live via ${esc(c.source)} &middot; ${c.mode==='human'?'Human agent':'AI replying'} &middot; ${esc(c.status)}</div></div>
  <div class="sp"><select style="width:auto;padding:5px 8px;font-size:12px" onchange="patchConv({assignee:this.value})"><option value="">Assign to...</option>${TEAM.map(m=>`<option ${c.assignee===m.name?'selected':''}>${esc(m.name)}</option>`).join('')}</select>
  <button class="s" onclick="patchConv({mode:'${c.mode==='human'?'ai':'human'}'})">${c.mode==='human'?'Hand back to AI':'Take over'}</button>
  <button class="s" onclick="patchConv({status:'${c.status==='resolved'?'open':'resolved'}'})">${c.status==='resolved'?'Reopen':'Resolve'}</button></div></div>
  <div class="msgs" id="cm">${c.messages.map(msgHtml).join('')}</div>
  <div class="row" style="margin-top:10px"><input id="rq" placeholder="Reply as agent..." value="${esc(keep)}" onkeydown="if(event.key==='Enter')agentReply()"><button class="p" onclick="agentReply()">Send</button></div>`;
 if(atBottom)$('cm').scrollTop=1e9;const el=$('rq');if(el&&keep){el.focus();el.setSelectionRange(keep.length,keep.length)}
 renderList()}catch(e){$('cpanel').innerHTML='<div class="sub">Error: '+esc(e.message)+'</div>'}}
async function agentReply(){const t=$('rq').value.trim();if(!t)return;$('rq').value='';try{await api('/conversations/'+CUR+'/reply',J('POST',{text:t,agent:'Admin'}));loadInbox()}catch(e){alert(e.message)}}
async function patchConv(b){try{await api('/conversations/'+CUR,J('PATCH',b));loadInbox()}catch(e){alert(e.message)}}

/* ---------- builder ---------- */
function bt(n){$('b1').style.display=n===1?'grid':'none';$('b2').style.display=n===2?'block':'none';$('bt1').classList.toggle('on',n===1);$('bt2').classList.toggle('on',n===2);if(n===2)loadPipe()}
async function loadBuilder(){try{const s=await api('/settings');$('s_biz').value=s.business_name;$('s_bot').value=s.bot_name;$('s_greet').value=s.greeting;$('s_tone').value=s.tone;
 $('s_th').value=s.threshold;$('s_thv').textContent=Math.round(s.threshold*100)+'%';$('s_hand').checked=!!s.handoff;prev(s)}catch(e){$('s_msg').innerHTML='<div class="note err">'+esc(e.message)+'</div>'}}
function prev(s){$('pv_name').textContent=s.bot_name;$('pv_biz').textContent=s.business_name;$('pv_greet').textContent=s.greeting}
async function saveSettings(){try{const s=await api('/settings',J('POST',{business_name:$('s_biz').value,bot_name:$('s_bot').value,greeting:$('s_greet').value,tone:$('s_tone').value,threshold:+$('s_th').value,handoff:$('s_hand').checked}));
 BOTNAME=s.bot_name;$('w_name').textContent=s.bot_name;prev(s);$('s_msg').innerHTML='<div class="note">Saved. The bot uses these settings from the next message.</div>';WGREET=s.greeting}catch(e){$('s_msg').innerHTML='<div class="note err">'+esc(e.message)+'</div>'}}
const PINT=['','Shipping Information','Return Request','Refund Inquiry','Order Cancellation','Payment Inquiry','Order Tracking','Stock Availability','Price Inquiry','Product Inquiry','General Support'];
function mod(n,t,easy,body){return `<div class="card"><h3><span class="tag">${n}</span> ${t}</h3><div class="sub">${easy}</div>${body}</div>`}
async function loadPipe(){let s;try{s=await api('/pipeline/status')}catch(e){$('pipecards').innerHTML='<div class="card">Error: '+esc(e.message)+'</div>';return}
 const st=Object.entries(s.orders_by_status||{}).map(([k,v])=>k+': '+v).join(' | ')||'-';
 const pv=(s.chunk_preview||[]).map(c=>`<div class="ci" style="cursor:default"><div class="t"><b>${esc(c.chunk_id)} - ${esc(c.title)}</b><div class="p" style="white-space:normal">${esc(c.text)}</div></div></div>`).join('');
 $('pipecards').innerHTML=
 mod(1,'Product Catalog Ingestion','Shop ke products (naam + price). One line = one product.',`<div class="kpi"><div class="v">${s.products}</div><div class="l">products in catalog</div></div><textarea id="ptxt" rows="3" style="margin-top:8px" placeholder="Wireless Mouse, 1800"></textarea><button class="p" style="margin-top:8px" onclick="addProducts()">Add products</button><div id="pmsg"></div>`)+
 mod(2,'Order Data Processing','Order aata hai, check hota hai (product, quantity, total), phir save hota hai.',`<div class="kpi"><div class="v">${s.orders}</div><div class="l">orders processed</div></div><div class="sub" style="margin-top:8px">${esc(st)}</div><button class="s" onclick="show('orders')">Open Orders</button>`)+
 mod(3,'Policy Document Pipeline','Return, shipping jaisi policies ka text yahan daalo. Bot isi se jawab dega.',`<div class="kpi"><div class="v">${s.policy_docs}</div><div class="l">policy documents</div></div><input id="ptitle" placeholder="Title e.g. Warranty Policy" style="margin-top:8px"><select id="pint" style="margin-top:6px">${PINT.map(i=>`<option value="${i}">${i||'General (no intent)'}</option>`).join('')}</select><textarea id="pcont" rows="3" style="margin-top:6px" placeholder="Policy text..."></textarea><button class="p" style="margin-top:8px" onclick="addPolicy()">Add policy</button><div id="pomsg"></div>`)+
 mod(4,'Intelligent Chunking Engine','Lambi policy ko chhote tukdon (chunks) mein todta hai, sentence ke hisaab se.',`<div class="kpi"><div class="v">${s.chunks}</div><div class="l">chunks created</div></div><div style="max-height:170px;overflow:auto;margin-top:8px">${pv}</div>`)+
 mod(5,'Vector Embedding System','Har chunk ko numbers (vector) mein badalta hai, taake computer matlab samjhe.',`<div class="kpi"><div class="v" style="font-size:18px">${esc(s.embedding_method)}</div><div class="l">vector size: ${s.vector_size}</div></div><button class="p" style="margin-top:10px" onclick="rebuild()">Rebuild index</button><div id="rmsg"></div>`)+
 mod(6,'Semantic Retrieval Layer','Sawal ke matlab se milte chunks dhoondhta hai. Neeche try karo.',`<div class="row"><input id="sq" placeholder="e.g. paisa wapas milega?" onkeydown="if(event.key==='Enter')sTest()"><button class="p" onclick="sTest()">Search</button></div><div id="sres" style="margin-top:8px"></div>`)+
 mod(7,'LLM Reasoning Core','Gemini chunks + order + products dekh kar customer ki zubaan mein jawab likhta hai.',`<div class="kpi"><div class="v" style="font-size:18px">${esc(s.llm)}</div><div class="l">${s.llm==='off'?'GEMINI_API_KEY missing: bot only copies policy text':'AI answers are active'}</div></div>`)+
 mod(8,'Customer Support Interface','Customer yahan chat karta hai (feedback aur human escalation ke saath).',`<button class="p" onclick="toggleW(true)">Open Customer Chat</button>`)}
async function addProducts(){try{const d=await api('/pipeline/products',J('POST',{text:$('ptxt').value}));$('pmsg').innerHTML='<div class="note">Added '+d.added+'. Total: '+d.total_products+'</div>';loadProducts();setTimeout(loadPipe,900)}catch(e){$('pmsg').innerHTML='<div class="note err">'+esc(e.message)+'</div>'}}
async function addPolicy(){try{const d=await api('/pipeline/policy',J('POST',{title:$('ptitle').value,content:$('pcont').value,intent_category:$('pint').value||null}));$('pomsg').innerHTML='<div class="note">Added. Chunks now: '+d.chunks+'</div>';setTimeout(loadPipe,900)}catch(e){$('pomsg').innerHTML='<div class="note err">Title and text needed ('+esc(e.message)+')</div>'}}
async function rebuild(){$('rmsg').innerHTML='<div class="sub">Building...</div>';try{await api('/pipeline/rebuild',{method:'POST'});loadPipe()}catch(e){$('rmsg').innerHTML='<div class="note err">'+esc(e.message)+'</div>'}}
async function sTest(){const q=$('sq').value.trim();if(!q)return;$('sres').textContent='Searching...';try{const r=await api('/pipeline/search?q='+encodeURIComponent(q));
 $('sres').innerHTML=r.map(c=>`<div class="ci" style="cursor:default"><div class="t"><b>${esc(c.title)} &middot; score ${c.similarity}</b><div class="p" style="white-space:normal">${esc(c.content)}</div></div></div>`).join('')}catch(e){$('sres').textContent='Error: '+e.message}}

/* ---------- analytics ---------- */
async function loadAnalytics(){try{const a=await api('/analytics');$('a_q').textContent=a.total_queries;$('a_r').textContent=a.resolution_rate+'%';$('a_c').textContent=a.avg_confidence+'%';$('a_v').textContent=a.conversations;
 $('a_int').innerHTML=bars(a.intents);spark('sp3',a.trend);$('a_fu').textContent=a.feedback_up;$('a_fd').textContent=a.feedback_down;$('a_e').textContent=a.escalated_open;badges(a);
 $('a_t').innerHTML=a.tickets.length?a.tickets.map(t=>`<div class="ci" style="cursor:default"><div class="t"><b>${esc(t.ticket_id)}</b><div class="p">${esc(t.query)}</div></div></div>`).join(''):'No tickets yet.'}catch(e){$('a_int').textContent='Error: '+e.message}}

/* ---------- orders ---------- */
async function loadProducts(){try{const p=await api('/products');$('prod').innerHTML='';p.forEach(x=>{const o=document.createElement('option');o.value=x.name;o.textContent=x.name+' - PKR '+x.price;$('prod').appendChild(o)})}catch(e){}}
const STATUSES=['pending','processing','shipped','delivered','cancelled'];
async function loadOrders(){try{const o=await api('/orders');
 $('otable').innerHTML='<tr><th>Order</th><th>Items</th><th>Total</th><th>Status</th></tr>'+o.map(x=>`<tr><td><b>${esc(x.order_number)}</b></td><td>${esc((x.items||[]).map(i=>i.qty+'x '+i.name).join(', '))}</td><td>${esc(x.total_amount)}</td><td><select onchange="setStatus('${x.order_number}',this.value)">${STATUSES.map(s=>`<option ${s===x.status?'selected':''}>${s}</option>`).join('')}</select></td></tr>`).join('')}catch(e){$('otable').innerHTML='<tr><td>Error: '+esc(e.message)+'</td></tr>'}}
async function setStatus(n,s){try{await api('/orders/'+n+'/status',J('PATCH',{status:s}))}catch(e){alert(e.message);loadOrders()}}
async function order(){const b={customer_name:$('n').value.trim(),phone:$('p').value.trim(),address:$('a').value.trim(),product:$('prod').value,quantity:+$('qty').value||1};
 if(!b.customer_name||!b.phone||!b.address){$('res').innerHTML='<div class="note err">Please fill name, phone and address.</div>';return}
 try{const d=await api('/orders',J('POST',b));$('res').innerHTML=`<div class="note">Order placed: <b>${esc(d.order_number)}</b> (PKR ${esc(d.total_amount)}). Now open Customer Chat and ask: "Status of ${esc(d.order_number)}?"</div>`;loadOrders()}
 catch(e){$('res').innerHTML='<div class="note err">'+esc(e.message)+'</div>'}}

/* ---------- team / settings ---------- */
async function loadTeam(){try{TEAM=await api('/team');$('tlist').innerHTML=TEAM.map(m=>`<div class="ci" style="cursor:default"><div class="av">${esc(m.name[0].toUpperCase())}</div><div class="t"><b>${esc(m.name)}</b><div class="p">${esc(m.role)} &middot; ${m.assigned} open chats assigned</div></div>${m.role==='Owner'?'':`<button class="d" onclick="rmMember('${esc(m.name)}')">Remove</button>`}</div>`).join('')}catch(e){$('tlist').textContent='Error: '+e.message}}
async function addMember(){try{await api('/team',J('POST',{name:$('t_name').value,role:$('t_role').value}));$('t_name').value='';$('t_msg').innerHTML='<div class="note">Member added.</div>';loadTeam()}catch(e){$('t_msg').innerHTML='<div class="note err">'+esc(e.message)+'</div>'}}
async function rmMember(n){try{await api('/team/'+encodeURIComponent(n),{method:'DELETE'});loadTeam()}catch(e){alert(e.message)}}
async function loadSettings(){await loadSys();const h=window.H||{};let p={};try{p=await api('/pipeline/status')}catch(e){}
 $('set_sys').innerHTML=`<table><tr><td>Database</td><td>${h.supabase?'Supabase (permanent)':'Temporary memory (can reset)'}</td></tr><tr><td>AI model</td><td>${h.gemini?'Gemini on':'Gemini off'}</td></tr><tr><td>Embeddings</td><td>${esc(p.embedding_method||'-')}</td></tr><tr><td>Intent model</td><td>Trained scikit-learn classifier</td></tr><tr><td>Last AI error</td><td>${esc(h.last_gemini_error||'none')}</td></tr></table>`}
async function loadDemo(){try{await api('/admin/demo',{method:'POST'});$('set_msg').innerHTML='<div class="note">Demo conversations added. Open Unified Inbox.</div>'}catch(e){$('set_msg').innerHTML='<div class="note err">'+esc(e.message)+'</div>'}}
async function resetDemo(){if(!confirm('Clear all chats, tickets, feedback and analytics?'))return;try{await api('/admin/reset',{method:'POST'});CUR=null;WSID=newSid();wRender([]);$('set_msg').innerHTML='<div class="note">Cleared.</div>'}catch(e){$('set_msg').innerHTML='<div class="note err">'+esc(e.message)+'</div>'}}

/* ---------- customer chat widget ---------- */
const newSid=()=>'w'+Math.random().toString(36).slice(2,10)+Date.now().toString(36).slice(-4);
let WSID;try{WSID=localStorage.getItem('sid')||newSid();localStorage.setItem('sid',WSID)}catch(e){WSID=newSid()}
let WGREET='Hi! How can I help you today?',WOPEN=false,WCOUNT=-1;
function toggleW(open){WOPEN=open===true?true:!WOPEN;$('wbox').classList.toggle('on',WOPEN);if(WOPEN)wPoll(true)}
function wRender(msgs){const el=$('wmsgs');let h=`<div class="msg bot">${md(WGREET)}</div>`;
 msgs.forEach((m,i)=>{h+=msgHtml2(m,i,msgs)});el.innerHTML=h;el.scrollTop=1e9}
function msgHtml2(m,i,all){if(m.role==='user')return `<div class="msg me">${md(m.text)}</div>`;
 const isAgent=m.role==='agent';let q='';for(let j=i-1;j>=0;j--)if(all[j].role==='user'){q=all[j].text;break}
 const last=i===all.length-1&&!isAgent;
 const acts=isAgent?'':`<div class="meta"><button class="act" onclick="wfb(this,'up')" data-q="${esc(q)}" data-a="${esc(m.text)}">&#128077;</button><button class="act" onclick="wfb(this,'down')" data-q="${esc(q)}" data-a="${esc(m.text)}">&#128078;</button>${last&&!(m.meta&&m.meta.action==='escalated')?`<button class="act" onclick="wHuman(this)" data-q="${esc(q)}" data-a="${esc(m.text)}">&#128100; Talk to human</button>`:''}</div>`;
 return `<div class="msg ${isAgent?'agent':'bot'}"><div class="who">${isAgent?'Agent '+esc((m.meta&&m.meta.agent)||''):esc(BOTNAME)}</div>${md(m.text)}${acts}</div>`}
async function wPoll(force){if(!WOPEN)return;try{const c=await api('/conversations/'+WSID);if(force||c.messages.length!==WCOUNT){WCOUNT=c.messages.length;wRender(c.messages)}}catch(e){if(force){WCOUNT=0;wRender([])}}}
function wask(t){$('wq').value=t;wsend()}
async function wsend(){const t=$('wq').value.trim();if(!t)return;$('wq').value='';const el=$('wmsgs');
 el.insertAdjacentHTML('beforeend',`<div class="msg me">${esc(t)}</div><div class="msg bot" id="wtyp">...</div>`);el.scrollTop=1e9;
 try{await api('/support/query',J('POST',{query:t,session_id:WSID}));await wPoll(true)}catch(e){const x=$('wtyp');if(x)x.textContent='Error: '+e.message}}
async function wfb(btn,r){try{await api('/feedback',J('POST',{query:btn.dataset.q,answer:btn.dataset.a,rating:r}));btn.style.borderColor='var(--ok)';btn.parentElement.querySelectorAll('.act').forEach(b=>{if(b!==btn&&b.textContent.length<3)b.disabled=true})}catch(e){alert(e.message)}}
async function wHuman(btn){try{await api('/escalate',J('POST',{query:btn.dataset.q,answer:btn.dataset.a,session_id:WSID}));await wPoll(true)}catch(e){alert(e.message)}}

/* ---------- boot ---------- */
(async()=>{await loadSys();try{WGREET=(await api('/settings')).greeting}catch(e){}loadProducts();loadDash()})();
setInterval(()=>{if(document.hidden)return;if(VIEW==='inbox')loadInbox();else if(VIEW==='dash')loadDash();if(WOPEN)wPoll(false)},5000);
</script></body></html>"""
