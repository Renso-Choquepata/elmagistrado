"use strict";

const $ = (id) => document.getElementById(id);
const mobile = matchMedia("(max-width: 960px)");
const states = {
  LISTO: ["Listo", "Listos"],
  PENDIENTE_TXT: ["Pendiente", "Pendientes"],
  OBSERVADO: ["Observado", "Observados"],
};
const areas = {
  Notarial: ["feather", "notarial"],
  Civil: ["landmark", "civil"],
  Familia: ["users-round", "familia"],
  "Penal y Fiscal": ["gavel", "penal"],
  "Administrativo y Laboral": ["briefcase-business", "laboral"],
};

const compact = matchMedia("(max-width: 1240px)");
const fullPlaceholder = $("query").placeholder;

function searchHint() {
  $("query").placeholder = compact.matches ? "Nombre o código" : fullPlaceholder;
}
compact.addEventListener("change", searchHint);
searchHint();

const SESSION_KEY = "elmagistrado_session";
const TEMPLATE_META = {
  Notarial: {
    expLabel: "Registro / Kardex",
    expPlaceholder: "Ej. NOT-2026-00315",
    marco: "D.L. N.° 1049 (Ley del Notariado), Ley N.° 26662 y Código Civil",
    tituloPlaceholder: "Ej. Informe Jurídico sobre Compraventa de Inmueble Urbano",
    objetoPlaceholder: "Ej. Formalización de minuta de compraventa e inscripción en SUNARP",
    antecedentesPlaceholder:
      "PRIMERO.- Indique el hecho principal y la documentación registral o notarial...\n\nSEGUNDO.- Precise el requerimiento notarial y la verificación de anexos...",
    ejemplo: {
      expediente: "NOT-2026-00318",
      sede: "Puno",
      titulo: "Informe Jurídico sobre Rectificación de Partida Notarial",
      objeto: "Tramitación de rectificación administrativa y notarial de partida de nacimiento",
      solicitante: "Rosa Elena Quispe Mamani",
      dni: "45218934",
      domicilio: "Jr. Deza N.° 412, Cercado, Puno",
      domProc: "Jr. Puno N.° 518, Puno",
      sinoe: "18420",
      antecedentes:
        "PRIMERO.- La solicitante acredita mediante copia certificada emitida por RENIEC que existe un error material en el apellido materno consignado en su partida de nacimiento.\n\nSEGUNDO.- Se ha verificado la concordancia con las partidas de sus progenitores y su Documento Nacional de Identidad vigente, resultando procedente el trámite no contencioso notarial conforme a la Ley N.° 26662 y el D.L. N.° 1049.",
    },
  },
  Civil: {
    expLabel: "Expediente judicial",
    expPlaceholder: "Ej. 00512-2026-0-2111-JR-CI-01",
    marco: "Código Civil y Código Procesal Civil del Perú",
    tituloPlaceholder: "Ej. Informe Procesal sobre Cumplimiento de Contrato",
    objetoPlaceholder: "Ej. Exigencia judicial de cumplimiento contractual e indemnización",
    antecedentesPlaceholder:
      "PRIMERO.- Describa la relación contractual o patrimonial y los medios probatorios...\n\nSEGUNDO.- Detalle el incumplimiento acreditado y requerimientos previos...",
    ejemplo: {
      expediente: "00725-2026-0-2111-JR-CI-02",
      sede: "Juliaca",
      titulo: "Informe Procesal sobre Cumplimiento de Contrato de Obra",
      objeto: "Exigencia judicial de cumplimiento contractual e indemnización por mora",
      solicitante: "Marco Antonio Flores Condori",
      dni: "46821045",
      domicilio: "Jr. Mariano Núñez N.° 630, Juliaca",
      domProc: "Jr. 9 de Octubre N.° 412, Juliaca",
      sinoe: "58910",
      antecedentes:
        "PRIMERO.- Con fecha 15 de enero de 2026 se suscribió contrato privado de ejecución de obra civil en la ciudad de Juliaca con plazo de entrega vencido al 30 de marzo de 2026.\n\nSEGUNDO.- Pese a las cartas notariales de requerimiento cursadas conforme al Código Civil, persiste el incumplimiento acreditado mediante acta de constatación notarial.",
    },
  },
  Familia: {
    expLabel: "Expediente de familia",
    expPlaceholder: "Ej. 00210-2026-0-2102-JP-FC-01",
    marco: "Código Civil (Libro III) y Código de los Niños y Adolescentes",
    tituloPlaceholder: "Ej. Informe Jurídico de Demanda de Tenencia y Régimen de Visitas",
    objetoPlaceholder: "Ej. Determinación de tenencia y régimen de visitas en favor de menor",
    antecedentesPlaceholder:
      "PRIMERO.- Consigne el vínculo familiar acreditado con partidas y situación del menor...\n\nSEGUNDO.- Exponga las necesidades del menor y medios probatorios...",
    ejemplo: {
      expediente: "00284-2026-0-2102-JP-FC-01",
      sede: "Azangaro",
      titulo: "Informe Jurídico sobre Aumento de Pensión de Alimentos",
      objeto: "Incremento de pensión alimenticia mensual por mayores necesidades escolares",
      solicitante: "Gladys Marleny Mamani Choque",
      dni: "44129876",
      domicilio: "Jr. Vilcapaza N.° 340, Azángaro",
      domProc: "Jr. Lima N.° 290, Azángaro",
      sinoe: "64310",
      antecedentes:
        "PRIMERO.- Mediante sentencia firme expedida en el año 2023 se fijó una pensión alimenticia que actualmente resulta insuficiente frente al incremento de gastos de educación secundaria y salud del menor.\n\nSEGUNDO.- Se adjuntan constancias de matrícula, boletas de útiles escolares y recibos médicos que acreditan la variación de necesidades conforme al artículo 482 del Código Civil.",
    },
  },
  "Penal y Fiscal": {
    expLabel: "Carpeta fiscal",
    expPlaceholder: "Ej. CF-2706014501-2026-410-0",
    marco: "Código Penal y Nuevo Código Procesal Penal (D.L. N.° 957)",
    tituloPlaceholder: "Ej. Informe Fiscal de Denuncia por Usurpación Agravada",
    objetoPlaceholder: "Ej. Formulación de denuncia penal ante la Fiscalía Provincial Penal",
    antecedentesPlaceholder:
      "PRIMERO.- Relate cronológicamente los hechos presuntamente delictivos...\n\nSEGUNDO.- Enumere los elementos de convicción, actas policiales y testigos...",
    ejemplo: {
      expediente: "CF-2706014501-2026-418-0",
      sede: "Puno",
      titulo: "Informe Fiscal sobre Denuncia por Falsificación de Documentos",
      objeto: "Formulación de denuncia penal por presunto delito contra la fe pública",
      solicitante: "Héctor Raúl Apaza Ticona",
      dni: "42908123",
      domicilio: "Av. El Sol N.° 510, Puno",
      domProc: "Jr. Arequipa N.° 245, Puno",
      sinoe: "19204",
      antecedentes:
        "PRIMERO.- El agraviado tomó conocimiento de la presentación de una constancia de posesión con firma presuntamente falsificada ante la municipalidad provincial.\n\nSEGUNDO.- Se cuenta con copia certificada del documento cuestionado y pericia grafotécnica de parte que evidencia divergencias notorias, configurando indicios del delito previsto en el artículo 427 del Código Penal.",
    },
  },
  "Administrativo y Laboral": {
    expLabel: "Expediente administrativo",
    expPlaceholder: "Ej. ADM-2026-00912",
    marco: "TUO Ley N.° 27444 y Nueva Ley Procesal del Trabajo (Ley N.° 29497)",
    tituloPlaceholder: "Ej. Informe Laboral sobre Reconocimiento de Beneficios Sociales",
    objetoPlaceholder: "Ej. Reclamación administrativa de pago de CTS y vacaciones truncas",
    antecedentesPlaceholder:
      "PRIMERO.- Indique la relación laboral o procedimiento administrativo y fechas...\n\nSEGUNDO.- Detalle la normativa aplicable y documentación sustentatoria...",
    ejemplo: {
      expediente: "ADM-2026-00940",
      sede: "Ilave",
      titulo: "Informe Administrativo de Recurso de Apelación bajo TUO Ley N.° 27444",
      objeto: "Impugnación de resolución administrativa que deniega bonificación laboral",
      solicitante: "Néstor Rubén Coaquira Limachi",
      dni: "43198765",
      domicilio: "Jr. Puno N.° 215, Ilave",
      domProc: "Jr. 28 de Julio N.° 180, Ilave",
      sinoe: "41208",
      antecedentes:
        "PRIMERO.- El administrado prestó servicios de manera continua durante seis años bajo régimen público, solicitando el reconocimiento de la bonificación diferencial prevista en la normativa vigente.\n\nSEGUNDO.- La resolución impugnada carece de debida motivación conforme al artículo 6 del TUO de la Ley N.° 27444, habiéndose interpuesto el recurso dentro del plazo legal de quince días hábiles.",
    },
  },
};

