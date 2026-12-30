/* Troca o servidor Python por dados fictícios em memória. Recarregar a página volta ao início. */
(() => {
  const itens = [{"id":1,"center":"1401","sku":"900000000000","description":"PARAFUSO SEXTAVADO M8 X 40MM INOX","warehouse":"0001","unit":"MT","batch":"L350","position":"TENDA 02","quantity":71,"quality":0,"blocked":0},
{"id":2,"center":"3301","sku":"900000000000","description":"PARAFUSO SEXTAVADO M8 X 40MM INOX","warehouse":"0003","unit":"UN","batch":"L704","position":"PRATELEIRA B3","quantity":16,"quality":0,"blocked":0},
{"id":3,"center":"1401","sku":"900000000000","description":"PARAFUSO SEXTAVADO M8 X 40MM INOX","warehouse":"0001","unit":"UN","batch":"L674","position":"TENDA 02","quantity":366,"quality":0,"blocked":0},
{"id":4,"center":"2101","sku":"900000000037","description":"ROLAMENTO ESFERA 6205 2RS","warehouse":"0001","unit":"PC","batch":"L703","position":"PRATELEIRA A1","quantity":414,"quality":0,"blocked":0},
{"id":5,"center":"3301","sku":"900000000037","description":"ROLAMENTO ESFERA 6205 2RS","warehouse":"0002","unit":"MT","batch":"L384","position":"TENDA 02","quantity":110,"quality":0,"blocked":0},
{"id":6,"center":"1401","sku":"900000000037","description":"ROLAMENTO ESFERA 6205 2RS","warehouse":"0002","unit":"UN","batch":"L467","position":"PRATELEIRA A1","quantity":309,"quality":0,"blocked":0},
{"id":7,"center":"2101","sku":"900000000074","description":"CORREIA DENTADA HTD 8M 1200MM","warehouse":"0003","unit":"UN","batch":"L487","position":"PATIO 01","quantity":282,"quality":0,"blocked":0},
{"id":8,"center":"3301","sku":"900000000074","description":"CORREIA DENTADA HTD 8M 1200MM","warehouse":"0002","unit":"KG","batch":"L821","position":"PATIO 01","quantity":23,"quality":0,"blocked":0},
{"id":9,"center":"2101","sku":"900000000074","description":"CORREIA DENTADA HTD 8M 1200MM","warehouse":"0001","unit":"KG","batch":"L987","position":"PATIO 01","quantity":194,"quality":0,"blocked":0},
{"id":10,"center":"2101","sku":"900000000111","description":"SENSOR INDUTIVO M18 PNP NA","warehouse":"0001","unit":"MT","batch":"L463","position":"TENDA 02","quantity":343,"quality":0,"blocked":0},
{"id":11,"center":"3301","sku":"900000000111","description":"SENSOR INDUTIVO M18 PNP NA","warehouse":"0003","unit":"UN","batch":"L723","position":"TENDA 02","quantity":273,"quality":0,"blocked":0},
{"id":12,"center":"1401","sku":"900000000111","description":"SENSOR INDUTIVO M18 PNP NA","warehouse":"0002","unit":"PC","batch":"L376","position":"GALPAO 05","quantity":112,"quality":0,"blocked":0},
{"id":13,"center":"1401","sku":"900000000148","description":"MANGUEIRA HIDRAULICA 1/2 POL 2 VIAS","warehouse":"0001","unit":"MT","batch":"L510","position":"PRATELEIRA A1","quantity":33,"quality":0,"blocked":0},
{"id":14,"center":"2101","sku":"900000000185","description":"FILTRO DE OLEO MOTOR DIESEL PADRAO","warehouse":"0001","unit":"PC","batch":"L505","position":"PRATELEIRA B3","quantity":73,"quality":0,"blocked":0},
{"id":15,"center":"1401","sku":"900000000185","description":"FILTRO DE OLEO MOTOR DIESEL PADRAO","warehouse":"0003","unit":"MT","batch":"L864","position":"GALPAO 05","quantity":219,"quality":0,"blocked":0},
{"id":16,"center":"2101","sku":"900000000185","description":"FILTRO DE OLEO MOTOR DIESEL PADRAO","warehouse":"0001","unit":"KG","batch":"L621","position":"PRATELEIRA B3","quantity":46,"quality":0,"blocked":0},
{"id":17,"center":"3301","sku":"900000000222","description":"DISJUNTOR TRIPOLAR 32A CURVA C","warehouse":"0001","unit":"PC","batch":"L710","position":"PATIO 01","quantity":197,"quality":0,"blocked":0},
{"id":18,"center":"3301","sku":"900000000259","description":"CHAPA ACO CARBONO 3MM 1000X2000MM","warehouse":"0002","unit":"UN","batch":"L796","position":"PATIO 01","quantity":349,"quality":0,"blocked":0},
{"id":19,"center":"3301","sku":"900000000259","description":"CHAPA ACO CARBONO 3MM 1000X2000MM","warehouse":"0002","unit":"UN","batch":"L400","position":"PRATELEIRA B3","quantity":80,"quality":0,"blocked":0},
{"id":20,"center":"3301","sku":"900000000296","description":"VALVULA SOLENOIDE 24V 1/4 POL","warehouse":"0002","unit":"KG","batch":"L619","position":"PATIO 01","quantity":445,"quality":0,"blocked":0},
{"id":21,"center":"3301","sku":"900000000296","description":"VALVULA SOLENOIDE 24V 1/4 POL","warehouse":"0003","unit":"KG","batch":"L256","position":"PRATELEIRA A1","quantity":390,"quality":0,"blocked":0},
{"id":22,"center":"3301","sku":"900000000296","description":"VALVULA SOLENOIDE 24V 1/4 POL","warehouse":"0001","unit":"MT","batch":"L600","position":"PATIO 01","quantity":57,"quality":0,"blocked":0},
{"id":23,"center":"1401","sku":"900000000333","description":"LAMPADA LED TUBULAR T8 18W","warehouse":"0001","unit":"UN","batch":"L187","position":"PRATELEIRA B3","quantity":417,"quality":0,"blocked":0},
{"id":24,"center":"1401","sku":"900000000370","description":"LUVA DE PROTECAO NITRILICA G","warehouse":"0003","unit":"PC","batch":"L662","position":"TENDA 02","quantity":135,"quality":0,"blocked":0},
{"id":25,"center":"1401","sku":"900000000407","description":"TINTA ESMALTE SINTETICO AZUL 18L","warehouse":"0003","unit":"KG","batch":"L830","position":"PRATELEIRA A1","quantity":204,"quality":0,"blocked":0},
{"id":26,"center":"2101","sku":"900000000407","description":"TINTA ESMALTE SINTETICO AZUL 18L","warehouse":"0002","unit":"PC","batch":"L223","position":"TENDA 02","quantity":115,"quality":0,"blocked":0},
{"id":27,"center":"3301","sku":"900000000444","description":"CABO ELETRICO FLEXIVEL 4MM PRETO","warehouse":"0003","unit":"KG","batch":"L702","position":"TENDA 02","quantity":3,"quality":0,"blocked":0},
{"id":28,"center":"1401","sku":"900000000481","description":"REDUTOR DE VELOCIDADE 1:20 CV1","warehouse":"0001","unit":"UN","batch":"L132","position":"PRATELEIRA A1","quantity":36,"quality":0,"blocked":0},
{"id":29,"center":"2101","sku":"900000000481","description":"REDUTOR DE VELOCIDADE 1:20 CV1","warehouse":"0003","unit":"PC","batch":"L319","position":"GALPAO 05","quantity":67,"quality":0,"blocked":0},
{"id":30,"center":"3301","sku":"900000000481","description":"REDUTOR DE VELOCIDADE 1:20 CV1","warehouse":"0002","unit":"KG","batch":"L903","position":"PRATELEIRA B3","quantity":413,"quality":0,"blocked":0},
{"id":31,"center":"1401","sku":"900000000518","description":"JUNTA DE VEDACAO VITON 50MM","warehouse":"0003","unit":"PC","batch":"L462","position":"PRATELEIRA B3","quantity":210,"quality":0,"blocked":0}];
  const campos = ['center', 'warehouse', 'batch', 'position', 'quantity'];
  const hora = h => new Date(Date.now() - h * 36e5).toISOString();
  const hist = [];
  const add = (x, depois, user, h, corrigido) => {
    const antes = Object.fromEntries(campos.map(c => [c, x[c]])), novo = { ...antes, ...depois };
    const dif = campos.filter(c => String(novo[c]) !== String(antes[c]));
    Object.assign(x, novo);
    hist.unshift({ id: String(hist.length), sku: x.sku, description: x.description, user, checkedAt: hora(h), differences: dif, hasDivergence: dif.length > 0, divergenceResolved: !!corrigido });
    return dif;
  };
  add(itens[2], { quantity: itens[2].quantity - 6 }, 'camila.rocha', 52, true);
  add(itens[5], {}, 'camila.rocha', 51);
  add(itens[8], { position: 'PRATELEIRA C2' }, 'otavio.lima', 28);
  add(itens[11], {}, 'otavio.lima', 27);
  add(itens[14], { quantity: itens[14].quantity + 3 }, 'helena.duarte', 4);
  add(itens[17], {}, 'helena.duarte', 3);
  const ok = (d, s = 200) => new Response(JSON.stringify(d), { status: s, headers: { 'Content-Type': 'application/json' } });
  const unicos = c => [...new Set(itens.map(i => i[c]))].sort();
  window.fetch = async (url, o = {}) => {
    const u = new URL(url, 'https://demo.exemplo'), p = u.searchParams, r = u.pathname;
    if (r === '/api/csrf-token') return ok({ csrfToken: 'demo' });
    if (r === '/api/session') return ok({ user: { id: 1, username: 'helena.duarte', role: 'operador' } });
    if (r === '/api/status') return ok({ items: itens.length, uniqueSkus: unicos('sku').length, checks: hist.length, divergences: hist.filter(h => h.hasDivergence && !h.divergenceResolved).length, importInfo: { fileName: 'PLANILHA-EXEMPLO.xlsx', importedAt: hora(55), newRows: itens.length, updatedRows: 0, resolvedDivergences: 0 } });
    if (r === '/api/filters') return ok({ centers: unicos('center'), warehouses: unicos('warehouse') });
    if (r === '/api/items') {
      const q = (p.get('q') || '').toLowerCase(), c = p.get('center'), w = p.get('warehouse');
      return ok(itens.filter(i => (!q || [i.sku, i.position, i.batch, i.description].some(v => String(v).toLowerCase().includes(q))) && (!c || i.center === c) && (!w || i.warehouse === w)).slice(0, 100));
    }
    if (r === '/api/history') return ok(hist);
    if (r === '/api/check') {
      const b = JSON.parse(o.body), x = itens.find(i => i.id === b.id);
      const dif = add(x, { center: b.center.trim(), warehouse: b.warehouse.trim().padStart(4, '0'), batch: b.batch.trim(), position: b.position.trim(), quantity: Number(b.quantity) }, 'helena.duarte', 0);
      return ok({ message: dif.length ? 'Divergência registrada e base atualizada.' : 'Material conferido sem divergência.' });
    }
    if (r === '/api/import') return ok({ error: 'Na demonstração a planilha de exemplo já está carregada. A importação funciona no sistema real.' }, 400);
    return ok({ error: 'Indisponível na demonstração.' }, 404);
  };
})();
