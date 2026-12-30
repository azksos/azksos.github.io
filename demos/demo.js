/* Camada de demonstração: sem servidor, sem login, dados fictícios. */
(() => {
  try { localStorage.getItem('x'); } catch (e) {
    const m = {}; try { Object.defineProperty(window, 'localStorage', { value: { getItem: k => m[k] ?? null, setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; } } }); } catch (_) {}
  }
  let t;
  const aviso = txt => {
    let d = document.getElementById('demo-aviso');
    if (!d) { d = document.createElement('div'); d.id = 'demo-aviso'; d.setAttribute('role', 'status'); d.style.cssText = 'position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:99999;background:#14101f;color:#fff;padding:12px 18px;border-radius:10px;font:500 14px/1.4 system-ui,sans-serif;max-width:min(92vw,460px);box-shadow:0 8px 30px rgba(0,0,0,.3)'; document.body.append(d); }
    d.textContent = txt; d.hidden = false; clearTimeout(t); t = setTimeout(() => { d.hidden = true; }, 3200);
  };
  window.demoAviso = aviso;
  const filtrar = q => {
    const ps = q.toLowerCase().split(/\s+/).filter(Boolean); let n = 0;
    document.querySelectorAll('main table tr').forEach(r => { if (!r.querySelector('td')) return; const ok = ps.every(p => r.textContent.toLowerCase().includes(p)); r.style.display = ok ? '' : 'none'; if (ok) n++; });
    aviso(q ? `${n} linha(s) com “${q}” nesta tela.` : 'Filtro limpo.');
  };
  const envio = f => {
    if (f.id === 'form-assin') return aviso('Assinatura registrada! (demonstração: nada foi enviado)');
    const c = f.querySelector('input[type=search],input[name=q],input[name=busca]');
    if ((f.getAttribute('method') || 'get').toLowerCase() === 'get' && c) return filtrar(c.value.trim());
    aviso('Demonstração: esta ação funciona no sistema real, aqui nada é gravado.');
  };
  /* no stockcheck quem responde é o api-demo.js */
  const real = window.fetch;
  if (!/stockcheck/.test(location.pathname)) window.fetch = (u, o) => /^(\/|https?:)/.test(String(u)) ? Promise.reject(new Error('demo')) : real(u, o);
  addEventListener('load', () => { if (window.abrirLeitor) window.abrirLeitor = () => aviso('No sistema real, aqui abre a câmera para ler o QR Code do material.'); });
  document.addEventListener('submit', e => { if (e.target.id === 'checkForm' || e.target.method === 'dialog' || e.target.getAttribute('method') === 'dialog') return; e.preventDefault(); e.stopImmediatePropagation(); envio(e.target); }, true);
  HTMLFormElement.prototype.submit = function () { envio(this); };
  document.addEventListener('click', e => { const a = e.target.closest('a[data-demo]'); if (a) { e.preventDefault(); aviso('Demonstração: arquivos e telas de configuração ficam só no sistema real.'); } }, true);
})();