let records = [];
let catalog = [];
let sedesCatalog = [];
let responsablesCatalog = [];
let nextCode = "";
let selectedTemplateArea = "Notarial";
let intakeOpen = false;
let results = [];
let page = "cases";
let statusFilter = "";
let selected = "";
let current = null;
let format = "";
let view = "summary";
let draft = false;
let loadingError = "";
let detailRequest, viewRequest, toastTimer, generation;

function node(tag, className, ...children) {
  const element = document.createElement(tag);
  element.className = className;
  element.append(...children);
  return element;
}

function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const use = document.createElementNS(svg.namespaceURI, "use");
  svg.setAttribute("aria-hidden", "true");
  use.setAttribute("href", "/static/assets/icons.svg#" + name);
  svg.append(use);
  return svg;
}
document.querySelectorAll("[data-icon]").forEach((i) => i.replaceWith(icon(i.dataset.icon)));

function button(label, action, style = "", symbol = "") {
  const btn = node("button", style, label);
  btn.onclick = action;
  if (symbol) btn.prepend(icon(symbol));
  return btn;
}

function iconButton(label, name, action) {
  const btn = button("", action, "", name);
  btn.title = label;
  btn.setAttribute("aria-label", label);
  return btn;
}

function tile(area) {
  const [symbol, color] = areas[area] || ["file-text", ""];
  return node("span", "tile " + color, icon(symbol));
}

