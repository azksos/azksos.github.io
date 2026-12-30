let selectedItem = null;
let currentUser = null;
let csrfToken = null;
const $ = id => document.getElementById(id);
const esc = value => String(value ?? '').replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
const labels = {center:'Centro',warehouse:'Depósito',batch:'Lote',position:'Posição',quantity:'Quantidade'};

// ---------------------------------------------------------------------------
// Fetch com token CSRF automático (necessário em toda chamada que muda estado)
// ---------------------------------------------------------------------------
async function api(path, options){
  options = options || {};
  const headers = Object.assign({}, options.headers || {});
  if(options.body && !(options.body instanceof FormData)) headers['Content-Type'] = 'application/json';
  if(csrfToken) headers['X-CSRF-Token'] = csrfToken;
  const r = await fetch(path, Object.assign({}, options, { headers }));
  if(r.status === 401){ window.location.href = '/login.html'; throw new Error('Sessão expirada.'); }
  return r;
}
async function fetchCsrfToken(){
  const r = await fetch('/api/csrf-token');
  if(r.ok){ const d = await r.json(); csrfToken = d.csrfToken; }
}

// ---------------------------------------------------------------------------
// Sessão / autenticação
// ---------------------------------------------------------------------------
async function checkSession(){
  await fetchCsrfToken();
  const r = await fetch('/api/session');
  if(!r.ok){ window.location.href = '/login.html'; return null; }
  const data = await r.json();
  currentUser = data.user;
  $('currentUser').textContent = `${currentUser.username} (${currentUser.role === 'admin' ? 'admin' : 'operador'})`;
  return currentUser;
}

// ---------------------------------------------------------------------------
// Navegação
// ---------------------------------------------------------------------------
function showPage(id){
  document.querySelectorAll('.page').forEach(x=>x.classList.toggle('active',x.id===id));
  document.querySelectorAll('.nav').forEach(x=>x.classList.toggle('active',x.dataset.target===id));
  $('pageTitle').textContent = {dashboard:'Dashboard',importacao:'Importar MB52',conferencia:'Conferência',historico:'Histórico',usuarios:'Usuários',seguranca:'Segurança',auditoria:'Auditoria'}[id];
  document.querySelector('.sidebar').classList.remove('open');
  if(id==='historico') loadHistory();
  if(id==='conferencia') loadFilters();
}
document.querySelectorAll('.nav').forEach(b=>b.onclick=()=>showPage(b.dataset.target));
document.querySelectorAll('.go-check').forEach(b=>b.onclick=()=>showPage('conferencia'));
document.querySelectorAll('.go-import').forEach(b=>b.onclick=()=>showPage('importacao'));
$('menuBtn').onclick=()=>document.querySelector('.sidebar').classList.toggle('open');

// ---------------------------------------------------------------------------
// Dashboard
// ---------------------------------------------------------------------------
async function loadStatus(){
  const r = await fetch('/api/status'); if(!r.ok) return;
  const s = await r.json();
  $('kpiItems').textContent=s.items.toLocaleString('pt-BR');
  $('kpiSkus').textContent=s.uniqueSkus.toLocaleString('pt-BR');
  $('kpiChecks').textContent=s.checks.toLocaleString('pt-BR');
  $('kpiDivergences').textContent=s.divergences.toLocaleString('pt-BR');
  $('lastImport').textContent=s.importInfo?`${s.importInfo.fileName} | ${s.importInfo.newRows} novo(s), ${s.importInfo.updatedRows} atualizado(s)${s.importInfo.resolvedDivergences?`, ${s.importInfo.resolvedDivergences} divergência(s) resolvida(s)`:''} | ${new Date(s.importInfo.importedAt).toLocaleString('pt-BR')}`:'Nenhuma planilha importada';
}

// ---------------------------------------------------------------------------
// Importação
// ---------------------------------------------------------------------------
const fileInput=$('excelFile');
fileInput.onchange=()=>{const f=fileInput.files[0];$('fileName').textContent=f?`${f.name} (${(f.size/1024/1024).toFixed(2)} MB)`:'Arquivos XLSX ou XLS';$('importBtn').disabled=!f;};
const dz=$('dropzone');
['dragenter','dragover'].forEach(e=>dz.addEventListener(e,x=>{x.preventDefault();dz.classList.add('drag')}));
['dragleave','drop'].forEach(e=>dz.addEventListener(e,x=>{x.preventDefault();dz.classList.remove('drag')}));
dz.addEventListener('drop',e=>{fileInput.files=e.dataTransfer.files;fileInput.onchange();});
$('importBtn').onclick=async()=>{
  const message=$('importMessage'); const btn=$('importBtn');
  message.className='message info'; message.textContent='Lendo todas as linhas da planilha...'; btn.disabled=true;
  const fd=new FormData(); fd.append('file',fileInput.files[0]);
  try{const r=await api('/api/import',{method:'POST',body:fd});const data=await r.json();if(!r.ok)throw new Error(data.error);message.className='message success';message.textContent=data.message;await loadStatus();}
  catch(e){message.className='message error';message.textContent=e.message;} finally{btn.disabled=false;}
};

