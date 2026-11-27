let vistaActiva = 'patronaje';
let modoExperiencia = 'profesional';
let herramientaActiva = 'cursor';
let tabInferiorActiva = 'calce';
let catalogoTallas = {};
let catalogoTejidos = {};
let guiaAprendizaje = {};
let ultimoResultado = null;
let nestCustomState = null;
let zoomFactor = 1.0;

let elementosDibujo = [];
let textosCustom = {};
let nodosOffset = {};
let bezierTangents = {};
let historialCambios = [];
let indiceHistorial = -1;
let piezaSeleccionadaId = 'talle_del';
let ultimaPropuestaIA = null;

// --- NAVEGACIÓN PRINCIPAL ---
function cambiarVistaPrincipal(vista, btnEl) {
  vistaActiva = vista;
  document.querySelectorAll('.menu-item').forEach(b => b.classList.remove('active'));
  if (btnEl) btnEl.classList.add('active');

  const esLienzoCAD = ['patronaje', 'diseno', 'transformaciones', 'escalado'].includes(vista);
  document.getElementById('cadMainLayout').style.display = esLienzoCAD ? 'flex' : 'none';
  document.getElementById('aiStudioView').style.display = (vista === 'ai_studio') ? 'block' : 'none';
  document.getElementById('studio3DView').style.display = (vista === 'simulacion_3d') ? 'block' : 'none';
  document.getElementById('produccionView').style.display = (vista === 'produccion') ? 'block' : 'none';

  const cardTrans = document.getElementById('card_transformaciones_avanzadas');
  const titleSide = document.getElementById('sidebarMainTitle');
  if (vista === 'transformaciones') {
    cardTrans.style.display = 'block';
    titleSide.innerText = 'TRANSFORMACIONES CAD';
  } else {
    cardTrans.style.display = 'none';
    titleSide.innerText = 'HERRAMIENTAS DE PATRONAJE';
  }

  if (esLienzoCAD && ultimoResultado) {
    if (vista === 'escalado') dibujarEscaladoIndustrial(ultimoResultado);
    else if (vista === 'diseno') dibujarGeometralTecnico(ultimoResultado);
    else dibujarPatronParametrico(ultimoResultado);
  } else if (vista === 'simulacion_3d' && ultimoResultado) {
    renderizarSimulacion3D(ultimoResultado);
  } else if (vista === 'produccion' && ultimoResultado) {
    renderizarProduccionYComercio(ultimoResultado);
  }
}

function setModoExperiencia(modo) {
  modoExperiencia = modo;
  document.getElementById('btnModoPrin').classList.toggle('active', modo === 'principiante');
  document.getElementById('btnModoProf').classList.toggle('active', modo === 'profesional');
  document.getElementById('beginnerBanner').style.display = (modo === 'principiante') ? 'flex' : 'none';
  actualizarGuiaPrincipiante();
}

function actualizarGuiaPrincipiante() {
  const sub = document.getElementById('ind_subtipo').value;
  const g = guiaAprendizaje[sub] || guiaAprendizaje['corpino'];
  if (!g) return;
  document.getElementById('beginnerText').innerHTML =
    `<strong>🎓 Asistente Guiado (${g.titulo}):</strong> ${g.para_que} <em>Consejo:</em> ${g.solucion}`;
}

function toggleLeftSidebar() {
  document.getElementById('leftSidebar').classList.toggle('collapsed');
}

function toggleAccordion(headEl) {
  const card = headEl.parentElement;
  card.classList.toggle('closed');
  const arrow = headEl.querySelector('span:last-child');
  if (arrow) arrow.innerText = card.classList.contains('closed') ? '▸' : '▾';
}

function filtrarHerramientas(query) {
  const q = query.toLowerCase().trim();
  document.querySelectorAll('#leftSidebar .accordion-card').forEach(card => {
    const txt = card.innerText.toLowerCase();
    card.style.display = (!q || txt.includes(q)) ? 'block' : 'none';
  });
}

function cambiarTabInferior(tab, btnEl) {
  tabInferiorActiva = tab;
  document.querySelectorAll('.btab').forEach(b => b.classList.remove('active'));
  if (btnEl) btnEl.classList.add('active');
  renderizarPanelInferior();
}

function seleccionarHerramienta(tool) {
  herramientaActiva = tool;
  document.querySelectorAll('.sub-toolbar .tool-btn[data-tool]').forEach(b => b.classList.remove('active'));
  const el = document.querySelector(`.sub-toolbar .tool-btn[data-tool="${tool}"]`);
  if (el) el.classList.add('active');
  document.getElementById('statusLeft').innerText = `Herramienta activa: ${tool.toUpperCase()} • Autoguardado activo`;
}

function ajustarZoom(factor) {
  zoomFactor = Math.max(0.4, Math.min(2.5, zoomFactor * factor));
  if (ultimoResultado) dibujarPatronParametrico(ultimoResultado);
}

function resetearNodos() {
  nodosOffset = {};
  bezierTangents = {};
  actualizarTrazo(true);
}

// --- HERRAMIENTAS DE TRANSFORMACIÓN AVANZADA ---
function aplicarTransformacionAvanzada() {
  const traslado = document.getElementById('trans_traslado_pinza').value;
  const vuelo = parseFloat(document.getElementById('trans_apertura_vuelo').value || 0);
  const sisa = parseFloat(document.getElementById('trans_bajar_sisa').value || 0);
  const cruce = parseFloat(document.getElementById('trans_cruce_botones').value || 0);

  document.getElementById('v_trans_vuelo').innerText = vuelo + ' cm';
  document.getElementById('v_trans_sisa').innerText = sisa + ' cm';
  document.getElementById('v_trans_cruce').innerText = cruce + ' cm';

  if (vuelo > 0) {
    nodosOffset['D_bajo_costado'] = [vuelo * 0.5, 0];
    nodosOffset['E_bajo_costado'] = [vuelo * 0.5, 0];
  } else {
    delete nodosOffset['D_bajo_costado'];
    delete nodosOffset['E_bajo_costado'];
  }

  if (sisa > 0) {
    nodosOffset['D_sisa'] = [sisa * 0.3, sisa];
    nodosOffset['E_sisa'] = [sisa * 0.3, sisa];
  } else {
    delete nodosOffset['D_sisa'];
    delete nodosOffset['E_sisa'];
  }

  if (traslado !== 'busto_base') {
    document.getElementById('corte_talle').value = (traslado === 'hombro' || traslado === 'sisa') ? 'princesa' : 'con_pinzas';
  }
  actualizarTrazo(true);
}

function resetearTransformacionesAvanzadas() {
  document.getElementById('trans_traslado_pinza').value = 'busto_base';
  document.getElementById('trans_apertura_vuelo').value = 0;
  document.getElementById('trans_bajar_sisa').value = 0;
  document.getElementById('trans_cruce_botones').value = 0;
  nodosOffset = {};
  bezierTangents = {};
  aplicarTransformacionAvanzada();
}

// --- INICIALIZACIÓN Y CATÁLOGOS ---
async function iniciarApp() {
  const res = await fetch('/api/catalogo_base');
  const data = await res.json();
  catalogoTallas = data.tallas || {};
  catalogoTejidos = data.tejidos || {};
  guiaAprendizaje = data.guia_aprendizaje || {};

  configurarReglaCalibracionAI();

  const saved = localStorage.getItem('vektortex_v13_autosave');
  if (saved) {
    try {
      const parsed = JSON.parse(saved);
      restaurarEstadoDesdeObjeto(parsed, false);
      return;
    } catch (e) {}
  }
  cambiarLinea();
}

function aplicarPresetTejido() {
  const id = document.getElementById('tipo_tejido').value;
  const info = catalogoTejidos[id];
  if (info) {
    document.getElementById('stretch_h').value = info.stretch_h;
    document.getElementById('stretch_v').value = info.stretch_v;
  }
  actualizarTrazo();
}

