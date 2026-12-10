const statusDbPill = document.getElementById("status-db-pill");
const statusDbText = document.getElementById("status-db-text");
const statusIaPill = document.getElementById("status-ia-pill");
const statusIaText = document.getElementById("status-ia-text");

const searchForm = document.getElementById("search-form");
const codigoInput = document.getElementById("codigo-input");
const btnBuscar = document.getElementById("btn-buscar");
const btnGenerar = document.getElementById("btn-generar");
const btnRecargar = document.getElementById("btn-recargar");

const progressBox = document.getElementById("progress-box");
const progressLabel = document.getElementById("progress-label");
const progressTimer = document.getElementById("progress-timer");
const feedbackBox = document.getElementById("feedback-box");
const informesTbody = document.getElementById("informes-tbody");

const previewEmpty = document.getElementById("preview-empty");
const previewContent = document.getElementById("preview-content");
const previewBadge = document.getElementById("preview-badge");

const iaResultCard = document.getElementById("ia-result-card");
const iaMetaSubtitle = document.getElementById("ia-meta-subtitle");
const iaConclusionesList = document.getElementById("ia-conclusiones-list");
const iaRecomendacionesList = document.getElementById("ia-recomendaciones-list");
const btnDescargarDocx = document.getElementById("btn-descargar-docx");

let codigoSeleccionado = "";
let intervaloCronometro = null;

function mostrarMensaje(tipo, texto) {
  feedbackBox.className = `feedback ${tipo}`;
  feedbackBox.textContent = texto;
}

function ocultarMensaje() {
  feedbackBox.className = "feedback hidden";
  feedbackBox.textContent = "";
}

function iniciarProgreso(codigo) {
  let segundos = 0;
  progressLabel.textContent = `Redactando Conclusiones y Recomendaciones para ${codigo} con Qwen3-1.7B...`;
  progressTimer.textContent = "0 s";
  progressBox.classList.remove("hidden");

  intervaloCronometro = setInterval(() => {
    segundos += 1;
    progressTimer.textContent = `${segundos} s`;
  }, 1000);
}

function detenerProgreso() {
  if (intervaloCronometro) {
    clearInterval(intervaloCronometro);
    intervaloCronometro = null;
  }
  progressBox.classList.add("hidden");
}

async function verificarSalud() {
  try {
    const res = await fetch("/api/salud");
    const data = await res.json();

    if (res.ok && data.postgresql === "conectado") {
      statusDbPill.className = "status-pill status-ok";
      statusDbText.textContent = "PostgreSQL conectado";
    } else {
      statusDbPill.className = "status-pill status-error";
      statusDbText.textContent = "PostgreSQL sin conexion";
    }

    if (res.ok && data.ollama === "disponible") {
      statusIaPill.className = "status-pill status-ok";
      statusIaText.textContent = `${data.modelo_ia} disponible`;
    } else {
      statusIaPill.className = "status-pill status-error";
      statusIaText.textContent = `${data.modelo_ia}: ${data.ollama || "sin conexion"}`;
    }
  } catch {
    statusDbPill.className = "status-pill status-error";
    statusDbText.textContent = "Servidor inactivo";
    statusIaPill.className = "status-pill status-error";
    statusIaText.textContent = "IA no disponible";
  }
}

async function cargarListado() {
  informesTbody.innerHTML =
    '<tr><td colspan="5" class="table-empty">Cargando registros...</td></tr>';

  try {
    const res = await fetch("/api/informes");
    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || "No se pudo consultar PostgreSQL.");
    }

    if (!data.length) {
      informesTbody.innerHTML =
        '<tr><td colspan="5" class="table-empty">No hay informes registrados.</td></tr>';
      return;
    }

    informesTbody.innerHTML = "";
    data.forEach((item) => {
      const tr = document.createElement("tr");
      tr.dataset.codigo = item.codigo;
      if (item.codigo === codigoSeleccionado) {
        tr.classList.add("selected");
      }

      const badgeClass = item.estado === "LISTO" ? "badge-ok" : "badge-warn";
      tr.innerHTML = `
        <td class="mono"><strong>${item.codigo}</strong></td>
        <td>
          ${item.area}
          <span class="sub-cell mono">${item.plantilla}</span>
        </td>
        <td>${item.sede}</td>
        <td>${item.solicitante}</td>
        <td><span class="badge ${badgeClass}">${item.estado}</span></td>
      `;

      tr.addEventListener("click", () => {
        codigoInput.value = item.codigo;
        consultarEncabezado(item.codigo);
      });

      informesTbody.appendChild(tr);
    });
  } catch (err) {
    informesTbody.innerHTML = `<tr><td colspan="5" class="table-empty">${err.message}</td></tr>`;
  }
}

function marcarFilaSeleccionada(codigo) {
  codigoSeleccionado = codigo;
  document.querySelectorAll("#informes-tbody tr").forEach((tr) => {
    tr.classList.toggle("selected", tr.dataset.codigo === codigo);
  });
}