// ---------------------------------------------------------------------------
// Filtros
// ---------------------------------------------------------------------------
async function loadFilters(){
  const r = await fetch('/api/filters'); if(!r.ok) return;
  const { centers, warehouses } = await r.json();
  const fillSelect = (select, values) => {
    const current = select.value;
    select.innerHTML = '<option value="">Todos</option>' + values.map(v=>`<option value="${esc(v)}">${esc(v)}</option>`).join('');
    if(values.includes(current)) select.value = current;
  };
  fillSelect($('filterCenter'), centers);
  fillSelect($('filterWarehouse'), warehouses);
}
$('filterCenter').onchange = search;
$('filterWarehouse').onchange = search;

// ---------------------------------------------------------------------------
// Busca / conferência
// ---------------------------------------------------------------------------
$('searchBtn').onclick=search;$('searchInput').addEventListener('keydown',e=>{if(e.key==='Enter')search()});
async function search(){
  const q=$('searchInput').value.trim();
  const center=$('filterCenter').value;
  const warehouse=$('filterWarehouse').value;
  if(!q && !center && !warehouse) return;
  const params=new URLSearchParams();
  if(q) params.set('q', q);
  if(center) params.set('center', center);
  if(warehouse) params.set('warehouse', warehouse);
  const items=await fetch(`/api/items?${params}`).then(r=>r.json());
  $('searchMessage').className=`message ${items.length?'success':'error'}`;$('searchMessage').textContent=items.length?`${items.length} resultado(s). Selecione a linha correta.`:'Nenhum material encontrado.';
  $('results').innerHTML=items.map(item=>`<article class="result-card" data-id="${esc(item.id)}"><div><span>SKU</span><strong>${esc(item.sku)}</strong></div><div><span>Descrição</span><strong>${esc(item.description)}</strong></div><div><span>Centro</span><strong>${esc(item.center)}</strong></div><div><span>Depósito</span><strong>${esc(item.warehouse)}</strong></div><div><span>Lote</span><strong>${esc(item.batch||'-')}</strong></div><div><span>Posição</span><strong>${esc(item.position||'-')}</strong></div><button class="secondary">Conferir</button></article>`).join('');
  document.querySelectorAll('.result-card').forEach(card=>card.onclick=()=>selectItem(items.find(x=>String(x.id)===card.dataset.id)));
}
function selectItem(item){
  selectedItem=item;$('checkPanel').classList.remove('hidden');$('selectedSku').textContent=`SKU ${item.sku}`;
  $('systemFields').innerHTML=`<dl><div><dt>Descrição</dt><dd>${esc(item.description)}</dd></div><div><dt>Centro</dt><dd>${esc(item.center)}</dd></div><div><dt>Depósito</dt><dd>${esc(item.warehouse)}</dd></div><div><dt>Lote</dt><dd>${esc(item.batch||'-')}</dd></div><div><dt>Posição</dt><dd>${esc(item.position||'-')}</dd></div><div><dt>Utilização livre</dt><dd>${esc(item.quantity)} ${esc(item.unit)}</dd></div></dl>`;
  $('actualCenter').value=item.center;$('actualWarehouse').value=item.warehouse;$('actualBatch').value=item.batch;$('actualPosition').value=item.position;$('actualQuantity').value=item.quantity;$('actualNote').value='';
  $('checkMessage').className='message hidden';$('checkPanel').scrollIntoView({behavior:'smooth'});
}
$('checkForm').onsubmit=async e=>{
  e.preventDefault();if(!selectedItem)return;
  const payload={id:selectedItem.id,center:$('actualCenter').value,warehouse:$('actualWarehouse').value,batch:$('actualBatch').value,position:$('actualPosition').value,quantity:$('actualQuantity').value,note:$('actualNote').value};
  const r=await api('/api/check',{method:'POST',body:JSON.stringify(payload)});const data=await r.json();const m=$('checkMessage');m.className=`message ${r.ok?'success':'error'}`;m.textContent=r.ok?data.message:data.error;if(r.ok){await loadStatus();await search();$('checkPanel').classList.add('hidden');}
};

// ---------------------------------------------------------------------------
// Histórico
// ---------------------------------------------------------------------------
async function loadHistory(){
  const rows=await api('/api/history').then(r=>r.json());
  const statusBadge=h=>{
    if(!h.hasDivergence) return '<span class="badge ok">Correto</span>';
    if(h.divergenceResolved) return '<span class="badge warn">Corrigido no SAP</span>';
    return '<span class="badge bad">Pendente</span>';
  };
  $('historyBody').innerHTML=rows.length?rows.map(h=>`<tr><td>${new Date(h.checkedAt).toLocaleString('pt-BR')}</td><td>${esc(h.user)}</td><td><strong>${esc(h.sku)}</strong></td><td>${statusBadge(h)}</td><td>${h.differences.length?h.differences.map(x=>labels[x]).join(', '):'-'}</td></tr>`).join(''):'<tr><td colspan="5">Nenhuma conferência registrada.</td></tr>';
}

// ---------------------------------------------------------------------------
// Início
// ---------------------------------------------------------------------------
(async function init(){
  const user = await checkSession();
  if(!user) return;
  await loadStatus();
  await loadFilters();
})();
