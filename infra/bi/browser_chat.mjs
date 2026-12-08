// T-087 / CHAT-001: real Edge and API; chat response fixture intercepted in this test only.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root=process.cwd(),port=9239,base='http://127.0.0.1:8000';
const {TRANSIT_BI_READER_TOKEN:bearer,...browserEnv}=process.env;
if(!bearer)throw new Error('Missing test token');
const exe='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const output=path.join(root,'docs/evidence/T-087');fs.mkdirSync(output,{recursive:true});
const browser=spawn(exe,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(root,'.cache/edge-chat-review')}`,'--window-size=1440,1100','about:blank'],{windowsHide:true,env:browserEnv,stdio:'ignore'});
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
let socket,id=0;const waiting=new Map(),checks=[],consoleErrors=[];
function check(name,value){checks.push({name,passed:!!value});if(!value)throw new Error('Failed browser check: '+name);}
async function command(method,params={}){const current=++id;return new Promise((resolve,reject)=>{const timer=setTimeout(()=>{waiting.delete(current);reject(new Error('Browser command timeout'));},30000);waiting.set(current,{resolve:value=>{clearTimeout(timer);resolve(value);},reject});socket.send(JSON.stringify({id:current,method,params}));});}
async function evaluate(expression){const data=await command('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(data.exceptionDetails)throw new Error('Browser evaluation failed');return data.result?.value;}
async function until(expression){for(let attempt=0;attempt<100;attempt++){if(await evaluate(expression))return;await delay(200);}throw new Error('Browser state timeout');}
async function screenshot(name){const data=await command('Page.captureScreenshot',{format:'png',captureBeyondViewport:false,fromSurface:true});fs.writeFileSync(path.join(output,name),Buffer.from(data.data,'base64'));}
try{
 let targets;
 for(let attempt=0;attempt<40;attempt++){try{targets=await fetch(`http://127.0.0.1:${port}/json/list`).then(r=>r.json());if(targets.length)break;}catch{}await delay(250);}
 if(!targets?.length)throw new Error('Edge did not start');
 const target=targets.find(item=>item.type==='page'&&item.url==='about:blank')||targets.find(item=>item.type==='page');
 if(!target)throw new Error('No browser page target');
 socket=new WebSocket(target.webSocketDebuggerUrl);
 await new Promise((resolve,reject)=>{socket.addEventListener('open',resolve,{once:true});socket.addEventListener('error',reject,{once:true});});
 socket.addEventListener('message',event=>{const data=JSON.parse(event.data);if(data.id&&waiting.has(data.id)){const pending=waiting.get(data.id);waiting.delete(data.id);data.error?pending.reject(new Error('CDP error')):pending.resolve(data.result);}if(data.method==='Runtime.exceptionThrown')consoleErrors.push('javascript_exception');});
 await command('Page.enable');await command('Runtime.enable');
 await command('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});
 await command('Page.navigate',{url:base});
 await until("document.readyState==='complete'&&!!document.getElementById('login')");
 check('public_shell_renders',await evaluate("document.title.includes('TRANSIT BI')"));
 await evaluate("document.getElementById('connect').click();document.getElementById('token').value="+JSON.stringify(bearer)+";document.getElementById('login').close('connect');true");
 await until("typeof payload!=='undefined'&&!!payload&&!busy");

 await until("chatAvailable&&!chatBusy");
 check('live_chat_enabled',await evaluate("!document.getElementById('chat-send').disabled"));
 check('shared_chat_visible',await evaluate("!!document.getElementById('chat-form')&&!!document.getElementById('chat-open')"));
 await evaluate("document.getElementById('chat-open').click();true");
 await evaluate("document.getElementById('chat-title').scrollIntoView({behavior:'instant',block:'start'});true");
 await screenshot('chat-desktop.png');
 // Intercept ONLY chat POST/result in browser memory. No jobs or Azure calls are created.
 await evaluate(`window.__originalFetch=window.fetch;window.__chatPosts=0;window.fetch=async(input,options)=>{const url=new URL(input,location.origin);if(url.pathname==='/api/v1/bi/questions'&&options?.method==='POST'){window.__chatPosts++;window.__chatBody=JSON.parse(options.body);return new Response(JSON.stringify({job_id:'synthetic-ui-job',status:'queued',reused:false}),{status:202,headers:{'Content-Type':'application/json'}});}if(url.pathname==='/api/v1/bi/questions/synthetic-ui-job'){return new Response(JSON.stringify({status:'succeeded',result:{answer:'Prueba de interfaz: <img src=x onerror=alert(1)>',origin:'synthetic_test_only',answerable:true,model:'synthetic-test-only',evidence:[{id:'metric.accepted_trips',text:'Dato sint?tico de prueba UI'}],limitations:['Prueba UI sin llamada Azure.']}}),{status:200,headers:{'Content-Type':'application/json'}});}return window.__originalFetch(input,options);};true`);
 await evaluate("document.getElementById('chat-question').value='?Cu?ntos viajes hubo?';document.getElementById('chat-form').requestSubmit();true");
 await until("!chatBusy&&document.querySelectorAll('.chat-entry').length===1");
 check('applied_snapshot_sent',await evaluate("window.__chatBody.snapshot_id===payload.snapshot.snapshot_id&&window.__chatBody.date_to===payload.metrics.filters.date_to"));
 check('answer_escapes_html',await evaluate("document.querySelector('.chat-answer').textContent.includes('<img')&&!document.querySelector('.chat-entry img')"));
 check('source_details_rendered',await evaluate("document.querySelector('.chat-entry details').textContent.includes('metric.accepted_trips')"));
 check('scope_visible',await evaluate("document.querySelector('.chat-entry .footnote').textContent.includes('2024-01')"));
 await evaluate("document.getElementById('chat-form').requestSubmit();true");
 await until("!chatBusy&&document.querySelectorAll('.chat-entry').length===2");
 check('same_question_reuses_job',await evaluate("window.__chatPosts===1"));
 await evaluate("document.getElementById('chat-clear').click();true");
 check('clear_conversation',await evaluate("document.getElementById('chat-history').children.length===0"));
 await command('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
 await evaluate("document.getElementById('chat-open').click();true");
 await evaluate("document.getElementById('chat-title').scrollIntoView({behavior:'instant',block:'start'});true");
 await screenshot('chat-mobile.png');
 check('mobile_no_horizontal_overflow',await evaluate("document.documentElement.scrollWidth<=document.documentElement.clientWidth+1"));
 check('no_javascript_exceptions',consoleErrors.length===0);
 await evaluate('window.fetch=window.__originalFetch;true');
 fs.writeFileSync(path.join(output,'browser.json'),JSON.stringify({result:'passed',verified_at_utc:new Date().toISOString(),command:'python tests/integration/test_browser_chat.py',checks,check_count:checks.length,real_browser:'Edge',real_api_availability:true,answer_rendering:'synthetic response intercepted in browser only',new_provider_calls:0},null,2)+'\n');
 console.log(JSON.stringify({result:'passed',checks:checks.length,new_provider_calls:0}));
}catch(failure){
 if(socket?.readyState===1){try{await screenshot('browser-diagnostic.png');}catch{}}
 throw failure;
}finally{if(socket?.readyState===1){try{await command('Browser.close');}catch{}socket.close();}browser.kill();}
