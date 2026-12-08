// T-088: local Edge print engine; HTML contains no remote assets, credentials or data rows.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=process.cwd(),port=9242;
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(root,'.cache/edge-academic-pdf')}`,'--window-size=1100,1400','about:blank'],{windowsHide:true,stdio:'ignore'});
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
let socket,id=0;const waiting=new Map();
function command(method,params={}){const current=++id;return new Promise((resolve,reject)=>{const timer=setTimeout(()=>{waiting.delete(current);reject(new Error('Print command timeout'));},60000);waiting.set(current,{resolve:value=>{clearTimeout(timer);resolve(value);},reject});socket.send(JSON.stringify({id:current,method,params}));});}
async function evaluate(expression){const data=await command('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(data.exceptionDetails)throw new Error('Local render failed');return data.result?.value;}
try{
 let targets;
 for(let attempt=0;attempt<40;attempt++){try{targets=await fetch(`http://127.0.0.1:${port}/json/list`).then(r=>r.json());if(targets.length)break;}catch{}await delay(250);}
 const target=targets?.find(item=>item.type==='page');if(!target)throw new Error('Edge not ready');
 socket=new WebSocket(target.webSocketDebuggerUrl);await new Promise((resolve,reject)=>{socket.addEventListener('open',resolve,{once:true});socket.addEventListener('error',reject,{once:true});});
 socket.addEventListener('message',event=>{const data=JSON.parse(event.data);if(data.id&&waiting.has(data.id)){const pending=waiting.get(data.id);waiting.delete(data.id);data.error?pending.reject(new Error('Print protocol failed')):pending.resolve(data.result);}});
 await command('Page.enable');await command('Runtime.enable');
 const version=await command('Browser.getVersion'),documents=[];
 for(const name of ['documento-tecnico-final','manual-usuario-y-runbook']){
  await command('Page.navigate',{url:pathToFileURL(path.join(root,'.cache/document-render',name+'.html')).href});
  for(let attempt=0;attempt<80;attempt++){if(await evaluate("document.readyState==='complete'&&document.body.innerText.includes('TRANSIT BI')"))break;await delay(100);}
  await evaluate('document.fonts.ready.then(()=>true)');
  await command('Emulation.setEmulatedMedia',{media:'print'});
  const pdf=await command('Page.printToPDF',{printBackground:true,preferCSSPageSize:true,displayHeaderFooter:true,
   headerTemplate:'<div style="font-family:Arial;font-size:8px;color:#63766a;width:100%;padding:0 17mm">TRANSIT BI · CENFOTEC · CONTRATO 5.3.0</div>',
   footerTemplate:'<div style="font-family:Arial;font-size:8px;color:#63766a;width:100%;padding:0 17mm;display:flex;justify-content:space-between"><span>Entrega académica · 08/12/2026</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>'});
  const bytes=Buffer.from(pdf.data,'base64');const destination=path.join(root,'docs/entregables',name+'.pdf');fs.writeFileSync(destination,bytes);
  const pages=(bytes.toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length;
  if(!pages)throw new Error('PDF contains no page objects');
  documents.push({name,pages,pdf_bytes:bytes.length});
  await command('Emulation.setEmulatedMedia',{media:'screen'});
  const shot=await command('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
  fs.writeFileSync(path.join(root,'docs/evidence/T-088',name+'-preview.png'),Buffer.from(shot.data,'base64'));
 }
 fs.writeFileSync(path.join(root,'docs/evidence/T-088/pdf-export.json'),JSON.stringify({result:'passed',command:'node infra/reporting/print_academic_pdf.mjs',exported_at_utc:new Date().toISOString(),renderer:version.product,renderer_version:version.revision,documents,external_uploads:0,word_automation:'Unavailable for unattended export; same Markdown rendered locally using Edge'},null,2)+'\n');
 console.log(JSON.stringify({result:'passed',documents,external_uploads:0}));
}finally{if(socket?.readyState===1){try{await command('Browser.close');}catch{}socket.close();}browser.kill();}