function empty(text, symbol = "folder-search") {
  const graphic = icon(symbol);
  if (symbol === "loader-circle") graphic.classList.add("spin");
  return node("div", "empty", graphic, text);
}

function toast(message) {
  clearTimeout(toastTimer);
  $("toast").textContent = message;
  $("toast").hidden = false;
  toastTimer = setTimeout(() => {
    $("toast").hidden = true;
  }, 3800);
}

function modal(title, ...body) {
  $("modal-title").textContent = title;
  $("modal-body").replaceChildren(...body);
  $("modal").showModal();
}
$("close").onclick = () => $("modal").close();

async function api(path, options) {
  const response = await fetch("/api/" + path, options);
  const data = await response.json().catch(() => null);
  if (response.status === 503) throw new Error("No se pudo consultar la base de datos. Vuelve a actualizar.");
  if (response.status === 502)
    throw new Error("La IA local no respondió. Comprueba Ollama y vuelve a intentarlo.");
  if (!response.ok || data == null) {
    throw new Error(typeof data?.detail === "string" ? data.detail : "No se pudo completar la solicitud.");
  }
  return data;
}

function errorMessage(error) {
  return error instanceof TypeError ? "No hay conexión con el servidor. Vuelve a intentarlo." : error.message;
}

async function health() {
  const data = await api("salud").catch(() => null);
  for (const [id, label, ok, info] of [
    ["db", "Base de datos", data?.postgresql === "conectado", "PostgreSQL"],
    ["ai", "IA local", data?.ollama === "disponible", data?.modelo_ia || "Ollama"],
  ]) {
    $(id).className = ok ? "ok" : "offline";
    $(id).textContent = label + (ok ? "" : " sin conexión");
    $(id).title =
      info + (ok ? " disponible" : " · " + (data?.[id === "db" ? "postgresql" : "ollama"] || "sin conexión"));
    $(id).setAttribute("aria-label", $(id).title);
  }
}

$("help").onclick = () => {
  const docs = node("a", "", "Documentación de la API", icon("external-link"));
  docs.href = "/docs";
  docs.target = "_blank";
  modal(
    "Ayuda del despacho",
    node(
      "p",
      "",
      "Busca por nombre, código, número de expediente, abogado o sede. Pulsa / para buscar y Enter para abrir el primer resultado.",
    ),
    node(
      "p",
      "",
      "En Vista previa puedes leer el Word guardado o revisar el borrador de la plantilla. Pulsa Esc para salir del visor ampliado.",
    ),
    node("p", "", "Revisa las conclusiones y recomendaciones de la IA antes de usar el documento."),
    node("p", "", $("db").title, node("br", ""), $("ai").title),
    docs,
  );
};

function setOptions(id, field, label) {
  const select = $(id);
  const previous = select.value;
  const values = [...new Set(records.map((r) => r[field]))].sort();
  select.replaceChildren(new Option(label, ""), ...values.map((v) => new Option(v, v)));
  select.value = values.includes(previous) ? previous : "";
}

async function load(refresh = false, focusCode = "") {
  $("refresh").disabled = true;
  const services = health();
  $("list").replaceChildren(empty("Consultando el registro…", "loader-circle"));
  loadingError = "";
  const [items, catRes] = await Promise.allSettled([api("informes"), api("catalogos")]);
  records = items.value || [];
  if (catRes.status === "fulfilled" && catRes.value) {
    catalog = catRes.value.plantillas || [];
    sedesCatalog = catRes.value.sedes || [];
    responsablesCatalog = catRes.value.responsables || [];
    nextCode = catRes.value.siguiente_codigo || "";
  } else {
    const fallback = await api("plantillas").catch(() => null);
    if (fallback) catalog = fallback;
    else if (items.status === "fulfilled") toast("No se pudo cargar el catálogo de plantillas.");
  }
  if (items.status === "rejected") loadingError = errorMessage(items.reason);
  setOptions("area", "area", "Todas");
  setOptions("location", "sede", "Todas");
  populateIntakeCatalogs();
  renderGallery();
  if (focusCode) selected = focusCode;
  filter(true);
  await services;
  $("refresh").disabled = false;
  if (refresh && !loadingError && catalog.length) toast("Registro actualizado");
}
$("refresh").onclick = () => load(true);

function normalize(value) {
  return value
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");
}

function toggleFilters(open) {
  $("filters").hidden = !open;
  $("filter").setAttribute("aria-expanded", open);
}
$("filter").onclick = () => toggleFilters($("filters").hidden);

function resetFilters() {
  statusFilter = "";
  $("query").value = $("location").value = $("area").value = "";
  $("order").value = "codigo";
  toggleFilters(false);
}

function clearSearch() {
  resetFilters();
  filter();
  $("query").focus();
}

function renderStates(items) {
  const focused = document.activeElement.dataset.state;
  const labels = { "": "Todos" };
  for (const [key, names] of Object.entries(states)) labels[key] = names[1];
  for (const item of items) labels[item.estado] ??= item.estado.toLowerCase();
  if (!(statusFilter in labels)) statusFilter = "";
  $("states").replaceChildren();
  for (const [key, label] of Object.entries(labels)) {
    const count = key ? items.filter((r) => r.estado === key).length : items.length;
    const btn = button(label, () => {
      statusFilter = key;
      filter();
    });
    btn.append(node("span", "", String(count)));
    btn.dataset.state = key;
    btn.setAttribute("aria-pressed", statusFilter === key);
    $("states").append(btn);
    if (key === focused) btn.focus({ preventScroll: true });
  }
}