function cambiarLinea() {
  const linea = document.getElementById('linea').value;
  const sel = document.getElementById('selectTalla');
  const tallas = Object.keys(catalogoTallas[linea] || {});
  const def = linea === 'infantil' ? '8A' : (linea === 'juvenil' ? '14A' : 'M');
  sel.innerHTML = tallas.map(t => `<option value="${t}" ${t === def ? 'selected' : ''}>${t}</option>`).join('');
  actualizarVisibilidadModulos();
  cargarTalla();
}

function cambiarSubtipo() {
  actualizarVisibilidadModulos();
  actualizarGuiaPrincipiante();
  nestCustomState = null;
  actualizarTrazo();
}

function actualizarVisibilidadModulos() {
  const sub = document.getElementById('ind_subtipo').value;
  const linea = document.getElementById('linea').value;
  const conjInf = document.getElementById('conjunto_inferior').value;

  document.getElementById('row_conjunto_inf').style.display = (sub === 'conjunto') ? 'flex' : 'none';
  document.getElementById('card_torso').style.display = (sub === 'corpino' || sub === 'conjunto') ? 'block' : 'none';
  document.getElementById('card_inferior').style.display = (sub !== 'corpino') ? 'block' : 'none';
  document.getElementById('bloque_pantalon').style.display = (sub === 'pantalon' || (sub === 'conjunto' && conjInf === 'pantalon')) ? 'block' : 'none';
  document.getElementById('bloque_falda').style.display = (sub === 'falda' || (sub === 'conjunto' && conjInf === 'falda')) ? 'block' : 'none';

  document.querySelectorAll('.opt-mujer').forEach(opt => { opt.disabled = (linea !== 'dama'); });
}

function cargarTalla() {
  const linea = document.getElementById('linea').value;
  const t = document.getElementById('selectTalla').value;
  const m = (catalogoTallas[linea] || {})[t];
  if (!m) return;
  for (let k in m) {
    if (document.getElementById(k)) document.getElementById(k).value = m[k];
  }
  nodosOffset = {};
  bezierTangents = {};
  actualizarTrazo();
}

// --- PAYLOAD Y TRAZADO ---
function obtenerPayload() {
  document.getElementById('v_stretch_h').innerText = document.getElementById('stretch_h').value + '%';
  document.getElementById('v_stretch_v').innerText = document.getElementById('stretch_v').value + '%';

  const rangos = [
    ['holgura_pecho', 'v_hpecho'], ['holgura_cintura', 'v_holg'],
    ['bajar_escote', 'v_bajar'], ['abrir_escote', 'v_abrir'],
    ['ajuste_largo', 'v_largo'], ['holgura_cadera', 'v_hcad'],
    ['vuelo_falda', 'v_vfalda'], ['ajuste_largo_inf', 'v_linf']
  ];
  rangos.forEach(([id, bid]) => {
    if (document.getElementById(id) && document.getElementById(bid)) {
      document.getElementById(bid).innerText = document.getElementById(id).value + ' cm';
    }
  });

  return {
    subtipo: document.getElementById('ind_subtipo').value,
    linea: document.getElementById('linea').value,
    nodos_offset: nodosOffset,
    elementos_dibujo: elementosDibujo,
    textos_custom: textosCustom,
    tallas_escalado: ['XS', 'S', 'M', 'L', 'XL'],
    medidas: {
      busto: document.getElementById('busto').value,
      cintura: document.getElementById('cintura').value,
      cadera: document.getElementById('cadera').value,
      talle_del: document.getElementById('talle_del').value,
      talle_esp: document.getElementById('talle_esp').value,
      ancho_espalda: document.getElementById('ancho_espalda').value,
      altura_busto: document.getElementById('altura_busto').value,
      separacion_busto: document.getElementById('separacion_busto').value,
      largo_manga: document.getElementById('largo_manga').value,
      contorno_brazo: document.getElementById('contorno_brazo').value,
      puno_base: document.getElementById('puno_base').value,
      largo_falda: document.getElementById('largo_falda').value,
      largo_pantalon: document.getElementById('largo_pantalon').value,
      tiro: document.getElementById('tiro').value
    },
    transformaciones: {
      tipo_tejido: document.getElementById('tipo_tejido').value,
      stretch_h: document.getElementById('stretch_h').value,
      stretch_v: document.getElementById('stretch_v').value,
      modo_tela: document.getElementById('modo_tela').value,
      conjunto_inferior: document.getElementById('conjunto_inferior').value,
      corte_talle: document.getElementById('corte_talle').value,
      tipo_escote: document.getElementById('tipo_escote').value,
      tipo_bajo: document.getElementById('tipo_bajo').value,
      asimetrico: document.getElementById('check_asimetrico').checked,
      tipo_manga: document.getElementById('tipo_manga').value,
      tipo_cuello: document.getElementById('tipo_cuello').value,
      tipo_puno: document.getElementById('tipo_puno').value,
      bolsillo_superior: document.getElementById('bolsillo_superior').value,
      holgura_pecho: document.getElementById('holgura_pecho').value,
      holgura_cintura: document.getElementById('holgura_cintura').value,
      bajar_escote: document.getElementById('bajar_escote').value,
      abrir_escote: document.getElementById('abrir_escote').value,
      ajuste_largo: document.getElementById('ajuste_largo').value,
      corte_pantalon: document.getElementById('corte_pantalon').value,
      tipo_tiro: document.getElementById('tipo_tiro').value,
      corte_falda: document.getElementById('corte_falda').value,
      tipo_pretina: document.getElementById('tipo_pretina').value,
      bolsillo_inferior: document.getElementById('bolsillo_inferior').value,
      holgura_cadera: document.getElementById('holgura_cadera').value,
      vuelo_falda: document.getElementById('vuelo_falda').value,
      ajuste_largo_inf: document.getElementById('ajuste_largo_inf').value,
      margen_costura: document.getElementById('margen_costura').value,
      ancho_tela: document.getElementById('ancho_tela').value
    },
    costos: {
      precio_tela_m2: document.getElementById('cost_tela_m2') ? document.getElementById('cost_tela_m2').value : 7.5,
      minutos_confeccion: document.getElementById('cost_minutos') ? document.getElementById('cost_minutos').value : 32,
      margen_pct: document.getElementById('cost_margen') ? document.getElementById('cost_margen').value : 45
    }
  };
}

