// Leitor de QR Code / código de barras pela câmera do celular (ou webcam).
// Usa o leitor nativo do navegador (BarcodeDetector, Chrome/Android) e, onde não existe
// (iPhone, Firefox), o zxing-wasm guardado no próprio site (o ZXing antigo fica de reserva).
// abrirLeitor()            -> lê e abre o material no sistema
// abrirLeitor({aoLer: fn}) -> entrega o texto lido para fn (ex.: preencher um campo)
(function () {
  const ZXING = '/static/zxing/zxing.min.js';
  const ZXING_WASM = '/static/zxing-wasm/zxing-reader.js?v=3.1.9';
  let dlg, video, aviso, fluxo = null, parar = null, ocupado = false;

  function montar() {
    if (dlg) return;
    dlg = document.createElement('dialog');
    dlg.className = 'dlg-leitor';
    dlg.innerHTML = `
      <div class="lt-topo"><b>Ler código</b><button type="button" class="lt-fechar" aria-label="Fechar">×</button></div>
      <div class="lt-video"><video playsinline muted autoplay></video><i class="lt-mira"></i></div>
      <p class="lt-aviso" role="status">Aponte para o QR Code ou o código de barras da etiqueta.</p>
      <form class="lt-digitar"><input name="c" inputmode="numeric" placeholder="ou digite o código SAP" aria-label="Código SAP"><button>Abrir</button></form>`;
    document.body.appendChild(dlg);
    video = dlg.querySelector('video');
    aviso = dlg.querySelector('.lt-aviso');
    dlg.querySelector('.lt-fechar').onclick = fechar;
    dlg.addEventListener('close', desligar);
    dlg.addEventListener('click', e => { if (e.target === dlg) fechar(); });
    dlg.querySelector('.lt-digitar').onsubmit = e => {
      e.preventDefault();
      const v = e.target.c.value.trim();
      if (v) lido(v);
    };
  }

  function desligar() {
    if (parar) { try { parar(); } catch (e) {} parar = null; }
    if (fluxo) { fluxo.getTracks().forEach(t => t.stop()); fluxo = null; }
    ocupado = false;
  }
  function fechar() { desligar(); if (dlg.open) dlg.close(); }

  let aoLer = null;
  function lido(texto) {
    if (ocupado) return;
    ocupado = true;
    if (navigator.vibrate) navigator.vibrate(60);
    fechar();
    (aoLer || abrirMaterial)(texto.trim());
  }

  // O que fazer com o texto lido: link do próprio sistema (QR da etiqueta) ou código SAP (barras).
  function abrirMaterial(t) {
    try {
      const u = new URL(t);
      if (u.origin === location.origin || /\/q\//.test(u.pathname)) { location.href = u.pathname + u.search; return; }
    } catch (e) {}
    const so = t.replace(/\s+/g, '');
    if (/^\d{44}$/.test(so)) { alert('Este é o código de uma nota fiscal (chave de acesso), não de um material.'); return; }
    location.href = '/q/' + encodeURIComponent(so);
  }

  async function comNativo() {
    if (!('BarcodeDetector' in window)) return false;
    let formatos = [];
    try { formatos = await BarcodeDetector.getSupportedFormats(); } catch (e) { return false; }
    const quero = ['qr_code', 'code_128', 'ean_13', 'code_39'].filter(f => formatos.includes(f));
    if (!quero.includes('qr_code')) return false;
    const det = new BarcodeDetector({ formats: quero });
    let vivo = true;
    parar = () => { vivo = false; };
    (async function laco() {
      while (vivo) {
        try {
          if (video.readyState >= 2) {
            const r = await det.detect(video);
            if (r.length && r[0].rawValue) { lido(r[0].rawValue); return; }
          }
        } catch (e) {}
        await new Promise(ok => setTimeout(ok, 180));
      }
    })();
    return true;
  }

  function carregarScript(src, pronto) {
    if (pronto()) return Promise.resolve();
    return new Promise((ok, erro) => {
      const s = document.createElement('script');
      s.src = src; s.onload = ok; s.onerror = () => erro(new Error(src));
      document.head.appendChild(s);
    });
  }
  const carregarZxing = () => carregarScript(ZXING, () => window.ZXing);

  // Recorte do quadro: alterna entre a imagem inteira e o centro ampliado (etiqueta pequena ou de longe).
  function quadro(tela, ctx, vez) {
    const vw = video.videoWidth, vh = video.videoHeight;
    if (video.readyState < 2 || !vw || !vh) return false;
    const centro = vez % 2 === 1;
    const sw = centro ? vw * 0.55 : vw, sh = centro ? vh * 0.55 : vh;
    const esc = Math.min(1, 1280 / Math.max(sw, sh)) * (centro ? 1.6 : 1);
    tela.width = Math.round(sw * esc); tela.height = Math.round(sh * esc);
    ctx.drawImage(video, (vw - sw) / 2, (vh - sh) / 2, sw, sh, 0, 0, tela.width, tela.height);
    return true;
  }

  // zxing-wasm (zxing-cpp): lê bem QR e código de barras mesmo com fundo escuro, reflexo ou pouco foco.
  async function comWasm() {
    await carregarScript(ZXING_WASM, () => window.ZXingWASM);
    const Z = window.ZXingWASM;
    Z.prepareZXingModule({ overrides: { locateFile: (arq, pre) => arq.endsWith('.wasm') ? '/static/zxing-wasm/' + arq + '?v=3.1.9' : pre + arq } });
    const opcoes = { tryHarder: true, formats: ['QRCode', 'Code128', 'EAN13', 'Code39'], maxNumberOfSymbols: 1 };
    const tela = document.createElement('canvas');
    const ctx = tela.getContext('2d', { willReadFrequently: true });
    await Z.readBarcodes(new ImageData(8, 8), opcoes);        // carrega o .wasm antes do laço (erro aqui = usa o ZXing antigo)
    let vivo = true, vez = 0;
    parar = () => { vivo = false; };
    (async function laco() {
      while (vivo) {
        if (quadro(tela, ctx, vez++)) {
          try {
            const r = await Z.readBarcodes(ctx.getImageData(0, 0, tela.width, tela.height), opcoes);
            const ok = r.find(x => x.isValid && x.text);
            if (ok && vivo) { lido(ok.text); return; }
          } catch (e) {}
        }
        await new Promise(ok => setTimeout(ok, 100));
      }
    })();
  }

  // ZXing (iPhone, Firefox...): pega o quadro da câmera num canvas e decodifica, alternando
  // entre o quadro inteiro e o centro ampliado (etiqueta pequena ou de longe).
  async function comZxing() {
    await carregarZxing();
    const Z = window.ZXing;
    const dicas = new Map();
    dicas.set(Z.DecodeHintType.POSSIBLE_FORMATS, [Z.BarcodeFormat.QR_CODE, Z.BarcodeFormat.CODE_128, Z.BarcodeFormat.EAN_13, Z.BarcodeFormat.CODE_39]);
    dicas.set(Z.DecodeHintType.TRY_HARDER, true);
    const leitor = new Z.MultiFormatReader();
    leitor.setHints(dicas);
    const tela = document.createElement('canvas');
    const ctx = tela.getContext('2d', { willReadFrequently: true });
    let vivo = true, vez = 0;
    parar = () => { vivo = false; };
    (async function laco() {
      while (vivo) {
        if (quadro(tela, ctx, vez++)) {
          try {
            const bmp = new Z.BinaryBitmap(new Z.HybridBinarizer(new Z.HTMLCanvasElementLuminanceSource(tela)));
            const r = leitor.decodeWithState(bmp);
            if (r && r.getText()) { lido(r.getText()); return; }
          } catch (e) {}
          leitor.reset();
        }
        await new Promise(ok => setTimeout(ok, 120));
      }
    })();
  }

  window.abrirLeitor = async function (opcoes) {
    montar();
    aoLer = (opcoes && opcoes.aoLer) || null;
    ocupado = false;
    dlg.querySelector('.lt-digitar').c.value = '';
    aviso.textContent = 'Abrindo a câmera…';
    if (!dlg.open) dlg.showModal();
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      aviso.textContent = 'Este navegador não libera a câmera. Digite o código abaixo.';
      return;
    }
    try {
      fluxo = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false });
      video.srcObject = fluxo;
      await video.play().catch(() => {});
      aviso.textContent = 'Aponte para o QR Code ou o código de barras da etiqueta.';
      if (!(await comNativo())) {
        try { await comWasm(); } catch (e) { if (fluxo) await comZxing(); }
      }
    } catch (e) {
      desligar();
      aviso.textContent = (e && e.name === 'NotAllowedError')
        ? 'Sem permissão para usar a câmera. Libere a câmera para este site nas configurações do navegador, ou digite o código.'
        : 'Não foi possível abrir a câmera. Digite o código abaixo.';
    }
  };
})();
