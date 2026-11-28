/* ==========================================================================
   dashboard.js — Sprint overview: indicators, ranking and latest grades.
   Uses GET /api/stats (feature "overview").
   ========================================================================== */
(function () {
  "use strict";

  const { api, icon, esc, initials, fmtDate, scoreBadge, empty } = window.SMS;

  function statCard({ label, value, hint, iconName, accent, soft }) {
    return `<article class="stat-card" style="--accent:${accent};--accent-soft:${soft}">
      <div class="stat-top"><span class="stat-icon">${icon(iconName)}</span></div>
      <div class="stat-value">${esc(value)}</div>
      <div class="stat-label">${esc(label)}</div>
      <div class="stat-trend">${esc(hint)}</div>
    </article>`;
  }

  async function render(container) {
    const stats = await api("/api/stats");

    const cards = [
      statCard({ label: "Registered students", value: stats.students, hint: "Across 3 programmes",
                 iconName: "students", accent: "#1f7a8c", soft: "#e3f1f3" }),
      statCard({ label: "Active courses", value: stats.courses, hint: "Semester S1 · 2026/2027",
                 iconName: "book", accent: "#0b2e4f", soft: "#e6edf5" }),
      statCard({ label: "Grades recorded", value: stats.grades, hint: "All courses combined",
                 iconName: "grade", accent: "#8b6d10", soft: "#fbf4dd" }),
      statCard({ label: "General average", value: Number(stats.average).toFixed(2), hint: "Out of 20 · weighted by credits",
                 iconName: "award", accent: "#176b3a", soft: "#e5f4ec" }),
    ].join("");

    const top = stats.top.length
      ? `<div class="rank-list">${stats.top.map((student, index) => `
          <div class="rank-row">
            <span class="rank-no ${index === 0 ? "top" : ""}">${index + 1}</span>
            <span class="avatar-sm">${esc(initials(student.name))}</span>
            <div><div class="rank-name">${esc(student.name)}</div>
                 <div class="rank-sub">${esc(student.program)} · ${student.graded} grade(s)</div></div>
            <span class="badge ${window.SMS.scoreClass(student.average)}">${Number(student.average).toFixed(2)}</span>
          </div>`).join("")}</div>`
      : empty("No ranking yet", "Record a few grades to see the best students.", "award");

    const max = Math.max(1, ...stats.distribution.map((band) => band.total));
    const distribution = stats.distribution.length
      ? `<div class="bars">${stats.distribution.map((band) => {
          const tone = band.band.startsWith("Fail") ? "red" : band.band.startsWith("Very") ? "gold" : "";
          return `<div class="bar-row">
            <span class="bar-label">${esc(band.band.replace(/\s*\(.*\)/, ""))}</span>
            <div class="bar-track"><div class="bar-fill ${tone}" style="width:${(band.total / max) * 100}%"></div></div>
            <span class="bar-value">${band.total}</span>
          </div>`;
        }).join("")}</div>`
      : empty("No data", "Grades will appear here.", "chart");

    const recent = stats.recent.length
      ? `<div class="table-wrap"><table class="data">
          <thead><tr><th>Student</th><th>Course</th><th>Semester</th><th>Score</th><th>Recorded</th></tr></thead>
          <tbody>${stats.recent.map((grade) => `
            <tr>
              <td><div class="cell-main">${esc(grade.student)}</div>
                  <div class="cell-sub mono">${esc(grade.student_no)}</div></td>
              <td><div class="cell-main">${esc(grade.course)}</div>
                  <div class="cell-sub mono">${esc(grade.course_code)}</div></td>
              <td><span class="badge navy">${esc(grade.semester)}</span></td>
              <td>${scoreBadge(grade.score)}</td>
              <td class="cell-sub">${fmtDate(grade.created_at)}</td>
            </tr>`).join("")}</tbody>
        </table></div>`
      : empty("No grades yet", "Use the Grades screen to record the first result.", "grade");

    container.innerHTML = `
      <section class="stat-grid">${cards}</section>
      <section class="grid-2">
        <article class="card">
          <div class="card-head">
            <div><h2>Top performers</h2><p>Average score, weighted by course credits</p></div>
            <span class="badge gold">Sprint 2</span>
          </div>
          <div class="card-body">${top}</div>
        </article>
        <article class="card">
          <div class="card-head"><div><h2>Grade distribution</h2><p>Number of grades per band</p></div></div>
          <div class="card-body">${distribution}</div>
        </article>
      </section>
      <article class="card">
        <div class="card-head">
          <div><h2>Latest grades</h2><p>The six most recent records</p></div>
          <button class="link-btn" type="button" data-goto="grades">Record a grade ${icon("arrow")}</button>
        </div>
        ${recent}
      </article>`;

    const goto = container.querySelector("[data-goto]");
    if (goto) goto.addEventListener("click", () => window.SMS.go(goto.dataset.goto));
  }

  window.SMS.registerView({
    id: "dashboard",
    label: "Dashboard",
    title: "Dashboard",
    subtitle: "Sprint 2 overview — Student Management System",
    icon: "dashboard",
    order: 10,
    render,
  });
})();