function filter(force = false) {
  if (page === "templates") {
    $("total").textContent = catalog.length;
    return;
  }
  const terms = $("query").value.trim().split(/\s+/).map(normalize);
  const items = records.filter((r) => {
    if (page === "documents" && !r.generado) return false;
    if ($("area").value && r.area !== $("area").value) return false;
    if ($("location").value && r.sede !== $("location").value) return false;
    const fields = [
      r.codigo,
      r.expediente,
      r.solicitante,
      r.sede,
      r.area,
      r.titulo,
      r.responsable,
      r.plantilla,
    ].map(normalize);
    return terms.every((term) => fields.some((v) => v.includes(term)));
  });
  $("filter").classList.toggle(
    "active",
    Boolean($("area").value || $("location").value || $("order").value !== "codigo"),
  );
  renderStates(items);
  results = items.filter((r) => !statusFilter || r.estado === statusFilter);
  if ($("order").value === "solicitante")
    results.sort((a, b) => a.solicitante.localeCompare(b.solicitante, "es"));
  if ($("order").value === "fecha") {
    const date = (r) => r.fecha_emision.split("/").reverse().join("");
    results.sort((a, b) => date(b).localeCompare(date(a)));
  }
  $("total").textContent = results.length;
  $("result-count").textContent = results.length + " resultados";
  $("list").replaceChildren(...results.map(recordButton));
  $("list").scrollTop = 0;
  if (!results.length) {
    const message =
      loadingError ||
      (page === "documents" && !records.some((r) => r.generado)
        ? "Aún no hay documentos generados."
        : "No se encontraron expedientes.");
    const box = empty(message);
    if (loadingError) box.append(button("Reintentar", () => load(), "link"));
    else if (records.length)
      box.append(button("Ver todos los expedientes", () => changePage("cases"), "link"));
    $("list").append(box);
    $("workspace").classList.remove("show-file");
    selectRecord("");
    return;
  }
  if (force || !results.some((r) => r.codigo === selected)) {
    selectRecord(results.find((r) => r.codigo === selected)?.codigo || results[0].codigo);
  }
}

function recordButton(r) {
  const sub = node("small", "", r.codigo, node("span", "", "·"), r.area);
  const text = node("span", "row-text", node("strong", "", r.solicitante), sub);
  const badge = node("span", "badge " + r.estado, states[r.estado]?.[0] || r.estado);
  const row = button("", () => openRecord(r.codigo), "row");
  row.append(tile(r.area), text, badge, icon("chevron-right"));
  row.dataset.code = r.codigo;
  row.title = r.solicitante + " · " + r.titulo;
  if (r.codigo === selected) row.setAttribute("aria-current", "true");
  return row;
}

$("reset").onclick = clearSearch;
$("query").oninput = () => filter();
for (const id of ["area", "location", "order"]) $(id).onchange = () => filter();
$("query").onkeydown = (event) => {
  if (event.key === "Enter" && results.length) openRecord(results[0].codigo);
  if (event.key === "ArrowDown") $("list").querySelector(".row")?.focus();
};

function openRecord(code) {
  if (code !== selected || !current) selectRecord(code);
  $("workspace").classList.add("show-file");
  if (mobile.matches) {
    $("back").focus();
    window.scrollTo(0, 0);
  }
}

function goBack() {
  $("workspace").classList.remove("show-file");
  $("list").querySelector("[aria-current]")?.focus();
}
$("back").onclick = goBack;

function changePage(next, area = "") {
  page = next;
  const gallery = page === "templates";
  $("gallery").hidden = !gallery;
  $("workspace").hidden = gallery;
  $("intake").hidden = page !== "cases";
  if (page !== "cases") setIntakeOpen(false);
  $("workspace").classList.remove("show-file");
  document.querySelectorAll("nav button").forEach((btn) => {
    if (btn.dataset.page === page) {
      btn.setAttribute("aria-current", "page");
      $("heading").textContent = btn.textContent;
      document.title = btn.textContent + " · El Magistrado";
    } else btn.removeAttribute("aria-current");
  });
  resetFilters();
  if (area) {
    $("area").value = area;
    toggleFilters(true);
  }
  detailRequest?.abort();
  viewRequest?.abort();
  current = null;
  selected = "";
  filter(true);
  window.scrollTo(0, 0);
}
document.querySelectorAll("nav button").forEach((btn) => (btn.onclick = () => changePage(btn.dataset.page)));

function renderGallery() {
  $("gallery").replaceChildren(
    ...catalog.map((template) => {
      const show = button("Ver expedientes", () => changePage("cases", template.area), "link");
      show.append(icon("chevron-right"));
      show.disabled = !records.some((record) => record.area === template.area);
      if (show.disabled) show.textContent = "Sin expedientes asociados";
      return node(
        "article",
        "template card",
        tile(template.area),
        node("h2", "", template.area),
        node("p", "", template.descripcion),
        node("small", "", template.plantilla),
        show,
      );
    }),
  );
  if (!catalog.length) $("gallery").append(empty("No hay plantillas disponibles. Actualiza el catálogo."));
}

