/* ==========================================================================
   core.js — application shell: API client, router, modal, toasts, helpers.
   Every feature script calls SMS.registerView(...) and is rendered by this file.
   ========================================================================== */
(function () {
  "use strict";

  const ICONS = {
    dashboard: '<rect x="3" y="3" width="7.5" height="7.5" rx="1.6"/><rect x="13.5" y="3" width="7.5" height="7.5" rx="1.6"/><rect x="3" y="13.5" width="7.5" height="7.5" rx="1.6"/><rect x="13.5" y="13.5" width="7.5" height="7.5" rx="1.6"/>',
    students: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    book: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z"/>',
    grade: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6"/><path d="m9 15 2 2 4-4"/>',
    transcript: '<path d="M22 10 12 5 2 10l10 5 10-5Z"/><path d="M6 12v5c0 1.7 2.7 3 6 3s6-1.3 6-3v-5"/><path d="M22 10v6"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    trash: '<path d="M3 6h18"/><path d="M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6M14 11v6"/>',
    close: '<path d="M18 6 6 18M6 6l12 12"/>',
    check: '<path d="M20 6 9 17l-5-5"/>',
    alert: '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4M12 17h.01"/>',
    award: '<circle cx="12" cy="8" r="6"/><path d="M15.5 13 17 22l-5-3-5 3 1.5-9"/>',
    chart: '<path d="M3 3v18h18"/><path d="M7 15v3M12 10v8M17 6v12"/>',
    users: '<circle cx="9" cy="7" r="4"/><path d="M2 21v-2a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v2"/><path d="M17 3.5a4 4 0 0 1 0 7M22 21v-2a4 4 0 0 0-3-3.8"/>',
    arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  };

  const views = [];
  const studentActions = [];   // filled by the US02 module (edit button)
  let renderToken = 0;

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));

  const icon = (name, cls = "") =>
    `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" ` +
    `stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ""}</svg>`;

  const initials = (name) => String(name || "?").trim().split(/\s+/).slice(0, 2)
    .map((part) => part[0] || "").join("").toUpperCase();

  const fmtDate = (iso) => {
    if (!iso) return "—";
    const date = new Date(iso);
    return Number.isNaN(date.getTime()) ? "—" :
      date.toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" });
  };

  const scoreClass = (score) => {
    const value = Number(score);
    if (Number.isNaN(value)) return "";
    if (value >= 16) return "green";
    if (value >= 14) return "teal";
    if (value >= 10) return "gold";
    return "red";
  };

  const scoreBadge = (score) =>
    `<span class="badge ${scoreClass(score)}">${Number(score).toFixed(2)} / 20</span>`;

  const empty = (title, text, iconName = "search") =>
    `<div class="empty"><div class="empty-icon">${icon(iconName)}</div>` +
    `<h3>${esc(title)}</h3><p>${esc(text)}</p></div>`;

  const alertBox = (message) =>
    `<div class="alert">${icon("alert")}<div>${esc(message)}</div></div>`;

  /* ------------------------------------------------------------------ API */
  async function api(path, options = {}) {
    const { method = "GET", body } = options;
    const response = await fetch(path, {
      method,
      headers: body ? { "Content-Type": "application/json" } : {},
      body: body ? JSON.stringify(body) : undefined,
    });
    let data = null;
    try { data = await response.json(); } catch (_) { /* empty body */ }
    if (!response.ok) {
      const error = new Error((data && data.error) || `Request failed (HTTP ${response.status})`);
      error.status = response.status;
      error.field = data && data.field;
      throw error;
    }
    return data;
  }

  /* ---------------------------------------------------------------- toasts */
  function toast(message, type = "success") {
    const root = $("#toast-root");
    const node = document.createElement("div");
    node.className = `toast ${type}`;
    node.innerHTML = `${icon(type === "error" ? "alert" : "check")}<span>${esc(message)}</span>`;
    root.appendChild(node);
    setTimeout(() => {
      node.style.transition = "opacity .25s ease, transform .25s ease";
      node.style.opacity = "0";
      node.style.transform = "translateX(12px)";
      setTimeout(() => node.remove(), 260);
    }, 3400);
  }

  /* ----------------------------------------------------------------- modal */
  let lastFocused = null;

  function openModal({ title, subtitle = "", body = "", submitLabel = "Save", onSubmit = null,
                       cancelLabel = "Cancel", width = null, hideSubmit = false }) {
    closeModal(true);
    lastFocused = document.activeElement;
    const root = $("#modal-root");
    root.innerHTML = `
      <div class="modal-backdrop" data-close="1"></div>
      <section class="modal" role="dialog" aria-modal="true" aria-label="${esc(title)}"
               ${width ? `style="width:${width}"` : ""}>
        <header class="modal-head">
          <div><h2>${esc(title)}</h2>${subtitle ? `<p>${esc(subtitle)}</p>` : ""}</div>
          <button type="button" class="icon-btn" data-close="1" aria-label="Close">${icon("close")}</button>
        </header>
        <div class="modal-body">
          <form id="modal-form" novalidate>
            ${body}
            <div class="form-actions">
              <button type="button" class="btn btn-ghost" data-close="1">${esc(cancelLabel)}</button>
              ${hideSubmit ? "" : `<button type="submit" class="btn btn-primary">${esc(submitLabel)}</button>`}
            </div>
          </form>
        </div>
      </section>`;
    root.classList.add("open");
    document.body.style.overflow = "hidden";

    root.querySelectorAll("[data-close]").forEach((node) =>
      node.addEventListener("click", () => closeModal()));

    const form = $("#modal-form", root);
    const submit = form.querySelector('button[type="submit"]');
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearErrors(form);
      if (!onSubmit) return;
      if (submit) { submit.disabled = true; submit.dataset.label = submit.textContent; submit.textContent = "Saving…"; }
      try {
        const keepOpen = await onSubmit(form);
        if (keepOpen !== false) closeModal();
      } catch (error) {
        if (error.field && form.elements[error.field]) {
          showError(form, error.field, error.message);
        } else {
          toast(error.message || "Something went wrong.", "error");
        }
      } finally {
        if (submit) { submit.disabled = false; submit.textContent = submit.dataset.label || "Save"; }
      }
    });

    setTimeout(() => {
      const first = form.querySelector("input, select, textarea");
      if (first) first.focus({ preventScroll: true });
    }, 40);
    return form;
  }

  function closeModal(silent = false) {
    const root = $("#modal-root");
    if (!root.classList.contains("open")) return;
    root.classList.remove("open");
    root.innerHTML = "";
    document.body.style.overflow = "";
    if (!silent && lastFocused) lastFocused.focus();
  }

  function clearErrors(form) {
    $$(".field.invalid", form).forEach((field) => field.classList.remove("invalid"));
    $$(".field .error", form).forEach((error) => { error.textContent = ""; });
  }

  function showError(form, field, message) {
    const wrapper = form.querySelector(`[data-field="${field}"]`);
    if (wrapper) {
      wrapper.classList.add("invalid");
      const slot = wrapper.querySelector(".error");
      if (slot) slot.textContent = message;
      const input = wrapper.querySelector("input, select, textarea");
      if (input) input.focus();
    } else {
      toast(message, "error");
    }
  }

  function confirmDialog({ title, message, confirmLabel = "Delete", onConfirm }) {
    openModal({
      title,
      subtitle: "This action cannot be undone.",
      body: `<p style="font-size:13px;color:#5b6b7b">${esc(message)}</p>`,
      submitLabel: confirmLabel,
      onSubmit: onConfirm,
    });
  }

  /* ----------------------------------------------------------------- router */
  function registerView(view) {
    views.push(view);
    views.sort((a, b) => (a.order || 0) - (b.order || 0));
  }

  function buildNav() {
    const nav = $("#nav");
    nav.innerHTML = views.map((view) =>
      `<button class="nav-link" data-view="${view.id}" type="button">
         ${icon(view.icon || "dashboard")}<span>${esc(view.label)}</span>
       </button>`).join("");
    nav.addEventListener("click", (event) => {
      const button = event.target.closest("[data-view]");
      if (!button) return;
      go(button.dataset.view);
    });
  }

  function go(id) {
    if (location.hash === `#/${id}`) renderRoute();
    else location.hash = `#/${id}`;
  }

  async function renderRoute() {
    const id = (location.hash || "").replace(/^#\/?/, "") || (views[0] && views[0].id);
    const view = views.find((candidate) => candidate.id === id) || views[0];
    if (!view) return;
    const token = ++renderToken;

    $$("#nav .nav-link").forEach((link) =>
      link.classList.toggle("active", link.dataset.view === view.id));
    $("#view-title").textContent = view.title || view.label;
    $("#view-subtitle").textContent = view.subtitle || "";
    document.title = `${view.title || view.label} · Student MS`;

    const container = $("#view");
    container.innerHTML = `<div class="skeleton" style="height:110px;margin-bottom:18px"></div>
      <div class="skeleton" style="height:260px"></div>`;
    try {
      const output = await view.render(container);
      if (token !== renderToken) return;
      if (typeof output === "string") container.innerHTML = output;
    } catch (error) {
      if (token !== renderToken) return;
      container.innerHTML = `<div class="card"><div class="card-body">${alertBox(
        error.message || "Unable to load this screen.")}</div></div>`;
    }
    if (typeof view.afterRender === "function") view.afterRender(container);
  }

  /* ------------------------------------------------------------------- boot */
  function boot() {
    // ?static=1 disables entry animations so documentation screenshots are sharp.
    if (location.search.includes("static=1")) {
      document.body.classList.add("no-anim");
      const style = document.createElement("style");
      style.textContent = "*,*::before,*::after{animation:none!important;transition:none!important}";
      document.head.appendChild(style);
    }
    buildNav();
    const today = $("#today");
    if (today) {
      today.textContent = new Date().toLocaleDateString("en-GB",
        { weekday: "short", day: "2-digit", month: "short", year: "numeric" });
    }
    window.addEventListener("hashchange", renderRoute);
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") closeModal();
    });
    renderRoute();
  }

  window.SMS = {
    api, icon, esc, initials, fmtDate, scoreClass, scoreBadge, empty, alertBox,
    toast, openModal, closeModal, showError, confirmDialog,
    registerView, go, studentActions,
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
