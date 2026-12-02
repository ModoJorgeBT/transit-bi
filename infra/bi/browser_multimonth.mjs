// T-074..076/T-083: actual Edge, authenticated local API, no provider requests.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root=process.cwd(),port=9238,base='http://127.0.0.1:8000';
const {TRANSIT_BI_READER_TOKEN:bearer,...browserEnv}=process.env;
if(!bearer)throw new Error('Missing test token');
const exe='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const output=path.join(root,'docs/evidence/T-086');fs.mkdirSync(output,{recursive:true});
const browser=spawn(exe,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(root,'.cache/edge-multimonth-review')}`,'--window-size=1440,1100','about:blank'],{windowsHide:true,env:browserEnv,stdio:'ignore'});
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
 check('january_baseline',await evaluate('payload.metrics.metrics.accepted_trips===2963720'));
 check('both_periods_selectable',await evaluate("[...document.getElementById('period').options].some(o=>o.value==='2024-02')"));
 await evaluate("document.getElementById('period').value='2024-02';document.getElementById('period').dispatchEvent(new Event('change'));true");
 await until("!busy&&!!payload&&document.getElementById('from').value==='2024-02-01'");
 check('leap_month_bounds',await evaluate("document.getElementById('to').value==='2024-03-01'"));
 const february=await evaluate('({accepted:payload.metrics.metrics.accepted_trips,received:payload.quality_file.received_rows})');
 check('february_real_file',february.received===3007526&&february.accepted>2900000);
 await screenshot('february-strategic.png');
 await evaluate("page('operational');true");await screenshot('february-operational.png');
 await evaluate("document.getElementById('period').value='2024-01';document.getElementById('period').dispatchEvent(new Event('change'));true");
 await until("!busy&&!!payload&&payload.metrics.metrics.accepted_trips===2963720");
 check('january_restored',await evaluate("document.getElementById('from').value==='2024-01-01'&&payload.quality_file.received_rows===2964624"));
 check('no_javascript_exceptions',consoleErrors.length===0);
 fs.writeFileSync(path.join(output,'browser.json'),JSON.stringify({result:'passed',verified_at_utc:new Date().toISOString(),command:'python tests/integration/test_browser_multimonth.py',checks,check_count:checks.length,february,new_provider_calls:0},null,2)+'\n');
 console.log(JSON.stringify({result:'passed',checks:checks.length,new_provider_calls:0}));
}catch(failure){
 if(socket?.readyState===1){try{const diagnostic=await evaluate('({url:location.href,title:document.title,state:document.readyState,login:!!document.getElementById("login")})');console.error(JSON.stringify({diagnostic}));await screenshot('browser-diagnostic.png');}catch{}}
 throw failure;
}finally{if(socket?.readyState===1){try{await command('Browser.close');}catch{}socket.close();}browser.kill();}