async function actualizarTrazo(registrarEnHistorial = true) {
  const payload = obtenerPayload();
  const res = await fetch('/api/trazar', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  ultimoResultado = data;

  if (registrarEnHistorial) {
    const snap = JSON.stringify({ payload, elementosDibujo, textosCustom, nodosOffset, bezierTangents });
    if (historialCambios[indiceHistorial] !== snap) {
      historialCambios = historialCambios.slice(0, indiceHistorial + 1);
      historialCambios.push(snap);
      if (historialCambios.length > 25) historialCambios.shift();
      indiceHistorial = historialCambios.length - 1;
    }
    localStorage.setItem('vektortex_v13_autosave', snap);
  }

  if (vistaActiva === 'escalado') dibujarEscaladoIndustrial(data);
  else if (vistaActiva === 'diseno') dibujarGeometralTecnico(data);
  else dibujarPatronParametrico(data);

  renderizarInspectorDerecho();
  renderizarPanelInferior();
  if (vistaActiva === 'produccion') renderizarProduccionYComercio(data);
  if (vistaActiva === 'simulacion_3d') renderizarSimulacion3D(data);
}

function deshacerCambio() {
  if (indiceHistorial > 0) {
    indiceHistorial--;
    restaurarEstadoDesdeObjeto(JSON.parse(historialCambios[indiceHistorial]), false);
  }
}

function rehacerCambio() {
  if (indiceHistorial < historialCambios.length - 1) {
    indiceHistorial++;
    restaurarEstadoDesdeObjeto(JSON.parse(historialCambios[indiceHistorial]), false);
  }
}

function restaurarEstadoDesdeObjeto(obj, registrar) {
  const p = obj.payload;
  document.getElementById('linea').value = p.linea;
  document.getElementById('ind_subtipo').value = p.subtipo;
  for (let k in p.medidas) { if (document.getElementById(k)) document.getElementById(k).value = p.medidas[k]; }
  for (let k in p.transformaciones) {
    const el = document.getElementById(k);
    if (el) {
      if (el.type === 'checkbox') el.checked = Boolean(p.transformaciones[k]);
      else el.value = p.transformaciones[k];
    }
  }
  elementosDibujo = obj.elementosDibujo || [];
  textosCustom = obj.textosCustom || {};
  nodosOffset = obj.nodosOffset || {};
  bezierTangents = obj.bezierTangents || {};
  actualizarVisibilidadModulos();
  actualizarTrazo(registrar);
}

// --- CONSTRUCCIÓN DE RUTA BÉZIER SUAVE ---
function construirPathBezier(pts, esc, pid) {
  if (!pts.length) return '';
  let d = `M ${pts[0][0]*esc} ${pts[0][1]*esc}`;
  for (let i = 0; i < pts.length; i++) {
    const p1 = pts[i];
    const p2 = pts[(i + 1) % pts.length];
    const tKey = `${pid}_seg_${i}`;
    const tang = bezierTangents[tKey];
    if (tang) {
      d += ` Q ${tang[0]*esc} ${tang[1]*esc}, ${p2[0]*esc} ${p2[1]*esc}`;
    } else {
      d += ` L ${p2[0]*esc} ${p2[1]*esc}`;
    }
  }
  return d + ' Z';
}

// --- RENDERIZADO LIENZO 2D CON NODOS Y TIRADORES BÉZIER ---
function dibujarPatronParametrico(data) {
  if (!data) return;
  const svg = document.getElementById('lienzo');
  const piezas = data.piezas || [];
  const colorTela = (data.tejido && data.tejido.color_base) ? data.tejido.color_base : '#ffffff';
  if (!piezas.length) return;

  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  piezas.forEach(p => {
    p.contorno.forEach(([x, y]) => {
      if (x < minX) minX = x; if (y < minY) minY = y;
      if (x > maxX) maxX = x; if (y > maxY) maxY = y;
    });
  });

  const esc = 6.5;
  const pad = 42;
  const baseW = Math.max(580, ((maxX - minX) * esc) + pad * 2.4);
  const baseH = Math.max(410, ((maxY - minY) * esc) + pad * 2);
  const vbW = baseW * zoomFactor;
  const vbH = baseH * zoomFactor;
  const vbX = (minX * esc) - pad - (vbW - baseW) * 0.5;
  const vbY = (minY * esc) - pad - (vbH - baseH) * 0.5;
  svg.setAttribute('viewBox', `${vbX} ${vbY} ${vbW} ${vbH}`);

  let html = `
    <defs>
      <pattern id="grid10" width="${10*esc}" height="${10*esc}" patternUnits="userSpaceOnUse">
        <path d="M ${10*esc} 0 L 0 0 0 ${10*esc}" fill="none" stroke="#e2e8f0" stroke-width="0.9"/>
      </pattern>
      <filter id="sombraPapel" x="-10%" y="-10%" width="125%" height="125%">
        <feDropShadow dx="2" dy="3" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.10"/>
      </filter>
    </defs>
    <rect x="${vbX}" y="${vbY}" width="${vbW}" height="${vbH}" fill="url(#grid10)" />
  `;

  piezas.forEach((p, idxP) => {
    const pid = p.id_pieza || p.nombre;
    const isSelected = (pid === piezaSeleccionadaId);
    const cx = p.contorno.reduce((acc, v) => acc + v[0], 0) / p.contorno.length;
    const cy = p.contorno.reduce((acc, v) => acc + v[1], 0) / p.contorno.length;
    const pathD = construirPathBezier(p.contorno, esc, pid);

    html += `<path onclick="seleccionarPieza('${pid}')" d="${pathD}" fill="${colorTela}" filter="url(#sombraPapel)" style="cursor:pointer;" />`;

    if (p.ejes) {
      p.ejes.forEach(eje => {
        html += `<line x1="${eje.p1[0]*esc}" y1="${eje.p1[1]*esc}" x2="${eje.p2[0]*esc}" y2="${eje.p2[1]*esc}" stroke="#0284c7" stroke-width="0.9" stroke-dasharray="3,2" />`;
        html += `<text x="${eje.p2[0]*esc + 4}" y="${eje.p2[1]*esc + 2}" font-size="6.8" fill="#0369a1" font-weight="600">${eje.lbl}</text>`;
      });
    }

    if (p.margen_cm > 0) {
      const factor = 1 + (p.margen_cm / Math.max(15, p.w));
      const mPtsStr = p.contorno.map(([x, y]) => `${(cx + (x - cx) * factor)*esc},${(cy + (y - cy) * factor)*esc}`).join(' ');
      html += `<polygon points="${mPtsStr}" fill="none" stroke="#e11d48" stroke-width="1.1" stroke-dasharray="4,3" />`;
    }

    html += `<path onclick="seleccionarPieza('${pid}')" d="${pathD}" fill="none" stroke="${isSelected ? '#2563eb' : '#0f172a'}" stroke-width="${isSelected ? '2.6' : '1.9'}" stroke-linejoin="round" />`;

    if (isSelected && herramientaActiva === 'cursor') {
      const paso = Math.max(1, Math.floor(p.contorno.length / 8));
      for (let i = 0; i < p.contorno.length; i += paso) {
        const p1 = p.contorno[i];
        const p2 = p.contorno[(i + 1) % p.contorno.length];
        const tKey = `${pid}_seg_${i}`;
        const mx = bezierTangents[tKey] ? bezierTangents[tKey][0] : (p1[0] + p2[0]) / 2;
        const my = bezierTangents[tKey] ? bezierTangents[tKey][1] : (p1[1] + p2[1]) / 2;
        html += `<line x1="${p1[0]*esc}" y1="${p1[1]*esc}" x2="${mx*esc}" y2="${my*esc}" stroke="#f59e0b" stroke-width="1" stroke-dasharray="2,2" />`;
        html += `<circle class="bezier-handle" data-tkey="${tKey}" cx="${mx*esc}" cy="${my*esc}" r="3.8" fill="#fbbf24" stroke="#78350f" stroke-width="1.2" />`;
      }
    }

    if (p.pinza && p.pinza.length > 0) {
      html += `<polyline points="${p.pinza.map(([x, y]) => `${x*esc},${y*esc}`).join(' ')}" fill="rgba(37,99,235,0.09)" stroke="#2563eb" stroke-width="1.5" />`;
    }
    if (p.lineas_corte && p.lineas_corte.length > 0) {
      p.lineas_corte.forEach(seg => {
        html += `<polyline points="${seg.map(([x, y]) => `${x*esc},${y*esc}`).join(' ')}" fill="none" stroke="#d97706" stroke-width="2" stroke-dasharray="6,3" />`;
      });
    }
    if (p.hilo) {
      const [x1, y1] = [p.hilo.p1[0]*esc, p.hilo.p1[1]*esc];
      const [x2, y2] = [p.hilo.p2[0]*esc, p.hilo.p2[1]*esc];
      html += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#2563eb" stroke-width="1.4" />`;
      html += `<polygon points="${x1},${y1-4} ${x1-3},${y1+3} ${x1+3},${y1+3}" fill="#2563eb" />`;
      html += `<polygon points="${x2},${y2+4} ${x2-3},${y2-3} ${x2+3},${y2-3}" fill="#2563eb" />`;
    }

    (p.piquetes || []).forEach(piq => {
      const [px, py] = [piq.pt[0]*esc, piq.pt[1]*esc];
      const [dx, dy] = piq.dir;
      html += `<line x1="${px}" y1="${py}" x2="${px + dx*6}" y2="${py + dy*6}" stroke="#dc2626" stroke-width="2" />`;
    });

    if (p.puntos_clave) {
      for (let k in p.puntos_clave) {
        const [kx, ky] = [p.puntos_clave[k][0]*esc, p.puntos_clave[k][1]*esc];
        html += `<circle class="nodo-cad" data-nodo="${k}" cx="${kx}" cy="${ky}" r="4.6" fill="#2563eb" stroke="#ffffff" stroke-width="1.5" />`;
      }
    }

    const custom = textosCustom[pid] || {};
    const tituloMostrar = custom.titulo || `${idxP + 1}. ${p.nombre}`;
    const notaMostrar = custom.nota || p.nota;
    html += `<text x="${cx*esc + 8}" y="${cy*esc - 3}" text-anchor="middle" font-size="7.5" font-weight="800" fill="#0f172a">${tituloMostrar}</text>`;
    html += `<text x="${cx*esc + 8}" y="${cy*esc + 8}" text-anchor="middle" font-size="6.3" font-weight="700" fill="#475569">${notaMostrar}</text>`;
  });

  elementosDibujo.forEach(el => {
    const ex = el.x * esc, ey = el.y * esc;
    if (el.tipo === 'boton') {
      html += `<circle cx="${ex}" cy="${ey}" r="5" fill="#fff" stroke="#0f172a" stroke-width="1.6" />`;
    } else if (el.tipo === 'etiqueta') {
      html += `<rect x="${ex-14}" y="${ey-6}" width="28" height="12" fill="#fef3c7" stroke="#b45309" stroke-width="1.2" />`;
    } else if (el.tipo === 'entretela') {
      html += `<rect x="${ex}" y="${ey}" width="${(el.w||7)*esc}" height="${(el.h||7)*esc}" fill="rgba(234,88,12,0.18)" stroke="#ea580c" stroke-width="1.5" stroke-dasharray="4,2" />`;
    } else if (el.tipo === 'piquete') {
      html += `<line x1="${ex-4}" y1="${ey}" x2="${ex+4}" y2="${ey}" stroke="#dc2626" stroke-width="2.2" />`;
    }
  });

  svg.innerHTML = html;
  configurarInteraccionLienzo(svg, esc);
}

function seleccionarPieza(pid) {
  piezaSeleccionadaId = pid;
  renderizarInspectorDerecho();
  if (ultimoResultado && (vistaActiva === 'patronaje' || vistaActiva === 'transformaciones')) {
    dibujarPatronParametrico(ultimoResultado);
  }
}

function configurarInteraccionLienzo(svg, esc) {
  function getSvgPoint(evt) {
    const pt = svg.createSVGPoint();
    pt.x = evt.clientX; pt.y = evt.clientY;
    return pt.matrixTransform(svg.getScreenCTM().inverse());
  }

  if (herramientaActiva !== 'cursor') {
    svg.onmousedown = (e) => {
      const p = getSvgPoint(e);
      const xCm = Math.round((p.x / esc) * 2) / 2;
      const yCm = Math.round((p.y / esc) * 2) / 2;
      elementosDibujo.push({ tipo: herramientaActiva, x: xCm, y: yCm, w: 8, h: 8 });
      actualizarTrazo();
    };
    return;
  }

  let nodoActivo = null, startSvg = null, offsetInicial = [0, 0];
  let bezierActivo = null;

  svg.querySelectorAll('.nodo-cad').forEach(el => {
    el.onmousedown = (e) => {
      e.stopPropagation();
      nodoActivo = el.getAttribute('data-nodo');
      startSvg = getSvgPoint(e);
      offsetInicial = [...(nodosOffset[nodoActivo] || [0, 0])];
    };
  });

  svg.querySelectorAll('.bezier-handle').forEach(el => {
    el.onmousedown = (e) => {
      e.stopPropagation();
      bezierActivo = el.getAttribute('data-tkey');
    };
  });

  svg.onmousemove = (e) => {
    const cur = getSvgPoint(e);
    if (nodoActivo) {
      const dxCm = Math.round(((cur.x - startSvg.x) / esc) * 2) / 2;
      const dyCm = Math.round(((cur.y - startSvg.y) / esc) * 2) / 2;
      nodosOffset[nodoActivo] = [offsetInicial[0] + dxCm, offsetInicial[1] + dyCm];
      actualizarTrazo(false);
    } else if (bezierActivo) {
      bezierTangents[bezierActivo] = [cur.x / esc, cur.y / esc];
      dibujarPatronParametrico(ultimoResultado);
    }
  };

  window.onmouseup = () => {
    if (nodoActivo || bezierActivo) {
      nodoActivo = null;
      bezierActivo = null;
      actualizarTrazo(true);
    }
  };
}

// --- D. PANEL DERECHO CONTEXTUAL ---
function renderizarInspectorDerecho() {
  if (!ultimoResultado) return;
  const piezas = ultimoResultado.piezas || [];
  const p = piezas.find(x => (x.id_pieza || x.nombre) === piezaSeleccionadaId) || piezas[0];
  if (!p) return;

  const curvasActivas = Object.keys(bezierTangents).filter(k => k.startsWith(p.id_pieza || p.nombre)).length;
  const box = document.getElementById('inspectorBody');
  box.innerHTML = `
    <div class="prop-card">
      <div class="prop-title">Pieza Seleccionada</div>
      <div style="font-weight:800; font-size:12px; color:#0f172a; margin-bottom:4px;">${p.nombre}</div>
      <div style="color:#475569; font-size:11px;">${p.nota}</div>
    </div>
    <div class="prop-card">
      <div class="prop-title">Geometría & Curvas Bézier</div>
      <div class="form-row"><span>Ancho neto:</span><strong>${p.w.toFixed(2)} cm</strong></div>
      <div class="form-row"><span>Largo neto:</span><strong>${p.h.toFixed(2)} cm</strong></div>
      <div class="form-row"><span>Margen costura:</span><strong>${p.margen_cm} cm</strong></div>
      <div class="form-row"><span>Piquetes activos:</span><strong>${(p.piquetes || []).length}</strong></div>
      <div class="form-row"><span>Vértices / Curvas:</span><strong>${p.contorno.length} pts / ${curvasActivas} Bézier</strong></div>
    </div>
    <div class="prop-card">
      <div class="prop-title">Parámetros de Tejido</div>
      <div class="form-row"><span>Material:</span><strong>${ultimoResultado.tejido.gramaje}</strong></div>
      <div class="form-row"><span>Stretch H / V:</span><strong>${ultimoResultado.tejido.stretch_h}% / ${ultimoResultado.tejido.stretch_v}%</strong></div>
    </div>
    <div class="prop-card">
      <div class="prop-title">Relaciones de Pieza</div>
      <div style="font-size:11px; color:#334155;">
        Sincronizada con bloque base <strong>${ultimoResultado.subtipo.toUpperCase()}</strong>. Arrastra los puntos azules para mover vértices o los puntos amarillos para suavizar curvas.
      </div>
    </div>
  `;
}

// --- E. PANEL INFERIOR ---
function renderizarPanelInferior() {
  if (!ultimoResultado) return;
  const cont = document.getElementById('bottomContent');

  if (tabInferiorActiva === 'calce') {
    const filas = (ultimoResultado.calce || []).map(c => `
      <tr>
        <td><strong>${c.union}</strong></td>
        <td>${c.medida_a}</td>
        <td>${c.medida_b}</td>
        <td style="color:#059669; font-weight:800;">${c.dif}</td>
        <td><span style="background:#dcfce7; color:#166534; padding:2px 6px; border-radius:4px; font-weight:700; font-size:10px;">✓ ${c.estado}</span></td>
        <td>${c.nota}</td>
      </tr>
    `).join('');
    cont.innerHTML = `<table class="pro-table"><thead><tr><th>Unión Sincronizada</th><th>Pieza A</th><th>Pieza B</th><th>Dif / Embebido</th><th>Estado</th><th>Auditoría</th></tr></thead><tbody>${filas}</tbody></table>`;
  } else if (tabInferiorActiva === 'validacion') {
    const filas = (ultimoResultado.escalado_auditoria || []).map(a => `
      <tr><td><strong>${a.pieza}</strong></td><td>${a.salto_x}</td><td>${a.salto_y}</td><td style="color:#059669; font-weight:700;">✓ ${a.estado}</td></tr>
    `).join('');
    cont.innerHTML = `<table class="pro-table"><thead><tr><th>Pieza</th><th>Incremento X</th><th>Incremento Y</th><th>Validación Geométrica</th></tr></thead><tbody>${filas}</tbody></table>`;
  } else if (tabInferiorActiva === 'historial') {
    cont.innerHTML = `<div><strong>Estados guardados en sesión:</strong> ${historialCambios.length} (Posición actual: #${indiceHistorial + 1}). Usa Deshacer / Rehacer en la barra superior para navegar entre versiones.</div>`;
  }
}

// --- ESCALADO INDUSTRIAL ---
function dibujarEscaladoIndustrial(data) {
  if (!data || !data.escalado) return;
  const svg = document.getElementById('lienzo');
  const esc = 6.0;
  svg.setAttribute('viewBox', `-35 -35 760 440`);

  let html = `<rect x="-35" y="-35" width="760" height="440" fill="#ffffff" />`;
  data.escalado.forEach(g => {
    const ptsStr = g.contorno.map(([x, y]) => `${x*esc},${y*esc}`).join(' ');
    const isBase = (g.talla === 'M');
    html += `<polygon points="${ptsStr}" fill="none" stroke="${g.color}" stroke-width="${isBase ? '2.2' : '1.25'}" stroke-dasharray="${isBase ? 'none' : '4,2'}" />`;
  });
  (data.escalado_vectores || []).forEach(v => {
    html += `<line x1="${v.x1*esc}" y1="${v.y1*esc}" x2="${v.x2*esc}" y2="${v.y2*esc}" stroke="${v.color}" stroke-width="1.4" />`;
    html += `<text x="${v.x2*esc + 4}" y="${v.y2*esc - 2}" font-size="6.4" font-weight="700" fill="${v.color}">${v.lbl}</text>`;
  });
  svg.innerHTML = html;
}

// --- GEOMETRAL TÉCNICO PROFESIONAL ---
function dibujarGeometralTecnico(data) {
  if (!data || !data.piezas) return;
  const svg = document.getElementById('lienzo');
  const colorTela = (data.tejido && data.tejido.color_base) ? data.tejido.color_base : '#f8fafc';
  const talleDel = data.piezas.find(p => p.id_pieza === 'talle_del');
  const talleEsp = data.piezas.find(p => p.id_pieza === 'talle_esp');
  const mangaPieza = data.piezas.find(p => p.id_pieza === 'manga_principal');
  const cuelloPieza = data.piezas.find(p => p.id_pieza === 'cuello_principal');
  const punoPieza = data.piezas.find(p => p.id_pieza === 'puno_principal');
  const infDel = data.piezas.find(p => p.rol === 'inf_del');
  const infEsp = data.piezas.find(p => p.rol === 'inf_esp');

  const esConjunto = Boolean(talleDel && infDel);
  const esc = esConjunto ? 3.5 : 4.6;
  const vbH = esConjunto ? 680 : 560;
  svg.setAttribute('viewBox', `-380 -55 1120 ${vbH}`);

  const cxDel = -150, cxEsp = 380;
  let yOffsetInf = 0;
  let html = `
    <rect x="-380" y="-55" width="1120" height="${vbH}" fill="#ffffff" />
    <text x="140" y="-28" text-anchor="middle" font-size="13" font-weight="800" fill="#0f172a">GEOMETRAL TÉCNICO VECTORIAL — PRENDA TERMINADA</text>
    <text x="${cxDel}" y="-8" text-anchor="middle" font-size="10" font-weight="800" fill="#475569">VISTA DELANTERA</text>
    <text x="${cxEsp}" y="-8" text-anchor="middle" font-size="10" font-weight="800" fill="#475569">VISTA POSTERIOR</text>
  `;

  if (talleDel && talleEsp) {
    const oxD = talleDel.meta_geom ? talleDel.meta_geom.ox : talleDel.x;
    const oxE = talleEsp.meta_geom ? talleEsp.meta_geom.ox : talleEsp.x;

    if (mangaPieza && talleDel.meta_geom) {
      const mg = mangaPieza.meta_geom;
      const lManga = mg.largo * esc, wBoca = mg.ancho_boca * esc;
      const hPuno = (punoPieza && punoPieza.meta_geom) ? (punoPieza.meta_geom.alt * esc) : 0;
      const angDrop = 0.42;
      const gDel = talleDel.meta_geom.G, iDel = talleDel.meta_geom.I;
      [1, -1].forEach(lado => {
        const hx = cxDel + lado * (gDel[0] * esc), hy = gDel[1] * esc;
        const sx = cxDel + lado * (iDel[0] * esc), sy = iDel[1] * esc;
        const ex = hx + lado * Math.sin(angDrop) * (lManga - hPuno);
        const ey = hy + Math.cos(angDrop) * (lManga - hPuno);
        const bx = ex - lado * Math.cos(angDrop) * (wBoca * 0.65);
        const by = ey + Math.sin(angDrop) * (wBoca * 0.65);
        html += `<polygon points="${hx},${hy} ${ex},${ey} ${bx},${by} ${sx},${sy}" fill="${colorTela}" stroke="#0f172a" stroke-width="1.8" />`;
      });
    }

    const delDer = talleDel.contorno.map(([x, y]) => `${cxDel + (x - oxD)*esc},${y*esc}`).join(' ');
    const delIzq = talleDel.contorno.map(([x, y]) => `${cxDel - (x - oxD)*esc},${y*esc}`).join(' ');
    const espDer = talleEsp.contorno.map(([x, y]) => `${cxEsp + (x - oxE)*esc},${y*esc}`).join(' ');
    const espIzq = talleEsp.contorno.map(([x, y]) => `${cxEsp - (x - oxE)*esc},${y*esc}`).join(' ');

    html += `
      <polygon points="${delDer}" fill="${colorTela}" stroke="#0f172a" stroke-width="2" />
      <polygon points="${delIzq}" fill="${colorTela}" stroke="#0f172a" stroke-width="2" />
      <polygon points="${espDer}" fill="${colorTela}" stroke="#0f172a" stroke-width="2" />
      <polygon points="${espIzq}" fill="${colorTela}" stroke="#0f172a" stroke-width="2" />
    `;
    if (cuelloPieza && talleDel.meta_geom) {
      const dPt = talleDel.meta_geom.D, ePt = talleDel.meta_geom.E;
      const hx = dPt[0] * esc, hy = dPt[1] * esc, ey = ePt[1] * esc;
      html += `<polygon points="${cxDel},${ey} ${cxDel+hx},${hy} ${cxDel-hx},${hy}" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.5" />`;
    }
    yOffsetInf = (talleDel.h * esc) + 6;
  }

  if (infDel && infEsp) {
    const minXD = Math.min(...infDel.contorno.map(pt => pt[0]));
    const pDer = infDel.contorno.map(([x, y]) => `${cxDel + (x - minXD)*esc},${yOffsetInf + y*esc}`).join(' ');
    const pIzq = infDel.contorno.map(([x, y]) => `${cxDel - (x - minXD)*esc},${yOffsetInf + y*esc}`).join(' ');
    const minXE = Math.min(...infEsp.contorno.map(pt => pt[0]));
    const peDer = infEsp.contorno.map(([x, y]) => `${cxEsp + (x - minXE)*esc},${yOffsetInf + y*esc}`).join(' ');
    const peIzq = infEsp.contorno.map(([x, y]) => `${cxEsp - (x - minXE)*esc},${yOffsetInf + y*esc}`).join(' ');
    html += `
      <polygon points="${pDer}" fill="${colorTela}" stroke="#0f172a" stroke-width="2" />
      <polygon points="${pIzq}" fill="${colorTela}" stroke="#0f172a" stroke-width="2" />
      <polygon points="${peDer}" fill="${colorTela}" stroke="#0f172a" stroke-width="2" />
      <polygon points="${peIzq}" fill="${colorTela}" stroke="#0f172a" stroke-width="2" />
    `;
  }

  svg.innerHTML = html;
}

// --- MÓDULO 2: AI PATTERN RECOGNITION STUDIO + REGLA ÓPTICA ---
function cargarVistaPreviaAI(evt) {
  const file = evt.target.files[0];
  document.getElementById('ai_file_name').innerText = file ? file.name : 'ninguno';
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    document.getElementById('aiPreviewImg').src = reader.result;
    document.getElementById('aiPreviewWrapper').style.display = 'block';
    actualizarCalibracionAI();
  };
  reader.readAsDataURL(file);
}

