/* Diminui a foto no aparelho antes de enviar (o servidor aceita até 4 MB). */
(function () {
  const f = document.getElementById('form-anexo');
  if (!f) return;
  const arq = f.querySelector('input[type=file]'), bt = f.querySelector('button'), erro = document.getElementById('anexo-erro');
  f.addEventListener('submit', async e => {
    e.preventDefault();
    const a = arq.files[0];
    if (!a) return;
    let envio = a;
    bt.disabled = true; bt.textContent = 'Enviando…'; erro.hidden = true;
    if (a.type.startsWith('image/')) {
      try {
        const im = await createImageBitmap(a, { imageOrientation: 'from-image' }), k = Math.min(1, 1600 / Math.max(im.width, im.height));
        const c = document.createElement('canvas'); c.width = Math.round(im.width * k); c.height = Math.round(im.height * k);
        const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height);
        const b = await new Promise(r => c.toBlob(r, 'image/jpeg', .85));
        if (b) envio = new File([b], a.name.replace(/\.\w+$/, '') + '.jpg', { type: 'image/jpeg' });
      } catch (_) { /* segue com o original; o servidor confere */ }
    }
    if (envio.size > 3.9 * 1024 * 1024) {
      erro.textContent = 'Arquivo grande demais: o limite é 4 MB. Se for PDF, salve em tamanho menor.'; erro.hidden = false;
      bt.disabled = false; bt.textContent = 'Incluir'; return;
    }
    try { const t = new DataTransfer(); t.items.add(envio); arq.files = t.files; } catch (_) { /* navegador antigo: vai o original */ }
    f.submit();
  });
})();
