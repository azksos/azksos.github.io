/* Baixa cada arquivo do backup e monta o .zip aqui no navegador (sem compressão: PDF e foto já são comprimidos). */
(function () {
  const form = document.getElementById('form-backup');
  if (!form) return;
  const bt = form.querySelector('button'), info = document.getElementById('backup-info'),
    barra = document.getElementById('backup-barra'), rotulo = bt.textContent;
  const tab = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1; return n; });
  const crc = b => { let c = ~0; for (let i = 0; i < b.length; i++) c = tab[(c ^ b[i]) & 255] ^ (c >>> 8); return ~c >>> 0; };
  function zip(arqs) {
    const partes = [], indice = [], a = new Date();
    const hora = a.getHours() << 11 | a.getMinutes() << 5 | a.getSeconds() >> 1,
      dia = (a.getFullYear() - 1980) << 9 | (a.getMonth() + 1) << 5 | a.getDate();
    let pos = 0, tamIndice = 0;
    for (const { nome, dados } of arqs) {
      const n = new TextEncoder().encode(nome), soma = crc(dados);
      const l = new DataView(new ArrayBuffer(30)), c = new DataView(new ArrayBuffer(46));
      l.setUint32(0, 0x04034b50, true); c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true);
      for (const [v, o] of [[l, 4], [c, 6]]) {
        v.setUint16(o, 20, true); v.setUint16(o + 2, 0x0800, true); v.setUint16(o + 6, hora, true); v.setUint16(o + 8, dia, true);
        v.setUint32(o + 10, soma, true); v.setUint32(o + 14, dados.length, true); v.setUint32(o + 18, dados.length, true);
        v.setUint16(o + 22, n.length, true);
      }
      c.setUint32(42, pos, true);
      partes.push(l.buffer, n, dados); indice.push(c.buffer, n);
      pos += 30 + n.length + dados.length; tamIndice += 46 + n.length;
    }
    const f = new DataView(new ArrayBuffer(22));
    f.setUint32(0, 0x06054b50, true); f.setUint16(8, arqs.length, true); f.setUint16(10, arqs.length, true);
    f.setUint32(12, tamIndice, true); f.setUint32(16, pos, true);
    return new Blob([...partes, ...indice, f.buffer], { type: 'application/zip' });
  }
  async function pegar(url) {
    for (let i = 0; ; i++) {
      try {
        const r = await fetch(url);
        if (r.redirected) throw Object.assign(new Error('Seu acesso venceu. Entre de novo.'), { fim: true });
        if (!r.ok) throw new Error('O servidor não entregou um dos arquivos.');
        return r;
      } catch (e) { if (e.fim || i >= 2) throw e; await new Promise(s => setTimeout(s, 1000 * (i + 1))); }
    }
  }
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const dados = new FormData(form), q = new URLSearchParams({ de: dados.get('de'), ate: dados.get('ate') });
    bt.disabled = true; bt.textContent = 'Preparando…'; info.className = 'suave'; info.textContent = ''; barra.parentElement.hidden = false; barra.style.width = '0';
    try {
      const lista = await (await pegar(form.dataset.lista + '?' + q)).json(), res = new Array(lista.arquivos.length);
      let prox = 0, feitos = 0;
      const trabalhar = async () => {
        while (prox < res.length) {
          const i = prox++, a = lista.arquivos[i];
          res[i] = { nome: a.nome, dados: new Uint8Array(await (await pegar(a.url)).arrayBuffer()) };
          info.textContent = `${++feitos} de ${res.length} arquivos`; barra.style.width = 100 * feitos / res.length + '%';
        }
      };
      await Promise.all([trabalhar(), trabalhar(), trabalhar()]);
      const link = document.createElement('a'); link.href = URL.createObjectURL(zip(res)); link.download = lista.zip; link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 60000);
      dados.set('n', res.length); await fetch(form.action, { method: 'POST', body: dados, headers: { 'X-Requested-With': 'fetch' } });
      info.textContent = `Backup pronto: ${res.length} arquivos. Guarde ${lista.zip} em um lugar seguro da empresa.`;
    } catch (err) { info.className = 'msg erro'; info.textContent = 'O backup não foi concluído. ' + err.message; }
    bt.disabled = false; bt.textContent = rotulo;
  });
})();