function configurarReglaCalibracionAI() {
  const svg = document.getElementById('aiCalibrationOverlay');
  if (!svg) return;
  let ptActivo = null;
  ['calPt1', 'calPt2'].forEach(id => {
    document.getElementById(id).onmousedown = (e) => { e.stopPropagation(); ptActivo = id; };
  });
  svg.onmousemove = (e) => {
    if (!ptActivo) return;
    const rect = svg.getBoundingClientRect();
    const x = Math.max(10, Math.min(390, ((e.clientX - rect.left) / rect.width) * 400));
    const y = Math.max(10, Math.min(220, ((e.clientY - rect.top) / rect.height) * 230));
    const el = document.getElementById(ptActivo);
    el.setAttribute('cx', x);
    el.setAttribute('cy', y);
    actualizarCalibracionAI();
  };
  window.addEventListener('mouseup', () => { ptActivo = null; });
}

function actualizarCalibracionAI() {
  const p1 = document.getElementById('calPt1');
  const p2 = document.getElementById('calPt2');
  const line = document.getElementById('calLine');
  const lbl = document.getElementById('calLabel');
  const bg = document.getElementById('calBadgeBg');
  if (!p1 || !p2) return;

  const x1 = parseFloat(p1.getAttribute('cx')), y1 = parseFloat(p1.getAttribute('cy'));
  const x2 = parseFloat(p2.getAttribute('cx')), y2 = parseFloat(p2.getAttribute('cy'));
  line.setAttribute('x1', x1); line.setAttribute('y1', y1);
  line.setAttribute('x2', x2); line.setAttribute('y2', y2);

  const distPx = Math.hypot(x2 - x1, y2 - y1);
  const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 - 14;
  lbl.setAttribute('x', mx); lbl.setAttribute('y', my);
  lbl.textContent = `${Math.round(distPx)} px`;
  bg.setAttribute('x', mx - 45); bg.setAttribute('y', my - 12);

  const cm = parseFloat(document.getElementById('ai_medida_ref').value || 0);
  if (cm > 0) {
    document.getElementById('aiEscalaInfo').innerText = `Escala óptica: ${(distPx / cm).toFixed(2)} px/cm (${Math.round(distPx)} px = ${cm} cm)`;
  }
}

