const $ = (id) => document.getElementById(id);
const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
function addMessage(role, text, model='') {
  const messages = $('messages');
  messages.querySelector('.empty')?.remove();
  const bubble = document.createElement('div');
  bubble.className = `bubble ${role}`;
  bubble.innerHTML = role === 'assistant' ? `<span class="model-tag">${escapeHtml(model)}</span>${escapeHtml(text)}` : escapeHtml(text);
  messages.append(bubble); messages.scrollTop = messages.scrollHeight;
}
function renderSources(sources=[]) {
  $('sourceCount').textContent = `${sources.length} SOURCE${sources.length===1?'':'S'}`;
  $('sources').innerHTML = sources.length ? sources.map(item=>`<article class="source"><b>${escapeHtml(item.source_id)} · ${escapeHtml(item.title)}</b><p>${escapeHtml(item.text)}</p></article>`).join('') : '<div class="empty small-empty">No matching policy passages were found.</div>';
}
function renderTrace(rows=[]) {
  $('traceRows').innerHTML = rows.length ? rows.map(item=>`<div class="trace-row"><i></i><div><b>${escapeHtml(item.type)}</b> · ${escapeHtml(item.detail)}${item.redactions ? ` (${item.redactions} match${item.redactions===1?'':'es'} redacted)` : ''}${item.sources?.length ? `<br>Sources: ${escapeHtml(item.sources.join(', '))}` : ''}</div></div>`).join('') : '<div class="empty small-empty">No trace details.</div>';
}
async function health() {
  try { const r=await fetch('/api/health'); const d=await r.json(); $('healthDot').classList.add('ok'); $('healthText').textContent=`LOCAL WORKSPACE · ${d.policy_passages} POLICY PASSAGES`; }
  catch { $('healthText').textContent='WORKSPACE OFFLINE'; }
}
$('askForm').addEventListener('submit', async (event) => {
  event.preventDefault(); const question=$('question').value.trim(); if(!question)return;
  addMessage('user',question); $('question').value=''; $('send').disabled=true; $('send').textContent='Working…';
  try {
    const response=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question,model:$('model').value,mode:$('mode').value})});
    const data=await response.json(); if(!response.ok)throw new Error(data.error||'Request failed');
    addMessage('assistant',data.answer,data.model); renderSources(data.evidence||[]); renderTrace(data.trace);
  } catch(error) { addMessage('assistant',error.message,'SYSTEM'); renderTrace([{type:'error',detail:error.message}]); }
  finally { $('send').disabled=false; $('send').innerHTML='Ask LedgerCopilot <span>↗</span>'; }
});
document.querySelectorAll('[data-prompt]').forEach(button=>button.addEventListener('click',()=>{ $('question').value=button.dataset.prompt; $('question').focus(); }));
$('evaluate').addEventListener('click',async()=>{
  const button=$('evaluate'),out=$('evalResult'); button.disabled=true; out.textContent='Running synthetic evaluation…';
  try { const response=await fetch('/api/evaluate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mode:$('mode').value,model:$('model').value})}); const data=await response.json(); if(!response.ok)throw new Error(data.error||'Evaluation failed'); out.textContent=`${data.passed}/${data.total} heuristic checks passed (${Math.round(data.pass_rate*100)}%). ${data.note}`; }
  catch(error){out.textContent=error.message;} finally{button.disabled=false;}
});
health();