async function selectRecord(code) {
  detailRequest?.abort();
  viewRequest?.abort();
  detailRequest = new AbortController();
  const { signal } = detailRequest;
  selected = code;
  current = null;
  $("list")
    .querySelectorAll(".row")
    .forEach((row) => {
      if (row.dataset.code === code) row.setAttribute("aria-current", "true");
      else row.removeAttribute("aria-current");
    });
  $("file").hidden = true;
  $("empty").hidden = false;
  if (!code) {
    $("empty").replaceChildren(icon("folders"), "Selecciona un expediente para ver su ficha.");
    return;
  }
  $("empty").textContent = "Abriendo expediente…";
  try {
    const data = await api("informes/" + encodeURIComponent(code), { signal });
    if (signal.aborted) return;
    const record = records.find((r) => r.codigo === code);
    current = { ...data, generado: record.generado };
    format = current.plantilla;
    draft = !current.generado;
    $("code").textContent = code;
    $("specialty").textContent = current.area;
    $("title").textContent = current.titulo;
    $("city").textContent = current.sede;
    $("date").textContent = current.fecha_emision;
    $("download").href = "/api/" + endpoint("descargar");
    $("download").download = code + ".docx";
    $("empty").hidden = true;
    $("file").hidden = false;
    $("file")
      .getAnimations()
      .forEach((animation) => animation.cancel());
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
      $("file").animate(
        [
          { opacity: 0.5, transform: "translateY(5px)" },
          { opacity: 1, transform: "none" },
        ],
        { duration: 210 },
      );
    }
    updateActions();
    showView(page === "documents" ? "preview" : "summary");
  } catch (err) {
    if (!signal.aborted)
      $("empty").replaceChildren(
        errorMessage(err),
        button("Reintentar", () => selectRecord(code), "link"),
      );
  }
}

function endpoint(action) {
  return "informes/" + encodeURIComponent(selected) + "/" + action;
}

function field(symbol, name, value, extra = "", full = false) {
  const term = node("dt", "", icon(symbol), name);
  const info = node("dd", "", value);
  if (extra) info.append(node("small", "", extra));
  return node("div", full ? "wide" : "", term, info);
}

function summary(r) {
  const main = node(
    "dl",
    "",
    field("user-round", "Solicitante", r.solicitante, "DNI " + r.solicitante_dni),
    field("hash", "Expediente / Kardex", r.expediente),
    field("briefcase-business", "Abogado responsable", r.responsable, r.registro_icap),
    field("landmark", "Sede judicial", r.sede, "Provincia de " + r.provincia),
    field("file-text", "Objeto del informe", r.objeto, "", true),
  );
  const more = node(
    "details",
    "",
    node("summary", "", "Datos adicionales", icon("chevron-down")),
    node(
      "dl",
      "",
      field("map-pin", "Domicilio real", r.solicitante_domicilio),
      field("mail", "Domicilio procesal", r.domicilio_procesal, "Casilla SINOE " + r.casilla_sinoe),
      field("building-2", "Entidad", r.entidad),
      field("contact-round", "Cargo", r.responsable_cargo),
      field("layout-template", "Plantilla asignada", r.plantilla),
    ),
  );
  more.ontoggle = () => {
    if (more.open) more.scrollIntoView({ block: "nearest" });
  };
  return node("div", "summary", main, more);
}

function preview(blocks) {
  const paper = node("div", "paper");
  for (const block of blocks) {
    if (Array.isArray(block)) {
      const table = node("table", "");
      for (const cells of block) table.append(node("tr", "", ...cells.map((cell) => node("td", "", cell))));
      paper.append(table);
    } else {
      paper.append(node(/^I{1,3}\. /.test(block) ? "h3" : "p", "", block));
    }
  }
  let size = 14;
  function zoom(step) {
    size = Math.min(26, Math.max(12, size + step));
    paper.style.fontSize = size + "px";
  }
  const tools = node("div", "preview-tools", node("span", "", draft ? "Borrador" : "Word guardado"));
  if (current.generado) {
    tools.append(
      button(
        draft ? "Ver guardado" : "Ver borrador",
        () => {
          draft = !draft;
          showView("preview");
        },
        "link",
      ),
    );
  }
  const conclusions = [...paper.querySelectorAll("h3")].find((el) => el.textContent.startsWith("II."));
  if (!draft && conclusions) {
    tools.append(
      button(
        "Conclusiones",
        () => {
          conclusions.style.scrollMarginTop = tools.offsetHeight + 12 + "px";
          conclusions.scrollIntoView({ block: "start" });
        },
        "link",
      ),
    );
  }
  tools.append(
    iconButton("Reducir texto", "zoom-out", () => zoom(-2)),
    iconButton("Ampliar texto", "zoom-in", () => zoom(2)),
  );
  return node("div", "preview", tools, paper);
}

