/* ==========================================================================
   US02 — Update a student record.
   PUT /api/students/{id} · adds an "Edit" action to the US01 table through a hook.
   ========================================================================== */
(function () {
  "use strict";

  const { api, icon, esc, toast, openModal, go, studentActions } = window.SMS;

  /* The students table renders every hook registered here, so this module can
     add its action without editing the US01 file. */
  studentActions.push((student) => `
    <button class="btn btn-ghost btn-sm" type="button"
            data-edit-student='${esc(JSON.stringify(student))}'>${icon("edit")} Edit</button>`);

  function form(student) {
    return `<div class="form-grid">
      <div class="field" data-field="student_no">
        <label for="edit_student_no">Student number</label>
        <input class="input" id="edit_student_no" name="student_no" value="${esc(student.student_no)}" autocomplete="off">
        <span class="error"></span>
      </div>
      <div class="field" data-field="year">
        <label for="edit_year">Year</label>
        <select class="select" id="edit_year" name="year">
          ${[1, 2, 3, 4, 5].map((year) =>
            `<option value="${year}" ${student.year === year ? "selected" : ""}>${year}</option>`).join("")}
        </select><span class="error"></span>
      </div>
      <div class="field" data-field="first_name">
        <label for="edit_first_name">First name</label>
        <input class="input" id="edit_first_name" name="first_name" value="${esc(student.first_name)}">
        <span class="error"></span>
      </div>
      <div class="field" data-field="last_name">
        <label for="edit_last_name">Last name</label>
        <input class="input" id="edit_last_name" name="last_name" value="${esc(student.last_name)}">
        <span class="error"></span>
      </div>
      <div class="field full" data-field="email">
        <label for="edit_email">University email</label>
        <input class="input" id="edit_email" name="email" value="${esc(student.email)}">
        <span class="error"></span>
      </div>
      <div class="field full" data-field="program">
        <label for="edit_program">Programme</label>
        <select class="select" id="edit_program" name="program">
          ${["Software Engineering", "Computer Science", "Information Systems"].map((program) =>
            `<option ${student.program === program ? "selected" : ""}>${program}</option>`).join("")}
        </select><span class="error"></span>
      </div>
    </div>`;
  }

  window.addEventListener("student:edit", (event) => {
    const student = event.detail;
    openModal({
      title: `Edit ${student.first_name} ${student.last_name}`,
      subtitle: `US02 · student record ${student.student_no}`,
      submitLabel: "Save changes",
      body: form(student),
      onSubmit: async (formElement) => {
        const payload = Object.fromEntries(new FormData(formElement));
        payload.year = Number(payload.year);
        const result = await api(`/api/students/${student.id}`, { method: "PUT", body: payload });
        toast(`${result.student.first_name} ${result.student.last_name} updated.`);
        go("students");
      },
    });
  });
})();
