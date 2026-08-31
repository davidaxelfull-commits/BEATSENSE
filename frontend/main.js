// Referencias principales de la interfaz académica.
const analysisForm = document.querySelector("#analysis-form");
const photoInput = document.querySelector("#photos");
const photoStatus = document.querySelector("#photo-status");
const previewGrid = document.querySelector("#preview-grid");
const agentResult = document.querySelector("#agent-result");
const submitButton = analysisForm.querySelector('button[type="submit"]');

// Dirección local de la API ejecutada con FastAPI.
const API_URL = "http://127.0.0.1:8000/api/analizar-participacion";

let selectedPhotos = [];

function renderEmptyPreviews() {
  previewGrid.innerHTML = Array.from(
    { length: 4 },
    (_, index) => `<div class="preview-slot"><span>Foto ${index + 1}</span></div>`
  ).join("");
}

function showPhotoStatus(message, state = "") {
  photoStatus.textContent = message;
  photoStatus.className = `photo-status ${state}`.trim();
}

// Genera vistas previas locales antes de enviar las imágenes a la API.
photoInput.addEventListener("change", () => {
  const files = Array.from(photoInput.files);
  const areImages = files.every((file) => ["image/jpeg", "image/png"].includes(file.type));

  selectedPhotos = [];
  renderEmptyPreviews();

  if (files.length !== 4) {
    photoInput.value = "";
    showPhotoStatus("Debes seleccionar exactamente 4 fotografías.", "is-error");
    return;
  }

  if (!areImages) {
    photoInput.value = "";
    showPhotoStatus("Solo se permiten fotografías JPG, JPEG o PNG.", "is-error");
    return;
  }

  selectedPhotos = files;
  previewGrid.innerHTML = "";

  files.forEach((file, index) => {
    const slot = document.createElement("div");
    const image = document.createElement("img");
    const label = document.createElement("span");

    slot.className = "preview-slot";
    image.src = URL.createObjectURL(file);
    image.alt = `Vista previa de la fotografía ${index + 1}`;
    image.addEventListener("load", () => URL.revokeObjectURL(image.src), { once: true });
    label.textContent = `Foto ${index + 1}`;

    slot.append(image, label);
    previewGrid.append(slot);
  });

  showPhotoStatus("4 de 4 fotografías seleccionadas", "is-valid");
});

function getErrorMessage(data, status) {
  if (typeof data?.detail === "string") {
    return data.detail;
  }

  if (Array.isArray(data?.detail)) {
    return data.detail.map((error) => error.msg).join(" ");
  }

  return `No fue posible completar el análisis (error ${status}).`;
}

function addResultItem(container, label, value, suffix = "") {
  const item = document.createElement("div");
  const term = document.createElement("dt");
  const description = document.createElement("dd");

  term.textContent = label;
  description.textContent = `${value}${suffix}`;
  item.append(term, description);
  container.append(item);
}

function showAgentResult(result) {
  const summary = document.createElement("div");
  const classification = document.createElement("strong");
  const score = document.createElement("span");
  const details = document.createElement("dl");
  const recommendation = document.createElement("p");

  summary.className = "result-summary";
  classification.textContent = result.clasificacion;
  score.textContent = `${result.puntaje_participacion}/100`;
  summary.append(classification, score);

  details.className = "result-details";
  addResultItem(details, "Evento", result.evento);
  addResultItem(details, "Género", result.genero_musical);
  addResultItem(details, "Imágenes", result.imagenes_analizadas);
  addResultItem(details, "Personas visibles promedio", result.personas_visibles_promedio);
  addResultItem(details, "Cambio visual promedio", result.cambio_visual_promedio, " %");
  addResultItem(details, "Puntaje de presencia", result.puntaje_presencia, "/100");
  addResultItem(details, "Puntaje de actividad", result.puntaje_actividad, "/100");
  addResultItem(details, "Regla aplicada", result.regla_aplicada);

  recommendation.className = "recommendation";
  recommendation.textContent = result.recomendacion;

  agentResult.replaceChildren(summary, details, recommendation);
  agentResult.className = "empty-state is-ready";
}

function showAgentError(message) {
  const error = document.createElement("p");
  error.textContent = message;
  agentResult.replaceChildren(error);
  agentResult.className = "empty-state is-error";
}

// Envía los campos y las cuatro fotografías mediante multipart/form-data.
analysisForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  if (!analysisForm.checkValidity()) {
    analysisForm.reportValidity();
    return;
  }

  if (selectedPhotos.length !== 4) {
    showPhotoStatus("Debes seleccionar exactamente 4 fotografías.", "is-error");
    photoInput.focus();
    return;
  }

  const formData = new FormData();
  formData.append("evento", analysisForm.elements.eventName.value.trim());
  formData.append("tipo_evento", analysisForm.elements.eventType.value);
  formData.append("genero_musical", analysisForm.elements.musicGenre.value.trim());
  formData.append("artista_dj", analysisForm.elements.artist.value.trim());
  formData.append("hora_bloque", analysisForm.elements.blockTime.value);
  formData.append("asistentes_totales", analysisForm.elements.attendees.value);
  selectedPhotos.forEach((photo) => formData.append("imagenes", photo));

  submitButton.disabled = true;
  submitButton.textContent = "Analizando fotografías…";
  agentResult.className = "empty-state is-loading";
  agentResult.innerHTML = "<p>Procesando las cuatro fotografías. Espera un momento…</p>";

  try {
    const response = await fetch(API_URL, { method: "POST", body: formData });
    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(getErrorMessage(data, response.status));
    }

    showAgentResult(data);
  } catch (error) {
    const message = error instanceof TypeError
      ? "No fue posible conectar con la API. Verifica que FastAPI esté iniciado en el puerto 8000."
      : error.message;
    showAgentError(message);
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Analizar participación";
  }
});