async function showView(next) {
  viewRequest?.abort();
  viewRequest = new AbortController();
  const { signal } = viewRequest;
  view = next;
  $("download").hidden = !current.generado || (view === "preview" && draft);
  document
    .querySelectorAll("[data-view]")
    .forEach((btn) => btn.setAttribute("aria-pressed", btn.dataset.view === view));
  const panel = $("content");
  panel.scrollTop = 0;
  if (view === "summary") {
    panel.replaceChildren(summary(current));
    return;
  }
  panel.replaceChildren(empty("Cargando…", "loader-circle"));
  const facts = view === "facts";
  const path = facts
    ? endpoint("antecedentes")
    : endpoint("vista") + (draft ? "?plantilla=" + encodeURIComponent(format) : "");
  try {
    const data = await api(path, { signal, cache: "no-store" });
    if (signal.aborted) return;
    panel.replaceChildren(
      facts
        ? node("div", "facts", node("h3", "", "Antecedentes"), ...data.map((text) => node("p", "", text)))
        : preview(data.bloques),
    );
  } catch (err) {
    if (signal.aborted) return;
    const box = empty(errorMessage(err), "circle-alert");
    box.append(button("Reintentar", () => showView(view), "link"));
    if (!facts && current.generado)
      box.append(
        button(
          draft ? "Ver guardado" : "Ver borrador",
          () => {
            draft = !draft;
            showView("preview");
          },
          "link",
        ),
      );
    panel.replaceChildren(box);
  }
}

document.querySelectorAll("[data-view]").forEach((btn) => (btn.onclick = () => showView(btn.dataset.view)));
function expand() {
  const expanded = document.body.classList.toggle("expanded");
  $("workspace").classList.add("show-file");
  $("expand").title = expanded ? "Reducir" : "Ampliar";
  $("expand").setAttribute("aria-label", $("expand").title);
  $("expand").replaceChildren(icon(expanded ? "minimize-2" : "maximize-2"));
  $("expand").focus({ preventScroll: true });
  window.scrollTo(0, 0);
}
$("expand").onclick = expand;
document.addEventListener("keydown", (e) => {
  if ($("modal").open || $("app-shell").hidden || e.altKey || e.ctrlKey || e.metaKey) return;
  const expanded = document.body.classList.contains("expanded");
  if (e.key === "Escape") {
    if (expanded) expand();
    else if (mobile.matches && $("workspace").classList.contains("show-file")) goBack();
  }
  const typing = ["INPUT", "TEXTAREA", "SELECT"].includes(e.target.tagName);
  if (e.key === "/" && !typing && page !== "templates" && !expanded) {
    e.preventDefault();
    if (mobile.matches) goBack();
    $("query").focus();
  }
});

function formatName() {
  return catalog.find((t) => t.plantilla === format)?.area || current.area;
}

$("choose").onclick = () => {
  const options = node("div", "");
  options.id = "options";
  for (const item of catalog) {
    const option = button("", () => {
      format = item.plantilla;
      draft = true;
      $("modal").close();
      updateActions();
      showView("preview");
      if (mobile.matches && !document.body.classList.contains("expanded")) $("tabs").scrollIntoView();
    });
    const assigned = item.plantilla === current.plantilla ? " · Asignada" : "";
    option.append(
      tile(item.area),
      node("span", "option-text", item.area + assigned, node("small", "", item.plantilla)),
    );
    option.setAttribute("aria-pressed", item.plantilla === format);
    if (item.plantilla === format) option.append(icon("check"));
    options.append(option);
  }
  modal(
    "Seleccionar plantilla",
    node(
      "p",
      "",
      "Revisa el borrador antes de generar el informe. La selección solo se aplica a este documento.",
    ),
    options,
  );
};

function notice(text = "", style = "") {
  $("notice").hidden = !text;
  $("notice").className = style;
  $("notice").textContent = text;
}

function updateActions() {
  if (!current) return;
  $("format").textContent = formatName();
  $("choose").disabled = !catalog.length || generation?.code === selected;
  $("choose").title = catalog.length ? "Seleccionar plantilla" : "Catálogo no disponible";
  $("generate").disabled = Boolean(generation);
  $("generate").replaceChildren(
    icon(generation ? "loader-circle" : "sparkles"),
    generation ? "Generando…" : "Generar con IA",
  );
  if (generation) {
    $("generate").firstChild.classList.add("spin");
    showProgress();
  } else if (format !== current.plantilla) {
    notice("La plantilla es de otra especialidad. Revisa el marco normativo del borrador.");
  } else {
    notice();
  }
}

function showProgress() {
  const seconds = Math.floor((Date.now() - generation.start) / 1000);
  notice("Redactando " + generation.code + " con IA · " + seconds + " s", "busy");
}

$("generate").onclick = () => {
  if (generation || !current) return;
  if (!current.generado && format === current.plantilla) return generate();
  const copy = [node("p", "", "Se generará " + selected + " con la plantilla " + formatName() + ".")];
  if (format !== current.plantilla)
    copy.push(
      node(
        "p",
        "",
        "La especialidad del expediente es " +
          current.area +
          ". Este formato cambia el marco normativo del documento. Verifica que corresponda al caso.",
      ),
    );
  if (current.generado)
    copy.push(
      node(
        "p",
        "",
        "El nuevo Word reemplazará al guardado. Descarga una copia antes de continuar si deseas conservarlo.",
      ),
    );
  const cancel = button("Cancelar", () => $("modal").close(), "outline");
  const confirm = button(
    current.generado ? "Reemplazar Word" : "Generar",
    () => {
      $("modal").close();
      generate();
    },
    "confirm",
  );
  modal("Confirmar generación", ...copy, node("div", "confirm-buttons", cancel, confirm));
  cancel.focus();
};

