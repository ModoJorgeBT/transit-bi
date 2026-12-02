// T-074..076/T-083: actual Edge, authenticated local API, no provider requests.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root=process.cwd(),port=9237,base='http://127.0.0.1:8000';
const {TRANSIT_BI_READER_TOKEN:bearer,...browserEnv}=process.env;
if(!bearer)throw new Error('Missing test token');
const exe='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const output=path.join(root,'docs/evidence/bi');fs.mkdirSync(output,{recursive:true});
const browser=spawn(exe,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(root,'.cache/edge-delivery-review')}`,'--window-size=1440,1100','about:blank'],{windowsHide:true,env:browserEnv,stdio:'ignore'});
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
 socket=new WebSocket(targets[0].webSocketDebuggerUrl);
 await new Promise((resolve,reject)=>{socket.addEventListener('open',resolve,{once:true});socket.addEventListener('error',reject,{once:true});});
 socket.addEventListener('message',event=>{const data=JSON.parse(event.data);if(data.id&&waiting.has(data.id)){const pending=waiting.get(data.id);waiting.delete(data.id);data.error?pending.reject(new Error('CDP error')):pending.resolve(data.result);}if(data.method==='Runtime.exceptionThrown')consoleErrors.push('javascript_exception');});
 await command('Page.enable');await command('Runtime.enable');
 await command('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});
 await command('Page.navigate',{url:base});
 await until("document.readyState==='complete'&&!!document.getElementById('login')");
 check('public_shell_renders',await evaluate("document.title.includes('TRANSIT BI')"));
 await evaluate("document.getElementById('connect').click();document.getElementById('token').value="+JSON.stringify(bearer)+";document.getElementById('login').close('connect');true");
 await until("typeof payload!=='undefined'&&!!payload&&!busy");
 check('real_month_loaded',await evaluate('payload.metrics.metrics.accepted_trips===2963720'));
 check('six_kpi_cards',await evaluate("document.querySelectorAll('.kpi').length===6"));
 check('charts_and_routes_render',await evaluate("document.querySelectorAll('.chart svg').length===2&&document.querySelectorAll('#routes tbody tr').length>0"));
 check('token_not_in_dom',await evaluate("document.getElementById('token').value===''"));
 await screenshot('strategic-desktop.png');
 await evaluate("page('operational');true");
 check('operational_quality_reconciles',await evaluate('payload.quality_file.received_rows===2964624&&payload.analysis.summary.alerts===1793'));
 await screenshot('operational-desktop.png');
 await evaluate("document.getElementById('severity').value='medium';document.getElementById('severity').dispatchEvent(new Event('change'));true");
 await until("!busy&&payload.alerts.length>0&&payload.alerts.every(a=>a.severity==='medium')");
 check('server_severity_filter_has_medium_results',await evaluate('payload.alert_counts.medium>0&&payload.alert_counts.high===0'));
 await evaluate("document.getElementById('severity').value='';document.getElementById('explanation').value='succeeded';document.getElementById('explanation').dispatchEvent(new Event('change'));true");
 await until("!busy&&payload.alerts.length>=5&&payload.alerts.every(a=>a.explanation_state==='succeeded')");
 check('persisted_explanations_findable_in_ui',await evaluate('payload.alert_counts.total>=5&&payload.alert_counts.total===payload.alerts.length'));
 await evaluate("document.querySelector('[data-alert]').click();true");
 await until("!document.getElementById('detail').hidden&&document.getElementById('detail').innerText.includes('azure_openai_responses')");
 check('real_explanation_origin',await evaluate("document.getElementById('detail').innerText.includes('azure_openai_responses')"));
 check('real_explanation_sections',await evaluate("document.getElementById('detail').innerText.includes('Hipótesis no confirmadas')&&document.getElementById('detail').innerText.includes('Verificaciones sugeridas')&&document.getElementById('detail').innerText.includes('Limitaciones')"));
 await evaluate("document.getElementById('detail').scrollIntoView();true");await screenshot('real-explanation.png');
 await evaluate("document.getElementById('severity').value='';document.getElementById('explanation').value='';document.getElementById('from').value='2024-01-15';document.getElementById('to').value='2024-01-16';document.getElementById('pickup').value='161';document.getElementById('dropoff').value='230';document.getElementById('filters').dispatchEvent(new Event('submit',{cancelable:true}));true");
 await until("!busy&&payload.metrics.filters.date_from==='2024-01-15'");
 check('date_and_both_zone_filters',await evaluate('payload.origins.every(x=>x.pickup_zone_key===161)&&payload.destinations.every(x=>x.dropoff_zone_key===230)&&payload.daily.length<=1'));
 check('quality_whole_file_label_consistent',await evaluate('payload.quality_file.received_rows===2964624'));
 await command('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
 await evaluate("page('strategic');window.scrollTo(0,0);true");await delay(150);await screenshot('strategic-mobile.png');
 check('mobile_no_horizontal_overflow',await evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'));
 check('no_javascript_exceptions',consoleErrors.length===0);
 fs.writeFileSync(path.join(output,'browser.json'),JSON.stringify({result:'passed',verified_at_utc:new Date().toISOString(),command:'python tests/integration/test_browser.py',browser:'Microsoft Edge headless/CDP',real_sql_api:true,new_provider_calls:0,checks,check_count:checks.length,screenshots:['strategic-desktop.png','operational-desktop.png','real-explanation.png','strategic-mobile.png']},null,2)+'\n');
 console.log(JSON.stringify({result:'passed',checks:checks.length,new_provider_calls:0}));
}catch(failure){
 if(socket?.readyState===1){try{const diagnostic=await evaluate('({url:location.href,title:document.title,state:document.readyState,login:!!document.getElementById("login")})');console.error(JSON.stringify({diagnostic}));await screenshot('browser-diagnostic.png');}catch{}}
 throw failure;
}finally{if(socket?.readyState===1){try{await command('Browser.close');}catch{}socket.close();}browser.kill();}
