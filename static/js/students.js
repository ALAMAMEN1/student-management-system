/* ==========================================================================
   US01 — Student registration and records.
   GET /api/students · POST /api/students
   ========================================================================== */
(function () {
  "use strict";

  const { api, icon, esc, initials, scoreBadge, empty, toast, openModal, studentActions, go } = window.SMS;

  function actionsCell(student) {
    const extra = studentActions.map((render) => render(student)).join("");
    return `<td style="text-align:right;white-space:nowrap">${extra || '<span class="cell-sub">—</span>'}</td>`;
  }

  function row(student) {
    return `<tr>
      <td>
        <div style="display:flex;align-items:center;gap:9px">
          <span class="avatar-sm">${esc(initials(student.first_name + " " + student.last_name))}</span>
          <div><div class="cell-main">${esc(student.first_name)} ${esc(student.last_name)}</div>
               <div class="cell-sub">${esc(student.email)}</div></div>
        </div>
      </td>
      <td class="mono">${esc(student.student_no)}</td>
      <td>${esc(student.program)}<div class="cell-sub">Year ${student.year}</div></td>
      <td>${student.grade_count ? scoreBadge(student.average) : '<span class="badge">No grade</span>'}</td>
      ${actionsCell(student)}
    </tr>`;
  }

  function table(students) {
    if (!students.length) {
      return empty("No student found", "Try another name or register a new student.", "students");
    }
    return `<div class="table-wrap"><table class="data">
      <thead><tr>
        <th>Student</th><th>Number</th><th>Programme</th><th>Average</th><th style="text-align:right">Actions</th>
      </tr></thead>
      <tbody>${students.map(row).join("")}</tbody>
    </table></div>`;
  }

  function bindTable(container) {
    container.querySelectorAll("[data-edit-student]").forEach((button) => {
      button.addEventListener("click", () => {
        const student = JSON.parse(button.dataset.editStudent);
        window.dispatchEvent(new CustomEvent("student:edit", { detail: student }));
      });
    });
  }

  async function refresh(container, keyword) {
    const query = keyword ? `?q=${encodeURIComponent(keyword)}` : "";
    const data = await api("/api/students" + query);
    const host = container.querySelector("#student-table");
    host.innerHTML = table(data.students);
    const count = container.querySelector("#student-count");
    if (count) count.textContent = `${data.total} record${data.total === 1 ? "" : "s"}`;
    bindTable(container);
    if (keyword && !data.students.length) {
      host.innerHTML = empty("No match", `Nothing matches “${keyword}”.`, "search");
    }
  }

  function openCreate() {
    openModal({
      title: "Register a student",
      subtitle: "US01 · the student number and the email address must be unique",
      submitLabel: "Register student",
      body: `<div class="form-grid">
        <div class="field" data-field="student_no">
          <label for="student_no">Student number</label>
          <input class="input" id="student_no" name="student_no" placeholder="202335269999" autocomplete="off">
          <span class="error"></span>
        </div>
        <div class="field" data-field="year">
          <label for="year">Year</label>
          <select class="select" id="year" name="year">
            <option value="1">1st year</option><option value="2">2nd year</option>
            <option value="3">3rd year</option><option value="4" selected>4th year</option>
            <option value="5">5th year</option>
          </select><span class="error"></span>
        </div>
        <div class="field" data-field="first_name">
          <label for="first_name">First name</label>
          <input class="input" id="first_name" name="first_name" placeholder="Karim"><span class="error"></span>
        </div>
        <div class="field" data-field="last_name">
          <label for="last_name">Last name</label>
          <input class="input" id="last_name" name="last_name" placeholder="Zeroual"><span class="error"></span>
        </div>
        <div class="field full" data-field="email">
          <label for="email">University email</label>
          <input class="input" id="email" name="email" placeholder="karim.zeroual@univ-biskra.dz">
          <span class="hint">Used as the student's contact address.</span><span class="error"></span>
        </div>
        <div class="field full" data-field="program">
          <label for="program">Programme</label>
          <select class="select" id="program" name="program">
            <option>Software Engineering</option>
            <option>Computer Science</option>
            <option>Information Systems</option>
          </select><span class="error"></span>
        </div>
      </div>`,
      onSubmit: async (form) => {
        const payload = Object.fromEntries(new FormData(form));
        payload.year = Number(payload.year);
        const result = await api("/api/students", { method: "POST", body: payload });
        toast(`${result.student.first_name} ${result.student.last_name} registered.`);
        go("students");
      },
    });
  }

  async function render(container) {
    const data = await api("/api/students");
    container.innerHTML = `
      <div class="toolbar">
        <div class="search-box">
          ${icon("search")}
          <input id="student-search" type="search" placeholder="Search by name, number or email…" autocomplete="off">
        </div>
        <span class="badge" id="student-count">${data.total} records</span>
        <div class="spacer"></div>
        <button class="btn btn-primary" id="new-student" type="button">${icon("plus")} Register student</button>
      </div>
      <article class="card"><div id="student-table">${table(data.students)}</div></article>`;

    container.querySelector("#new-student").addEventListener("click", openCreate);
    const input = container.querySelector("#student-search");
    let timer = null;
    input.addEventListener("input", () => {
      clearTimeout(timer);
      timer = setTimeout(() => refresh(container, input.value.trim()).catch(
        (error) => toast(error.message, "error")), 250);
    });
    bindTable(container);
  }

  window.SMS.registerView({
    id: "students",
    label: "Students",
    title: "Students",
    subtitle: "Registration, records and averages (US01)",
    icon: "students",
    order: 20,
    render,
    afterRender: bindTable,
  });
})();
