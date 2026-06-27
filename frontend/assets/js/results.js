// results.js — renders the prediction result stored by checker.js.

(function () {
  const container = document.getElementById("resultsContainer");
  const raw = sessionStorage.getItem("medicareai_result");

  if (!raw) {
    renderEmptyState();
    return;
  }

  let data;
  try {
    data = JSON.parse(raw);
  } catch (e) {
    renderEmptyState();
    return;
  }

  renderResult(data);

  function renderEmptyState() {
    container.innerHTML = `
      <div class="no-result-state">
        <h2>No result to show yet</h2>
        <p>Start a new symptom check to see your personalized report here.</p>
        <a href="checker.html" class="btn btn-primary btn-lg">Start Symptom Check →</a>
      </div>
    `;
  }

  function riskClass(level) {
    if (level === "High") return "risk-high";
    if (level === "Moderate") return "risk-moderate";
    return "risk-low";
  }

  function severityDotClass(score) {
    if (score >= 6) return "high";
    if (score >= 3) return "mid";
    return "";
  }

  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
  }

  function renderResult(data) {
    const confidencePct = Math.round(data.confidence * 100);

    const alternatesHtml = data.alternates
      .map(
        (alt) => `
        <div class="alternate-pill">
          Also possible: <strong>${escapeHtml(alt.disease)}</strong> (${Math.round(alt.probability * 100)}%)
        </div>`
      )
      .join("");

    const severityHtml = data.symptom_severity
      .map(
        (item) => `
        <span class="severity-chip">
          <span class="severity-dot ${severityDotClass(item.severity)}">${item.severity}</span>
          ${escapeHtml(item.symptom.replace(/_/g, " ").trim())}
        </span>`
      )
      .join("");

    const unmatchedNote =
      data.unmatched_symptoms.length > 0
        ? `<p class="unmatched-note">Note: ${data.unmatched_symptoms.length} symptom(s) weren't recognized and were excluded: ${data.unmatched_symptoms.join(", ")}.</p>`
        : "";

    const medsHtml = renderGrid(data.medications, "pill");
    const dietHtml = renderGrid(data.diet, "leaf");
    const workoutHtml = renderGrid(data.workout, "activity");
    const precautionsHtml = data.precautions
      .map(
        (p, i) => `
        <div class="precaution-item">
          <span class="precaution-num">${i + 1}</span>
          <span>${escapeHtml(p)}</span>
        </div>`
      )
      .join("");

    container.innerHTML = `
      <div class="result-hero">
        <div class="result-hero-copy">
          <p class="eyebrow">Most likely condition</p>
          <h1 class="result-disease-name">${escapeHtml(data.predicted_disease)}</h1>
          <p class="result-description">${escapeHtml(data.description)}</p>
        </div>
        <div class="result-meta-col">
          <div class="confidence-block">
            <div class="confidence-label">Model confidence</div>
            <div class="confidence-bar-track">
              <div class="confidence-bar-fill" style="width:${confidencePct}%"></div>
            </div>
            <div class="confidence-value">${confidencePct}%</div>
          </div>
          <div class="risk-badge ${riskClass(data.risk_level)}">
            <span class="risk-dot"></span>
            ${data.risk_level} symptom severity
          </div>
        </div>
      </div>

      ${data.alternates.length > 0 ? `<div class="alternates-row">${alternatesHtml}</div>` : ""}

      <div class="symptom-recap">
        <h3>Symptoms considered</h3>
        <div class="severity-row">${severityHtml}</div>
        ${unmatchedNote}
      </div>

      <div class="report-tabs" role="tablist">
        <button class="tab-btn active" data-tab="medications">Medications</button>
        <button class="tab-btn" data-tab="diet">Diet</button>
        <button class="tab-btn" data-tab="precautions">Precautions</button>
        <button class="tab-btn" data-tab="workout">Recovery Routine</button>
      </div>

      <div class="tab-panel active" id="panel-medications">
        ${medsHtml || emptyPanel("No specific medications on file for this condition.")}
      </div>
      <div class="tab-panel" id="panel-diet">
        ${dietHtml || emptyPanel("No specific diet plan on file for this condition.")}
      </div>
      <div class="tab-panel" id="panel-precautions">
        <div class="precaution-list">
          ${precautionsHtml || emptyPanel("No specific precautions on file for this condition.")}
        </div>
      </div>
      <div class="tab-panel" id="panel-workout">
        ${workoutHtml || emptyPanel("No specific recovery routine on file for this condition.")}
      </div>

      <div class="results-actions">
        <a href="checker.html" class="btn btn-primary btn-lg">Check New Symptoms</a>
        <a href="index.html" class="btn btn-ghost btn-lg">Back to Home</a>
      </div>
    `;

    setupTabs();
  }

  function renderGrid(items, iconType) {
    if (!items || items.length === 0) return "";
    const icon = iconFor(iconType);
    return `
      <div class="recommendation-grid">
        ${items
          .map(
            (item) => `
          <div class="recommendation-item">
            <span class="item-icon">${icon}</span>
            <span>${escapeHtml(item)}</span>
          </div>`
          )
          .join("")}
      </div>
    `;
  }

  function emptyPanel(message) {
    return `<p class="text-soft" style="padding: 1.5rem 0;">${message}</p>`;
  }

  function iconFor(type) {
    if (type === "pill") {
      return `<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M4.93 4.93a6 6 0 0 1 8.49 0l5.66 5.66a6 6 0 1 1-8.49 8.49l-5.66-5.66a6 6 0 0 1 0-8.49Z" stroke="currentColor" stroke-width="1.8"/><line x1="9" y1="9" x2="15" y2="15" stroke="currentColor" stroke-width="1.8"/></svg>`;
    }
    if (type === "leaf") {
      return `<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M5 14c0-5 4-9 14-9 0 10-4 14-9 14H5v-5Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>`;
    }
    return `<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M4 17l4-7 4 4 4-9 4 12" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  }

  function setupTabs() {
    const tabs = container.querySelectorAll(".tab-btn");
    tabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        tabs.forEach((t) => t.classList.remove("active"));
        container.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        tab.classList.add("active");
        document.getElementById(`panel-${tab.dataset.tab}`).classList.add("active");
      });
    });
  }
})();