async function generate() {
  const code = selected;
  const path = endpoint("generar-ia") + "?plantilla=" + encodeURIComponent(format);
  generation = { code, start: Date.now() };
  updateActions();
  const timer = setInterval(showProgress, 1000);
  let result, failure;
  try {
    result = await api(path, { method: "POST" });
  } catch (err) {
    failure = errorMessage(err);
  } finally {
    clearInterval(timer);
    generation = null;
    updateActions();
  }
  if (failure) {
    if (current && code === selected && (!mobile.matches || $("workspace").classList.contains("show-file")))
      notice(failure, "error");
    else toast(code + " · " + failure);
    return;
  }
  const record = records.find((r) => r.codigo === code);
  if (record) record.generado = true;
  if (page === "documents") filter();
  if (current && code === selected) {
    current.generado = true;
    draft = false;
    updateActions();
    showView("preview");
    if (mobile.matches && page !== "templates" && $("workspace").classList.contains("show-file"))
      $("tabs").scrollIntoView();
  }
  toast(code + " generado con " + result.modelo_ia + " en " + result.tiempo_segundos + " s");
}

/* Ingreso de nuevo caso según plantilla */
function todayISO() {
  const now = new Date();
  const offset = now.getTimezoneOffset() * 60000;
  return new Date(now.getTime() - offset).toISOString().slice(0, 10);
}

function setIntakeOpen(open) {
  intakeOpen = open;
  $("intake-manual").hidden = !intakeOpen;
  $("mode-manual").setAttribute("aria-expanded", intakeOpen);
  if (intakeOpen) {
    if (!$("f-fecha").value) $("f-fecha").value = todayISO();
    if (!$("f-codigo").value && nextCode) $("f-codigo").placeholder = nextCode;
    $("manual-error").hidden = true;
    $("f-titulo").focus();
  }
}

$("mode-manual").onclick = () => setIntakeOpen(!intakeOpen);
$("manual-cancel").onclick = () => setIntakeOpen(false);

function defaultResponsableForArea(areaName) {
  const tokens = normalize(areaName);
  const found = responsablesCatalog.find((r) => {
    const cargo = normalize(r.cargo);
    if (tokens.includes("notarial")) return cargo.includes("notarial");
    if (tokens.includes("civil")) return cargo.includes("civil");
    if (tokens.includes("familia")) return cargo.includes("familia");
    if (tokens.includes("penal")) return cargo.includes("penal");
    if (tokens.includes("administrativo") || tokens.includes("laboral"))
      return cargo.includes("administrativo") || cargo.includes("laboral");
    return false;
  });
  return found?.registro_icap || responsablesCatalog[0]?.registro_icap || "";
}

function selectTemplateArea(areaName) {
  selectedTemplateArea = areaName;
  const tpl = catalog.find((t) => t.area === areaName) || catalog[0];
  const meta = TEMPLATE_META[areaName] || TEMPLATE_META.Notarial;
  $("template-picker")
    .querySelectorAll(".tpl-option")
    .forEach((btn) => btn.setAttribute("aria-checked", btn.dataset.area === areaName));
  $("f-exp-label").textContent = meta.expLabel;
  $("f-expediente").placeholder = meta.expPlaceholder;
  $("f-titulo").placeholder = meta.tituloPlaceholder;
  $("f-objeto").placeholder = meta.objetoPlaceholder;
  $("f-antecedentes").placeholder = meta.antecedentesPlaceholder;
  const respDefault = defaultResponsableForArea(areaName);
  if (respDefault && [...$("f-responsable").options].some((o) => o.value === respDefault)) {
    $("f-responsable").value = respDefault;
  }
  $("tpl-guide").replaceChildren(
    node("span", "", "Plantilla: ", node("strong", "", tpl?.plantilla || "01_notarial.docx")),
    node("span", "", "Marco normativo: ", node("strong", "", meta.marco)),
  );
}

function populateIntakeCatalogs() {
  const picker = $("template-picker");
  const list = catalog.length
    ? catalog
    : Object.keys(areas).map((area) => ({ area, plantilla: "" }));
  picker.replaceChildren(
    ...list.map((tpl) => {
      const btn = node(
        "button",
        "tpl-option",
        tile(tpl.area),
        node("span", "", node("strong", "", tpl.area), node("small", "", tpl.plantilla || "Plantilla Word")),
      );
      btn.type = "button";
      btn.role = "radio";
      btn.dataset.area = tpl.area;
      btn.onclick = () => selectTemplateArea(tpl.area);
      return btn;
    }),
  );

  const prevSede = $("f-sede").value;
  $("f-sede").replaceChildren(
    ...sedesCatalog.map((s) => new Option(`${s.nombre} (${s.provincia})`, s.nombre)),
  );
  if (prevSede && sedesCatalog.some((s) => s.nombre === prevSede)) $("f-sede").value = prevSede;

  const prevResp = $("f-responsable").value;
  $("f-responsable").replaceChildren(
    ...responsablesCatalog.map((r) => new Option(`${r.nombres} · ${r.registro_icap}`, r.registro_icap)),
  );
  if (prevResp && responsablesCatalog.some((r) => r.registro_icap === prevResp))
    $("f-responsable").value = prevResp;

  if (nextCode) $("f-codigo").placeholder = `${nextCode} (automático si se deja vacío)`;
  if (!$("f-fecha").value) $("f-fecha").value = todayISO();

  const initialArea = list.some((t) => t.area === selectedTemplateArea)
    ? selectedTemplateArea
    : list[0]?.area || "Notarial";
  selectTemplateArea(initialArea);
}

