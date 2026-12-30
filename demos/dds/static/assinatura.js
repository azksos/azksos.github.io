/* Quadro de assinatura (dedo, caneta ou mouse). Envia sem sair da página: se a internet cair, a assinatura não se perde. */
(function () {
  const form = document.getElementById('form-assin');
  if (!form) return;
  const cv = document.getElementById('pad'), ctx = cv.getContext('2d'), ok = document.getElementById('assin-ok'),
    erro = document.getElementById('assin-erro'), rotulo = ok.textContent;
  let desenhou = false, ativo = false, ult = null, larg = 0;
  function ajustar() {
    const r = cv.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (!r.width || r.width === larg) return;
    larg = r.width;
    const img = desenhou ? cv.toDataURL() : null;
    cv.width = Math.round(r.width * dpr); cv.height = Math.round(r.height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.lineCap = ctx.lineJoin = 'round'; ctx.strokeStyle = '#1b2a4a'; ctx.lineWidth = 2.6;
    if (img) { const i = new Image(); i.onload = () => ctx.drawImage(i, 0, 0, r.width, r.height); i.src = img; }
  }
  function ponto(e) { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
  cv.addEventListener('pointerdown', e => { ativo = true; ult = ponto(e); cv.setPointerCapture(e.pointerId); e.preventDefault(); });
  cv.addEventListener('pointermove', e => {
    if (!ativo) return;
    const p = ponto(e);
    ctx.beginPath(); ctx.moveTo(ult[0], ult[1]); ctx.lineTo(p[0], p[1]); ctx.stroke(); ult = p;
    if (!desenhou) { desenhou = true; ok.disabled = false; }
    e.preventDefault();
  });
  ['pointerup', 'pointercancel'].forEach(t => cv.addEventListener(t, () => { ativo = false; }));
  document.getElementById('assin-limpar').onclick = () => { ctx.clearRect(0, 0, cv.width, cv.height); desenhou = false; ok.disabled = true; };
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (!desenhou || ok.disabled) return;
    const dados = new FormData(form);
    dados.set('assinatura', cv.toDataURL('image/png'));
    ok.disabled = true; ok.textContent = 'Enviando…'; erro.hidden = true;
    let msg = 'Sem internet no momento. Sua assinatura continua aqui: toque em confirmar de novo.';
    try {
      const r = await fetch(form.action, { method: 'POST', body: dados, headers: { 'X-Requested-With': 'fetch' } });
      const j = await r.json().catch(() => ({}));
      if (r.ok && j.url) { location.replace(j.url); return; }
      msg = j.erro || 'Não consegui gravar. Tente de novo.';
    } catch (_) { /* sem rede: mantém a mensagem */ }
    erro.textContent = msg; erro.hidden = false; ok.disabled = false; ok.textContent = rotulo;
  });
  window.addEventListener('resize', ajustar);
  const det = form.closest('details');
  if (det) det.addEventListener('toggle', ajustar);
  ajustar();
})();
