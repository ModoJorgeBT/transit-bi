'use strict';
// T-087 / CHAT-001..005. Token stays in dashboard memory; no direct Azure connection.
let chatBusy=false,chatAvailable=false,lastQuestion=null;
const chatMessages={chat_disabled:'El chat está deshabilitado en este entorno.',chat_daily_budget:'Se alcanzó el límite compartido de 20 preguntas nuevas por día UTC.',authentication:'Azure rechazó la credencial del servidor.',quota:'Azure no tiene cuota disponible.',chat_attempt_interrupted:'La ejecución se interrumpió. No se repitió la llamada para evitar un cobro duplicado.',context_limit:'La evidencia supera el contexto permitido para esta selección.'};
function chatStatus(text){$('chat-status').textContent=text;}
function chatControls(){
 $('chat-send').disabled=chatBusy||!chatAvailable||!payload||busy;
 $('chat-question').disabled=chatBusy;
}
async function refreshChat(){
 try{const status=await api('/bi/chat');chatAvailable=status.enabled;chatStatus(status.enabled?'Listo · hasta '+status.daily_limit+' preguntas nuevas al día, compartidas. Cada envío puede consumir Azure.':'Chat deshabilitado. Los indicadores siguen disponibles.');}
 catch{chatAvailable=false;chatStatus('Conecta con tu token para consultar al asistente.');}
 chatControls();
}
window.addEventListener('transit:loaded',refreshChat);
function chatNode(tag,text,parent){const node=document.createElement(tag);node.textContent=text;parent.appendChild(node);return node;}
function chatEntry(question,scope){
 const entry=document.createElement('article');entry.className='chat-entry';
 chatNode('h4',question,entry);
 chatNode('p','Mes '+scope.period+' · '+scope.date_from+' a '+scope.date_to+' (fin exclusivo) · origen '+(scope.pickup_location_id??'todas las zonas')+' · destino '+(scope.dropoff_location_id??'todas las zonas')+' · snapshot '+scope.snapshot_id,entry).className='footnote';
 const body=chatNode('p','Esperando respuesta…',entry);body.className='chat-answer';
 const history=$('chat-history');history.appendChild(entry);
 while(history.children.length>10)history.firstElementChild.remove();
 return {entry,body};
}
async function chatRequest(path,options={}){
 const response=await fetch('/api/v1'+path,{...options,headers:{Authorization:'Bearer '+bearer,'Content-Type':'application/json',...(options.headers||{})},cache:'no-store'});
 const data=await response.json();
 if(!response.ok)throw new Error(chatMessages[data.error?.code]||data.error?.message||'No se pudo consultar al asistente.');
 return data;
}
$('chat-form').addEventListener('submit',async event=>{
 event.preventDefault();if(chatBusy||!payload||busy||!chatAvailable)return;
 const question=$('chat-question').value.trim();if(question.length<3)return;
 const scope={snapshot_id:payload.snapshot.snapshot_id,period:payload.snapshot.period.slice(0,7),...payload.metrics.filters};
 const body={question,...scope};delete body.period;
 const canonical=JSON.stringify(body);
 if(!lastQuestion||lastQuestion.canonical!==canonical)lastQuestion={canonical,key:crypto.randomUUID(),job:null};
 const submission=lastQuestion,{entry,body:answer}=chatEntry(question,scope);
 chatBusy=true;chatControls();chatStatus('Consultando la evidencia del snapshot seleccionado…');
 try{
  if(!submission.job){const queued=await chatRequest('/bi/questions',{method:'POST',headers:{'Idempotency-Key':submission.key},body:canonical});submission.job=queued.job_id;}
  let completed=false;
  for(let attempt=0;attempt<180;attempt++){
   const response=await chatRequest('/bi/questions/'+submission.job);
   if(response.status==='failed')throw new Error('El trabajo no se completó. '+(chatMessages[response.error_code]||'Puedes volver a consultar su estado con el mismo envío.'));
   if(response.result){
    const result=response.result;answer.textContent=result.answer;
    if(result.origin==='unavailable')chatNode('p',chatMessages[result.error_code]||'Proveedor no disponible ('+result.error_code+').',entry).className='footnote';
    if(result.evidence?.length){const details=document.createElement('details');entry.appendChild(details);chatNode('summary','Fuentes de la respuesta · '+(result.model||'Azure'),details);const list=document.createElement('ul');details.appendChild(list);for(const fact of result.evidence)chatNode('li',fact.id+': '+fact.text,list);}
    if(result.limitations?.length)chatNode('p',result.limitations.join(' '),entry).className='footnote';
    completed=true;chatStatus('Respuesta recibida. Conserva el alcance indicado junto a la pregunta.');break;
   }
   await new Promise(resolve=>setTimeout(resolve,1000));
  }
  if(!completed)throw new Error('El trabajo continúa en cola. Envía la misma pregunta con los mismos filtros para consultar su estado sin duplicarlo.');
 }catch(error){answer.textContent=error.message;chatStatus('No se pudo completar la consulta. Reenviar la misma pregunta reutiliza su trabajo.');}
 finally{chatBusy=false;chatControls();}
});
$('chat-clear').addEventListener('click',()=>{$('chat-history').replaceChildren();});
$('chat-open').addEventListener('click',()=>{$('chat-title').scrollIntoView({behavior:'smooth',block:'start'});$('chat-question').focus({preventScroll:true});});
