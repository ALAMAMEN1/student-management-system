/* ==========================================================================
   US05 — Course management.
   GET/POST /api/courses · PUT/DELETE /api/courses/{id}
   ========================================================================== */
(function () {
  "use strict";

  const { api, icon, esc, scoreBadge, empty, toast, openModal, confirmDialog, go } = window.SMS;

  function row(course) {
    return `<tr>
      <td class="mono">${esc(course.code)}</td>
      <td><div class="cell-main">${esc(course.title)}</div>
          <div class="cell-sub">${course.grade_count} grade(s) recorded</div></td>
      <td><span class="badge navy">${course.credits} credits</span></td>
      <td>${esc(course.teacher)}</td>
      <td><span class="badge teal">${esc(course.semester)}</span></td>
      <td>${course.grade_count ? scoreBadge(course.average) : '<span class="badge">—</span>'}</td>
      <td style="text-align:right;white-space:nowrap">
        <button class="btn btn-ghost btn-sm" data-edit='${esc(JSON.stringify(course))}' type="button">
          ${icon("edit")} Edit</button>
        <button class="btn btn-danger btn-sm" data-delete="${course.id}" data-title="${esc(course.title)}" type="button">
          ${icon("trash")}</button>
      </td>
    </tr>`;
  }

  function table(courses) {
    if (!courses.length) return empty("No course yet", "Create the first course of the semester.", "book");
    return `<div class="table-wrap"><table class="data">
      <thead><tr><th>Code</th><th>Course</th><th>Credits</th><th>Teacher</th>
        <th>Semester</th><th>Average</th><th style="text-align:right">Actions</th></tr></thead>
      <tbody>${courses.map(row).join("")}</tbody></table></div>`;
  }

  function form(course = {}) {
    return `<div class="form-grid">
      <div class="field" data-field="code">
        <label for="code">Course code</label>
        <input class="input" id="code" name="code" value="${esc(course.code || "")}" placeholder="GL404" autocomplete="off">
        <span class="error"></span>
      </div>
      <div class="field" data-field="credits">
        <label for="credits">Credits</label>
        <select class="select" id="credits" name="credits">
          ${[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((n) =>
            `<option value="${n}" ${course.credits === n ? "selected" : ""}>${n}</option>`).join("")}
        </select><span class="error"></span>
      </div>
      <div class="field full" data-field="title">
        <label for="title">Title</label>
        <input class="input" id="title" name="title" value="${esc(course.title || "")}" placeholder="Software Project Management">
        <span class="error"></span>
      </div>
      <div class="field full" data-field="teacher">
        <label for="teacher">Teacher</label>
        <input class="input" id="teacher" name="teacher" value="${esc(course.teacher || "")}" placeholder="Dr. Ouaar Hanane">
        <span class="error"></span>
      </div>
      <div class="field full" data-field="semester">
        <label for="semester">Semester</label>
        <select class="select" id="semester" name="semester">
          <option value="S1" ${course.semester === "S1" ? "selected" : ""}>S1</option>
          <option value="S2" ${course.semester === "S2" ? "selected" : ""}>S2</option>
        </select><span class="error"></span>
      </div>
    </div>`;
  }

  function openEditor(course = null) {
    openModal({
      title: course ? `Edit ${course.code}` : "New course",
      subtitle: course ? "US05 · update the course description" : "US05 · a course code is unique",
      submitLabel: course ? "Save changes" : "Create course",
      body: form(course || {}),
      onSubmit: async (formElement) => {
        const payload = Object.fromEntries(new FormData(formElement));
        payload.credits = Number(payload.credits);
        if (course) await api(`/api/courses/${course.id}`, { method: "PUT", body: payload });
        else await api("/api/courses", { method: "POST", body: payload });
        toast(course ? "Course updated." : "Course created.");
        go("courses");
      },
    });
  }

  async function render(container) {
    const data = await api("/api/courses");
    const credits = data.courses.reduce((sum, course) => sum + course.credits, 0);
    container.innerHTML = `
      <div class="toolbar">
        <span class="badge navy">${data.total} courses</span>
        <span class="badge">${credits} credits in the catalogue</span>
        <div class="spacer"></div>
        <button class="btn btn-primary" id="new-course" type="button">${icon("plus")} New course</button>
      </div>
      <article class="card">${table(data.courses)}</article>`;

    container.querySelector("#new-course").addEventListener("click", () => openEditor());
    container.querySelectorAll("[data-edit]").forEach((button) =>
      button.addEventListener("click", () => openEditor(JSON.parse(button.dataset.edit))));
    container.querySelectorAll("[data-delete]").forEach((button) =>
      button.addEventListener("click", () => {
        confirmDialog({
          title: "Delete this course?",
          message: `“${button.dataset.title}” will be removed from the catalogue.`,
          onConfirm: async () => {
            await api(`/api/courses/${button.dataset.delete}`, { method: "DELETE" });
            toast("Course deleted.");
            go("courses");
          },
        });
      }));
  }

  window.SMS.registerView({
    id: "courses",
    label: "Courses",
    title: "Courses",
    subtitle: "Course catalogue and credit weights (US05)",
    icon: "book",
    order: 30,
    render,
  });
})();
