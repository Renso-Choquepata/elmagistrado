const statusPill = document.getElementById("status-pill");
const statusText = document.getElementById("status-text");
const searchForm = document.getElementById("search-form");
const codigoInput = document.getElementById("codigo-input");
const btnBuscar = document.getElementById("btn-buscar");
const btnGenerar = document.getElementById("btn-generar");
const btnRecargar = document.getElementById("btn-recargar");
const feedbackBox = document.getElementById("feedback-box");
const informesTbody = document.getElementById("informes-tbody");

const previewEmpty = document.getElementById("preview-empty");
const previewContent = document.getElementById("preview-content");
const previewBadge = document.getElementById("preview-badge");

let codigoSeleccionado = "";

function mostrarMensaje(tipo, texto) {
  feedbackBox.className = `feedback ${tipo}`;
  feedbackBox.textContent = texto;
}

function ocultarMensaje() {
  feedbackBox.className = "feedback hidden";
  feedbackBox.textContent = "";
}

async function verificarSalud() {
  try {
    const res = await fetch("/api/salud");
    const data = await res.json();
    if (res.ok && data.postgresql === "conectado") {
      statusPill.className = "status-pill status-ok";
      statusText.textContent = "PostgreSQL conectado";
    } else {
      statusPill.className = "status-pill status-error";
      statusText.textContent = "PostgreSQL sin conexion";
    }
  } catch {
    statusPill.className = "status-pill status-error";
    statusText.textContent = "Servidor no disponible";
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
  document.getElementById("p-solicitante").textContent = `${data.solicitante} — DNI N.° ${data.solicitante_dni}`;
  document.getElementById("p-domicilio").textContent =
    `${data.solicitante_domicilio} | Procesal: ${data.domicilio_procesal} (SINOE: ${data.casilla_sinoe})`;
  document.getElementById("p-responsable").textContent =
    `${data.responsable} — ${data.responsable_cargo} (${data.registro_icap})`;
  document.getElementById("p-objeto").textContent = data.objeto;
}

async function consultarEncabezado(codigoRaw) {
  const codigo = codigoRaw.trim().toUpperCase();
  if (!codigo) {
    mostrarMensaje("info", "Ingresa un codigo de informe para consultar.");
    return;
  }

  ocultarMensaje();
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
      mostrarMensaje("error", `Error ${res.status}: ${data.detail}`);
      return;
    }

    marcarFilaSeleccionada(data.codigo);
    renderizarVistaPrevia(data);
    mostrarMensaje(
      "success",
      `Encabezado cargado desde PostgreSQL. Plantilla seleccionada: ${data.plantilla}.`
    );
  } catch {
    mostrarMensaje("error", "No se pudo conectar con el servidor FastAPI.");
  } finally {
    btnBuscar.disabled = false;
  }
}

async function generarYDescargar() {
  const codigo = codigoInput.value.trim().toUpperCase();
  if (!codigo) {
    mostrarMensaje("info", "Ingresa o selecciona un codigo de informe antes de generar.");
    return;
  }

  btnGenerar.disabled = true;
  btnGenerar.textContent = "Generando documento...";
  ocultarMensaje();

  try {
    const res = await fetch(`/api/informes/${encodeURIComponent(codigo)}/generar`);

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      const detalle = errData.detail || "No se pudo generar el documento.";
      mostrarMensaje("error", `Error HTTP ${res.status}: ${detalle}`);
      return;
    }

    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${codigo}.docx`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);

    mostrarMensaje(
      "success",
      `Documento '${codigo}.docx' generado y descargado correctamente.`
    );
  } catch {
    mostrarMensaje("error", "Error de red al solicitar la generacion del documento.");
  } finally {
    btnGenerar.disabled = false;
    btnGenerar.textContent = "Generar y descargar .docx";
  }
}

searchForm.addEventListener("submit", (e) => {
  e.preventDefault();
  consultarEncabezado(codigoInput.value);
});

btnGenerar.addEventListener("click", generarYDescargar);
btnRecargar.addEventListener("click", () => {
  verificarSalud();
  cargarListado();
});

// Inicializacion
verificarSalud();
cargarListado();