function clearCaseForm() {
  $("case-form").reset();
  $("f-fecha").value = todayISO();
  $("manual-error").hidden = true;
  selectTemplateArea(selectedTemplateArea);
}
$("manual-clear").onclick = clearCaseForm;

$("fill-example").onclick = () => {
  const meta = TEMPLATE_META[selectedTemplateArea] || TEMPLATE_META.Notarial;
  const ex = meta.ejemplo;
  $("f-codigo").value = "";
  $("f-expediente").value = ex.expediente;
  $("f-fecha").value = todayISO();
  if ([...$("f-sede").options].some((o) => o.value === ex.sede)) $("f-sede").value = ex.sede;
  $("f-titulo").value = ex.titulo;
  $("f-objeto").value = ex.objeto;
  $("f-solicitante").value = ex.solicitante;
  $("f-dni").value = ex.dni;
  $("f-domicilio").value = ex.domicilio;
  $("f-dom-proc").value = ex.domProc;
  $("f-sinoe").value = ex.sinoe;
  $("f-antecedentes").value = ex.antecedentes;
  $("manual-error").hidden = true;
  toast("Ejemplo cargado para la plantilla " + selectedTemplateArea);
};

$("case-form").onsubmit = async (event) => {
  event.preventDefault();
  $("manual-error").hidden = true;
  const tpl = catalog.find((t) => t.area === selectedTemplateArea);
  const payload = {
    codigo: $("f-codigo").value.trim(),
    area: selectedTemplateArea,
    plantilla: tpl?.plantilla || "",
    expediente: $("f-expediente").value.trim(),
    fecha_emision: $("f-fecha").value,
    sede: $("f-sede").value,
    responsable: $("f-responsable").value,
    titulo: $("f-titulo").value.trim(),
    objeto: $("f-objeto").value.trim(),
    solicitante: $("f-solicitante").value.trim(),
    solicitante_dni: $("f-dni").value.trim(),
    solicitante_domicilio: $("f-domicilio").value.trim(),
    domicilio_procesal: $("f-dom-proc").value.trim(),
    casilla_sinoe: $("f-sinoe").value.trim(),
    antecedentes: $("f-antecedentes").value.trim(),
  };

  $("manual-submit").disabled = true;
  try {
    const created = await api("informes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    clearCaseForm();
    setIntakeOpen(false);
    resetFilters();
    await load(false, created.codigo);
    openRecord(created.codigo);
    toast(created.codigo + " registrado en la BD. Listo para generar con IA.");
  } catch (err) {
    $("manual-error").textContent = errorMessage(err);
    $("manual-error").hidden = false;
  } finally {
    $("manual-submit").disabled = false;
  }
};

/* Acceso basico (Login) */
function readSession() {
  try {
    return JSON.parse(sessionStorage.getItem(SESSION_KEY) || "null");
  } catch {
    return null;
  }
}

function enterApp(session) {
  $("login-screen").hidden = true;
  $("app-shell").hidden = false;
  $("session-user").textContent = session.nombre || session.usuario;
  $("session-user").title = `${session.nombre} · ${session.cargo}`;
  $("session-user").hidden = false;
  load();
}

function exitApp() {
  sessionStorage.removeItem(SESSION_KEY);
  document.body.classList.remove("expanded");
  setIntakeOpen(false);
  $("app-shell").hidden = true;
  $("login-screen").hidden = false;
  $("login-form").reset();
  $("login-error").hidden = true;
  $("login-user").focus();
}

$("login-demo").onclick = () => {
  $("login-user").value = "admin";
  $("login-pass").value = "elmagistrado2026";
  $("login-error").hidden = true;
  $("login-submit").focus();
};

$("login-form").onsubmit = async (event) => {
  event.preventDefault();
  $("login-error").hidden = true;
  const usuario = $("login-user").value.trim();
  const password = $("login-pass").value;
  if (!usuario || !password) {
    $("login-error").textContent = "Ingresa tu usuario y contraseña.";
    $("login-error").hidden = false;
    return;
  }
  $("login-submit").disabled = true;
  try {
    const session = await api("auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ usuario, password }),
    });
    sessionStorage.setItem(SESSION_KEY, JSON.stringify(session));
    enterApp(session);
  } catch (err) {
    $("login-error").textContent = errorMessage(err);
    $("login-error").hidden = false;
  } finally {
    $("login-submit").disabled = false;
  }
};

$("logout").onclick = () => {
  exitApp();
  toast("Sesión cerrada");
};

const existingSession = readSession();
if (existingSession?.autenticado) {
  enterApp(existingSession);
} else {
  $("login-user").focus();
}