function renderizarVistaPrevia(data) {
  previewEmpty.classList.add("hidden");
  previewContent.classList.remove("hidden");

  const badgeClass = data.estado === "LISTO" ? "badge-ok" : "badge-warn";
  previewBadge.className = `badge ${badgeClass}`;
  previewBadge.textContent = data.estado;

  document.getElementById("p-titulo").textContent = data.titulo;
  document.getElementById("p-codigo").textContent = data.codigo;
  document.getElementById("p-expediente").textContent = data.expediente;
  document.getElementById("p-area").textContent = data.area;
  document.getElementById("p-plantilla").textContent = data.plantilla;
  document.getElementById("p-sede").textContent = `${data.sede} (${data.provincia})`;
  document.getElementById("p-fecha").textContent = data.fecha_emision;
  document.getElementById("p-solicitante").textContent =
    `${data.solicitante} — DNI N.° ${data.solicitante_dni}`;
  document.getElementById("p-domicilio").textContent =
    `${data.solicitante_domicilio} | Procesal: ${data.domicilio_procesal} (SINOE: ${data.casilla_sinoe})`;
  document.getElementById("p-responsable").textContent =
    `${data.responsable} — ${data.responsable_cargo} (${data.registro_icap})`;
  document.getElementById("p-objeto").textContent = data.objeto;
}

function renderizarResultadoIA(data) {
  iaMetaSubtitle.textContent =
    `Expediente ${data.codigo} (${data.area} · ${data.plantilla}) · Modelo ${data.modelo_ia} · ${data.tiempo_segundos} s`;

  iaConclusionesList.innerHTML = "";
  data.conclusiones.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    iaConclusionesList.appendChild(li);
  });

  iaRecomendacionesList.innerHTML = "";
  data.recomendaciones.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    iaRecomendacionesList.appendChild(li);
  });

  btnDescargarDocx.href = data.url_descarga;
  btnDescargarDocx.download = `${data.codigo}.docx`;
  iaResultCard.classList.remove("hidden");
  iaResultCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function consultarEncabezado(codigoRaw) {
  const codigo = codigoRaw.trim().toUpperCase();
  if (!codigo) {
    mostrarMensaje("info", "Ingresa un codigo de informe para consultar.");
    return;
  }

  ocultarMensaje();
  iaResultCard.classList.add("hidden");
  btnBuscar.disabled = true;

  try {
    const res = await fetch(`/api/informes/${encodeURIComponent(codigo)}`);
    const data = await res.json();

    if (!res.ok) {
      previewContent.classList.add("hidden");
      previewEmpty.classList.remove("hidden");
      previewBadge.className = "badge badge-neutral";
      previewBadge.textContent = `HTTP ${res.status}`;
      marcarFilaSeleccionada("");
      mostrarMensaje("error", `Error HTTP ${res.status}: ${data.detail}`);
      return;
    }

    marcarFilaSeleccionada(data.codigo);
    renderizarVistaPrevia(data);
    mostrarMensaje(
      "success",
      `Ficha cargada desde PostgreSQL. Plantilla asignada: ${data.plantilla}.`
    );
  } catch {
    mostrarMensaje("error", "No se pudo conectar con el servidor FastAPI.");
  } finally {
    btnBuscar.disabled = false;
  }
}

async function generarInformeConIA() {
  const codigo = codigoInput.value.trim().toUpperCase();
  if (!codigo) {
    mostrarMensaje("info", "Ingresa o selecciona un codigo de informe antes de generar.");
    return;
  }

  btnBuscar.disabled = true;
  btnGenerar.disabled = true;
  btnGenerar.textContent = "Generando con IA...";
  ocultarMensaje();
  iaResultCard.classList.add("hidden");
  iniciarProgreso(codigo);

  try {
    const res = await fetch(`/api/informes/${encodeURIComponent(codigo)}/generar-ia`, {
      method: "POST",
    });
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      const detalle = data.detail || "No se pudo generar el documento.";
      mostrarMensaje("error", `Error HTTP ${res.status}: ${detalle}`);
      return;
    }

    renderizarResultadoIA(data);
    mostrarMensaje(
      "success",
      `Documento '${data.codigo}.docx' generado con ${data.modelo_ia} en ${data.tiempo_segundos} s. Ya puedes revisarlo o descargarlo.`
    );
  } catch {
    mostrarMensaje("error", "Error de red al comunicarse con el servidor FastAPI.");
  } finally {
    detenerProgreso();
    btnBuscar.disabled = false;
    btnGenerar.disabled = false;
    btnGenerar.textContent = "Generar informe con IA (.docx)";
  }
}

searchForm.addEventListener("submit", (e) => {
  e.preventDefault();
  consultarEncabezado(codigoInput.value);
});

btnGenerar.addEventListener("click", generarInformeConIA);
btnRecargar.addEventListener("click", () => {
  verificarSalud();
  cargarListado();
});

verificarSalud();
cargarListado();
