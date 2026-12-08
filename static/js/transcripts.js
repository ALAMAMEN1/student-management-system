/* ==========================================================================
   US04 — Student transcript.
   GET /api/transcripts/{student_id}
   ========================================================================== */
(function () {
  "use strict";

  const { api, icon, esc, initials, scoreBadge, empty, toast } = window.SMS;

  const MENTION_TONE = {
    Excellent: "green", "Very good": "teal", Good: "navy", Pass: "gold", Fail: "red",
  };

  async function load(host, studentId) {
    if (!studentId) {
      host.innerHTML = empty("Choose a student", "Select a student to display the transcript.", "students");
      return;
    }
    const data = await api(`/api/transcripts/${studentId}`);
    const student = data.student;
    const pct = data.average ? Math.max(0, Math.min(100, data.average * 5)) : 0;

    const body = data.grades.length
      ? `<div class="table-wrap"><table class="data">
          <thead><tr><th>Code</th><th>Course</th><th>Credits</th><th>Score</th>
            <th>Weighted points</th><th>Semester</th></tr></thead>
          <tbody>${data.grades.map((grade) => `<tr>
            <td class="mono">${esc(grade.course_code)}</td>
            <td><div class="cell-main">${esc(grade.course)}</div>
                <div class="cell-sub">${esc(grade.teacher)}</div></td>
            <td><span class="badge">${grade.credits}</span></td>
            <td>${scoreBadge(grade.score)}</td>
            <td class="mono">${(grade.score * grade.credits).toFixed(2)}</td>
            <td><span class="badge navy">${esc(grade.semester)}</span></td>
          </tr>`).join("")}</tbody>
          <tfoot><tr>
            <td colspan="2"><strong>Total</strong></td>
            <td><span class="badge navy">${data.credits}</span></td>
            <td colspan="3" class="cell-sub">Weighted average = Σ(score × credits) / Σ(credits)</td>
          </tr></tfoot>
        </table></div>`
      : empty("No grade yet", "This student has not been graded in the current semester.", "grade");

    host.innerHTML = `
      <article class="card transcript" id="transcript-print">
        <div class="transcript-head">
          <div style="display:flex;align-items:center;gap:13px">
            <span class="avatar-lg">${esc(initials(student.first_name + " " + student.last_name))}</span>
            <div>
              <h2>${esc(student.first_name)} ${esc(student.last_name)}</h2>
              <p class="mono">${esc(student.student_no)}</p>
              <p class="cell-sub">${esc(student.program)} · Year ${student.year} · ${esc(student.email)}</p>
            </div>
          </div>
          <div class="transcript-score">
            <div class="gpa-ring" style="--pct:${pct}">
              <div><strong>${data.average === null ? "—" : data.average.toFixed(2)}</strong><small>/ 20</small></div>
            </div>
            <span class="badge ${MENTION_TONE[data.mention] || "navy"}">${esc(data.mention)}</span>
            <span class="cell-sub">${data.credits} credits earned</span>
          </div>
        </div>
        ${body}
        <div class="transcript-foot">
          <span>Academic year 2026 / 2027 · Semester S1</span>
          <span>Issued by the Student Management System</span>
        </div>
      </article>`;
  }

  async function render(container) {
    const data = await api("/api/students");
    if (!data.students.length) {
      container.innerHTML = empty("No student", "Register a student first.", "students");
      return;
    }
    container.innerHTML = `
      <div class="toolbar">
        <div class="field" style="min-width:320px">
          <select class="select" id="transcript-student">
            ${data.students.map((student) => `<option value="${student.id}">
              ${esc(student.first_name)} ${esc(student.last_name)} — ${esc(student.student_no)}
            </option>`).join("")}
          </select>
        </div>
        <div class="spacer"></div>
        <button class="btn btn-ghost" id="print-transcript" type="button">${icon("transcript")} Print transcript</button>
      </div>
      <div id="transcript-host"><div class="skeleton" style="height:260px"></div></div>`;

    const select = container.querySelector("#transcript-student");
    const host = container.querySelector("#transcript-host");
    const refresh = () => load(host, Number(select.value)).catch((error) => toast(error.message, "error"));
    select.addEventListener("change", refresh);
    container.querySelector("#print-transcript").addEventListener("click", () => window.print());
    await refresh();
  }

  window.SMS.registerView({
    id: "transcripts",
    label: "Transcripts",
    title: "Transcripts",
    subtitle: "Per-student results and weighted average (US04)",
    icon: "transcript",
    order: 50,
    render,
  });
})();