async function ejecutarAnalisisIA() {
  const p1 = document.getElementById('calPt1'), p2 = document.getElementById('calPt2');
  const distPx = p1 && p2 ? Math.hypot(parseFloat(p2.getAttribute('cx')) - parseFloat(p1.getAttribute('cx')), parseFloat(p2.getAttribute('cy')) - parseFloat(p1.getAttribute('cy'))) : 0;
  const cm = parseFloat(document.getElementById('ai_medida_ref').value || 0);

  const payload = {
    tipo_fuente: document.getElementById('ai_tipo_fuente').value,
    medida_referencia_cm: cm,
    px_por_cm: cm > 0 ? (distPx / cm) : 0,
    descripcion_usuario: document.getElementById('ai_descripcion').value,
    nombre_archivo: document.getElementById('ai_file_name').innerText
  };
  const res = await fetch('/api/ai_analizar_prenda', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  ultimaPropuestaIA = data;

  document.getElementById('aiResultadoBox').innerHTML = `
    <div style="background:#eff6ff; border:1px solid #93c5fd; border-radius:6px; padding:12px; margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <strong style="font-size:14px; color:#1e3a8a;">Prenda Interpretada: ${data.prenda_detectada}</strong>
        <span style="background:#2563eb; color:#fff; padding:2px 8px; border-radius:12px; font-size:11px; font-weight:700;">Confianza Visual: ${data.confianza_visual}</span>
      </div>
      <p style="font-size:12px; color:#334155; margin:8px 0;"><strong>Piezas necesarias identificadas:</strong> ${data.piezas_necesarias.join(' • ')}</p>
      <div style="font-size:11.5px; color:#1e293b; background:#fff; padding:8px; border-radius:5px; border:1px solid #cbd5e1;">
        <strong>Razonamiento Técnico:</strong><br>${data.explicacion_construccion.join('<br>')}
      </div>
      <div style="font-size:11px; color:#92400e; background:#fef3c7; padding:8px; border-radius:5px; margin-top:8px;">
        <strong>⚠️ Calibración y Verificación Humana:</strong><br>${data.observaciones_tecnicas.requiere_confirmacion.join('<br>')}
      </div>
      <div style="margin-top:12px; display:flex; gap:8px;">
        <button class="tool-btn tool-btn-emerald" onclick="aplicarPropuestaIAAlLienzo()">✓ Aceptar y Generar Patrón en Lienzo CAD</button>
      </div>
    </div>
  `;
}

function aplicarPropuestaIAAlLienzo() {
  if (!ultimaPropuestaIA) return;
  document.getElementById('ind_subtipo').value = ultimaPropuestaIA.subtipo_sugerido;
  const tr = ultimaPropuestaIA.transformaciones_sugeridas || {};
  for (let k in tr) {
    if (document.getElementById(k)) document.getElementById(k).value = tr[k];
  }
  actualizarVisibilidadModulos();
  cambiarVistaPrincipal('patronaje', document.getElementById('menu_patronaje'));
  actualizarTrazo(true);
}

// --- MÓDULO 6: VEKTOR TEX 3D STUDIO VOLUMÉTRICO + MAPA DE CALOR ---
function renderizarSimulacion3D(data) {
  if (!data) return;
  const rot = parseInt(document.getElementById('sim3d_rotacion').value || 0);
  const avatarTipo = document.getElementById('sim3d_avatar').value;
  const modoVista = document.getElementById('sim3d_modo_vista').value;
  document.getElementById('sim3d_rot_lbl').innerText = rot + '°';

  const svg = document.getElementById('svg3DCanvas');
  const rad = (rot * Math.PI) / 180;
  const cosR = Math.cos(rad);
  const sinR = Math.sin(rad);

  const busto = parseFloat(document.getElementById('busto').value || 92);
  const cintura = parseFloat(document.getElementById('cintura').value || 72);
  const cadera = parseFloat(document.getElementById('cadera').value || 98);
  const holgPecho = parseFloat(document.getElementById('holgura_pecho').value || 0);
  const stretchH = data.tejido.stretch_h || 0;

  const holguraEfectiva = holgPecho + (busto * (stretchH / 100) * 0.4);
  let colorCalor = '#10b981';
  let estadoCalce = 'Óptimo (Confort ergonómico equilibrado)';
  if (holguraEfectiva > 4.5) { colorCalor = '#0ea5e9'; estadoCalce = 'Holgado / Oversize (Caída libre)'; }
  else if (holguraEfectiva < 0.5 && holguraEfectiva >= -1.5) { colorCalor = '#f59e0b'; estadoCalce = 'Ajustado (Tensión controlada)'; }
  else if (holguraEfectiva < -1.5) { colorCalor = '#ef4444'; estadoCalce = 'Alerta de Tensión Excesiva en Busto'; }

  document.getElementById('sim3dDiagnostico').innerHTML = `
    <div><strong>Busto / Cintura / Cadera:</strong> ${busto} / ${cintura} / ${cadera} cm</div>
    <div><strong>Holgura efectiva + Stretch:</strong> +${holguraEfectiva.toFixed(1)} cm → <strong>${estadoCalce}</strong></div>
  `;

  const factorBiotipo = avatarTipo === 'atletico' ? 1.12 : (avatarTipo === 'plus' ? 1.24 : 1.0);
  const wHombro = (66 * factorBiotipo) * Math.max(0.32, Math.abs(cosR)) + Math.abs(sinR) * 22;
  const wBusto = (busto * 0.72 * factorBiotipo) * Math.max(0.35, Math.abs(cosR)) + Math.abs(sinR) * 28;
  const wCintura = (cintura * 0.70 * factorBiotipo) * Math.max(0.32, Math.abs(cosR)) + Math.abs(sinR) * 22;
  const wCadera = (cadera * 0.74 * factorBiotipo) * Math.max(0.35, Math.abs(cosR)) + Math.abs(sinR) * 26;

  const colorTela = data.tejido.color_base === '#ffffff' ? '#38bdf8' : data.tejido.color_base;
  const fillPrenda = modoVista === 'mapa_calor' ? 'url(#heatMap3D)' : (modoVista === 'malla' ? 'rgba(56,189,248,0.15)' : 'url(#volumetricTela)');
  const strokePrenda = modoVista === 'malla' ? '#38bdf8' : '#e2e8f0';
  const strokeDash = modoVista === 'malla' ? '3,2' : 'none';

  svg.innerHTML = `
    <defs>
      <radialGradient id="volumetricTela" cx="${38 + sinR*20}%" cy="28%" r="72%">
        <stop offset="0%" stop-color="#ffffff" stop-opacity="0.88"/>
        <stop offset="48%" stop-color="${colorTela}" stop-opacity="0.95"/>
        <stop offset="100%" stop-color="#020617" stop-opacity="0.65"/>
      </radialGradient>
      <radialGradient id="heatMap3D" cx="50%" cy="32%" r="65%">
        <stop offset="0%" stop-color="${colorCalor}" stop-opacity="0.95"/>
        <stop offset="60%" stop-color="#10b981" stop-opacity="0.85"/>
        <stop offset="100%" stop-color="#0284c7" stop-opacity="0.85"/>
      </radialGradient>
    </defs>
    <rect width="560" height="440" fill="#0b1120" rx="8" />
    <ellipse cx="280" cy="406" rx="125" ry="20" fill="none" stroke="#38bdf8" stroke-width="1.2" stroke-dasharray="4,3" />
    <ellipse cx="280" cy="406" rx="95" ry="14" fill="rgba(56,189,248,0.12)" />

    <ellipse cx="${280 + sinR*6}" cy="58" rx="${21 - Math.abs(sinR)*3}" ry="25" fill="#cbd5e1" />
    <rect x="271" y="81" width="18" height="22" rx="4" fill="#94a3b8" />

    <path d="M ${280 - wHombro} 108 L ${280 - wHombro - 14*Math.abs(cosR)} 232" stroke="#94a3b8" stroke-width="11" stroke-linecap="round" />
    <path d="M ${280 + wHombro} 108 L ${280 + wHombro + 14*Math.abs(cosR)} 232" stroke="#94a3b8" stroke-width="11" stroke-linecap="round" />

    <path d="M ${280 - wCadera*0.78} 258 L ${280 - wCadera*0.18} 258 L ${280 - wCadera*0.24} 395 L ${280 - wCadera*0.66} 395 Z" fill="#334155" />
    <path d="M ${280 + wCadera*0.18} 258 L ${280 + wCadera*0.78} 258 L ${280 + wCadera*0.66} 395 L ${280 + wCadera*0.24} 395 Z" fill="#334155" />

    <path d="M ${280 - wHombro} 105
             Q ${280 - wBusto} 145, ${280 - wCintura} 195
             Q ${280 - wCadera} 230, ${280 - wCadera*0.95} 262
             Q 280 272, ${280 + wCadera*0.95} 262
             Q ${280 + wCadera} 230, ${280 + wCintura} 195
             Q ${280 + wBusto} 145, ${280 + wHombro} 105
             Q 280 114, ${280 - wHombro} 105 Z"
          fill="${fillPrenda}" stroke="${strokePrenda}" stroke-width="1.6" stroke-dasharray="${strokeDash}" />

    <path d="M ${280 - wBusto*0.92} 148 Q 280 ${154 + Math.abs(sinR)*8} ${280 + wBusto*0.92} 148" fill="none" stroke="rgba(255,255,255,0.35)" stroke-width="1" stroke-dasharray="3,2" />
    <path d="M ${280 - wCintura*0.95} 195 Q 280 ${200 + Math.abs(sinR)*6} ${280 + wCintura*0.95} 195" fill="none" stroke="rgba(255,255,255,0.35)" stroke-width="1" stroke-dasharray="3,2" />

    <text x="18" y="26" fill="#38bdf8" font-size="11" font-weight="700">AVATAR: ${avatarTipo.toUpperCase()} | ROTACIÓN: ${rot}° | VISTA: ${modoVista.toUpperCase()}</text>
    <text x="18" y="426" fill="#94a3b8" font-size="10">Malla volumétrica paramétrica sincronizada (${data.piezas.length} piezas • Busto ${busto}cm / Cintura ${cintura}cm).</text>
  `;
}

// --- MÓDULOS 9 y 10: TIZADO INTERACTIVO + AUTO-NESTING ---
function ejecutarAutoNesting() {
  if (!ultimoResultado || !ultimoResultado.nesting) return;
  const nest = ultimoResultado.nesting;
  const anchoRollo = nest.ancho_efectivo;

  const piezasOrd = JSON.parse(JSON.stringify(nest.piezas_acomodadas)).sort((a, b) => (b.w * b.h) - (a.w * a.h));
  let curX = 2, curY = 2, colMaxW = 0;

  piezasOrd.forEach(p => {
    if (p.w > p.h && p.w <= anchoRollo - 4) {
      p.contorno_rel = p.contorno_rel.map(([rx, ry]) => [ry, rx]);
      const tmp = p.w; p.w = p.h; p.h = tmp;
    }
    if (curY + p.h > anchoRollo - 2) {
      curX += colMaxW + 1.5;
      curY = 2;
      colMaxW = 0;
    }
    p.x = curX;
    p.y = curY;
    curY += p.h + 1.5;
    if (p.w > colMaxW) colMaxW = p.w;
  });

  const nuevoLargo = Math.max(25, curX + colMaxW + 2);
  const areaPiezas = piezasOrd.reduce((acc, p) => acc + (p.w * p.h * 0.78), 0);
  const nuevoAprov = Math.min(89.5, Math.round((areaPiezas / (nuevoLargo * anchoRollo)) * 1000) / 10);
  const nuevoConsumo = Math.round(((nuevoLargo * anchoRollo) / 10000) * 1000) / 1000;

  nestCustomState = {
    ancho_efectivo: anchoRollo,
    largo_usado: nuevoLargo,
    aprovechamiento_pct: nuevoAprov,
    consumo_m2: nuevoConsumo,
    piezas_acomodadas: piezasOrd
  };
  renderizarProduccionYComercio(ultimoResultado);
}

function renderizarProduccionYComercio(data) {
  const pc = data.produccion_comercial;
  if (!pc) return;
  const esc = Object.assign({}, pc.escandallo_comercial);
  const nest = nestCustomState || data.nesting;

  if (nestCustomState) {
    esc.consumo_tela_m2 = nest.consumo_m2;
    esc.costo_tela = Math.round(nest.consumo_m2 * esc.precio_tela_m2 * 100) / 100;
    esc.costo_unitario_total = Math.round((esc.costo_tela + esc.costo_avios + esc.costo_mano_obra + esc.costos_indirectos) * 100) / 100;
    esc.precio_venta_sugerido = Math.round((esc.costo_unitario_total / Math.max(0.1, (1 - esc.margen_utilidad_pct / 100))) * 100) / 100;
    esc.utilidad_neta_unidad = Math.round((esc.precio_venta_sugerido - esc.costo_unitario_total) * 100) / 100;
  }

  const aprob = nestCustomState ? nest.aprovechamiento_pct : data.ficha.aprovechamiento_pct;

  document.getElementById('tablaEscandallo').innerHTML = `
    <tr><th>Consumo Tela Estimado</th><td><strong>${esc.consumo_tela_m2} m²</strong> (Aprovechamiento: <strong style="color:#059669;">${aprob}%</strong>)</td></tr>
    <tr><th>Costo de Tela</th><td>$${esc.costo_tela.toFixed(2)}</td></tr>
    <tr><th>Costo de Avíos y Entretelas</th><td>$${esc.costo_avios.toFixed(2)}</td></tr>
    <tr><th>Mano de Obra (${esc.minutos_confeccion} min)</th><td>$${esc.costo_mano_obra.toFixed(2)}</td></tr>
    <tr><th>Costos Indirectos (15%)</th><td>$${esc.costos_indirectos.toFixed(2)}</td></tr>
    <tr style="background:#f1f5f9;"><th>COSTO UNITARIO TOTAL</th><td><strong style="font-size:13px; color:#0f172a;">$${esc.costo_unitario_total.toFixed(2)}</strong></td></tr>
    <tr style="background:#dcfce7;"><th>PRECIO VENTA SUGERIDO (Margen ${esc.margen_utilidad_pct}%)</th><td><strong style="font-size:14px; color:#166534;">$${esc.precio_venta_sugerido.toFixed(2)}</strong> (Utilidad: +$${esc.utilidad_neta_unidad.toFixed(2)})</td></tr>
  `;

  document.getElementById('tablaOperaciones').innerHTML = `
    <thead><tr><th>Op</th><th>Maquinaria</th><th>Operación de Confección</th><th>Puntada</th><th>Tiempo</th></tr></thead>
    <tbody>${pc.secuencia_operaciones.map(o => `<tr><td>${o.op}</td><td><strong>${o.maquina}</strong></td><td>${o.operacion}</td><td>${o.puntada}</td><td>${o.tiempo_min} min</td></tr>`).join('')}</tbody>
  `;

  const svgNest = document.getElementById('svgMarkerPreview');
  const s = 3.2;
  const wL = nest.largo_usado * s;
  const hR = nest.ancho_efectivo * s;
  svgNest.setAttribute('viewBox', `-10 -22 ${wL + 25} ${hR + 32}`);

  let nHtml = `
    <rect x="0" y="0" width="${wL}" height="${hR}" fill="#ffffff" stroke="#0f172a" stroke-width="1.5" />
    <text x="2" y="-6" font-size="8.5" font-weight="700" fill="#334155">Rollo: ${nest.ancho_efectivo}cm • Largo Tendido: ${nest.largo_usado.toFixed(1)}cm • Aprovechamiento: ${aprob}%</text>
  `;
  nest.piezas_acomodadas.forEach((p, idx) => {
    const pts = p.contorno_rel.map(([rx, ry]) => `${(p.x + rx)*s},${(p.y + ry)*s}`).join(' ');
    nHtml += `<polygon class="nest-piece" data-idx="${idx}" points="${pts}" fill="rgba(5,150,105,0.26)" stroke="#059669" stroke-width="1.4" style="cursor:move;" />`;
  });
  svgNest.innerHTML = nHtml;

  let dragIdx = null, startMouse = null, startPos = [0, 0];
  svgNest.querySelectorAll('.nest-piece').forEach(el => {
    el.onmousedown = (e) => {
      e.stopPropagation();
      if (!nestCustomState) nestCustomState = JSON.parse(JSON.stringify(data.nesting));
      dragIdx = parseInt(el.getAttribute('data-idx'));
      const pt = svgNest.createSVGPoint();
      pt.x = e.clientX; pt.y = e.clientY;
      startMouse = pt.matrixTransform(svgNest.getScreenCTM().inverse());
      startPos = [nestCustomState.piezas_acomodadas[dragIdx].x, nestCustomState.piezas_acomodadas[dragIdx].y];
    };
    el.ondblclick = (e) => {
      e.stopPropagation();
      if (!nestCustomState) nestCustomState = JSON.parse(JSON.stringify(data.nesting));
      const idx = parseInt(el.getAttribute('data-idx'));
      const pz = nestCustomState.piezas_acomodadas[idx];
      pz.contorno_rel = pz.contorno_rel.map(([rx, ry]) => [pz.h - ry, rx]);
      const tmp = pz.w; pz.w = pz.h; pz.h = tmp;
      renderizarProduccionYComercio(ultimoResultado);
    };
  });

  svgNest.onmousemove = (e) => {
    if (dragIdx === null) return;
    const pt = svgNest.createSVGPoint();
    pt.x = e.clientX; pt.y = e.clientY;
    const cur = pt.matrixTransform(svgNest.getScreenCTM().inverse());
    const pz = nestCustomState.piezas_acomodadas[dragIdx];
    pz.x = Math.max(0, startPos[0] + (cur.x - startMouse.x) / s);
    pz.y = Math.max(0, Math.min(nestCustomState.ancho_efectivo - pz.h, startPos[1] + (cur.y - startMouse.y) / s));
    renderizarProduccionYComercio(ultimoResultado);
  };
  window.addEventListener('mouseup', () => { dragIdx = null; });
}

// --- EXPORTACIONES E INTEROPERABILIDAD ---
async function descargarArchivoEndpoint(endpoint, filename) {
  const payload = obtenerPayload();
  const res = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
}

function guardarProyectoLocal() {
  const proj = { version: 'VektorTex_V13', payload: obtenerPayload(), elementosDibujo, textosCustom, nodosOffset, bezierTangents };
  const blob = new Blob([JSON.stringify(proj, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `VektorTex_${proj.payload.linea.toUpperCase()}_${proj.payload.subtipo.toUpperCase()}.vtex`;
  a.click();
}

function abrirProyectoLocal(evt) {
  const file = evt.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      restaurarEstadoDesdeObjeto(JSON.parse(reader.result), true);
    } catch (e) { alert('Archivo .vtex no válido'); }
  };
  reader.readAsText(file);
}

function abrirModalMedidas() { document.getElementById('modalMedidas').style.display = 'flex'; }
function cerrarModalMedidas() { document.getElementById('modalMedidas').style.display = 'none'; }

window.addEventListener('DOMContentLoaded', iniciarApp);
