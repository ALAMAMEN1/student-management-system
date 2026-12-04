/* ==========================================================================
   US03 — Grade entry.
   GET/POST /api/grades · DELETE /api/grades/{id}
   ========================================================================== */
(function () {
  "use strict";

  const { api, icon, esc, fmtDate, scoreBadge, empty, toast, openModal, confirmDialog, go } = window.SMS;

  function table(grades) {
    if (!grades.length) return empty("No grade recorded", "Record the first grade of the semester.", "grade");
    return `<div class="table-wrap"><table class="data">
      <thead><tr><th>Student</th><th>Course</th><th>Semester</th><th>Score</th>
        <th>Recorded</th><th style="text-align:right">Actions</th></tr></thead>
      <tbody>${grades.map((grade) => `<tr>
        <td><div class="cell-main">${esc(grade.student)}</div>
            <div class="cell-sub mono">${esc(grade.student_no)}</div></td>
        <td><div class="cell-main">${esc(grade.course)}</div>
            <div class="cell-sub mono">${esc(grade.course_code)} · ${grade.credits} credits</div></td>
        <td><span class="badge navy">${esc(grade.semester)}</span></td>
        <td>${scoreBadge(grade.score)}</td>
        <td class="cell-sub">${fmtDate(grade.created_at)}</td>
        <td style="text-align:right">
          <button class="btn btn-danger btn-sm" data-delete="${grade.id}" type="button">${icon("trash")} Remove</button>
        </td>
      </tr>`).join("")}</tbody></table></div>`;
  }

  async function openEntry() {
    const [studentData, courseData] = await Promise.all([
      api("/api/students"),
      api("/api/courses"),
    ]);
    const options = (items, value, label) => items.map((item) =>
      `<option value="${item.id}">${esc(label(item))}</option>`).join("");

    openModal({
      title: "Record a grade",
      subtitle: "US03 · one grade per student and per course",
      submitLabel: "Record grade",
      body: `<div class="form-grid">
        <div class="field full" data-field="student_id">
          <label for="student_id">Student</label>
          <select class="select" id="student_id" name="student_id">
            <option value="">— choose a student —</option>
            ${options(studentData.students, "id", (student) =>
              `${student.last_name} ${student.first_name} · ${student.student_no}`)}
          </select><span class="error"></span>
        </div>
        <div class="field full" data-field="course_id">
          <label for="course_id">Course</label>
          <select class="select" id="course_id" name="course_id">
            <option value="">— choose a course —</option>
            ${options(courseData.courses, "id", (course) =>
              `${course.code} — ${course.title} (${course.credits} credits)`)}
          </select><span class="error"></span>
        </div>
        <div class="field" data-field="score">
          <label for="score">Score (0 – 20)</label>
          <input class="input" id="score" name="score" type="number" min="0" max="20" step="0.25"
                 placeholder="14.50" inputmode="decimal"><span class="error"></span>
        </div>
        <div class="field" data-field="semester">
          <label for="semester">Semester</label>
          <select class="select" id="semester" name="semester">
            <option value="S1" selected>S1</option><option value="S2">S2</option>
          </select><span class="error"></span>
        </div>
      </div>`,
      onSubmit: async (form) => {
        const payload = Object.fromEntries(new FormData(form));
        payload.student_id = Number(payload.student_id) || null;
        payload.course_id = Number(payload.course_id) || null;
        payload.score = payload.score === "" ? null : Number(payload.score);
        await api("/api/grades", { method: "POST", body: payload });
        toast("Grade recorded.");
        go("grades");
      },
    });
  }

  async function render(container) {
    const data = await api("/api/grades?limit=40");
    const average = data.grades.length
      ? (data.grades.reduce((sum, grade) => sum + Number(grade.score), 0) / data.grades.length)
      : 0;

    container.innerHTML = `
      <div class="toolbar">
        <span class="badge navy">${data.total} grades</span>
        <span class="badge">Average of the last ${data.total}: ${average.toFixed(2)} / 20</span>
        <div class="spacer"></div>
        <button class="btn btn-primary" id="new-grade" type="button">${icon("plus")} Record a grade</button>
      </div>
      <article class="card">${table(data.grades)}</article>`;

    container.querySelector("#new-grade").addEventListener("click", () =>
      openEntry().catch((error) => toast(error.message, "error")));

    container.querySelectorAll("[data-delete]").forEach((button) =>
      button.addEventListener("click", () => {
        confirmDialog({
          title: "Remove this grade?",
          message: "The student will no longer have a result for this course.",
          onConfirm: async () => {
            await api(`/api/grades/${button.dataset.delete}`, { method: "DELETE" });
            toast("Grade removed.");
            go("grades");
          },
        });
      }));
  }

  window.SMS.registerView({
    id: "grades",
    label: "Grades",
    title: "Grades",
    subtitle: "Grade entry and recent results (US03)",
    icon: "grade",
    order: 40,
    render,
  });
})();
