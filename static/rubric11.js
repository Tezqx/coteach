/* CoTeach rubric v1.1 helpers: honest 1–5 scale, "insufficient data", demo badges,
   descriptor tooltips and the new coaching cards. Shared by app.js, dashboard.js,
   upgrades.js and accounts.js. */
const RUBRIC11_I18N = {
  ru: {
    insufficient: "Недостаточно данных",
    insufficientHint: "Этот критерий нельзя честно увидеть в таком материале, поэтому он не входит в среднее.",
    overall: "Общая оценка",
    noOverall: "Общая оценка не выставлена: в этом материале видно меньше 3 критериев. Профиль по критериям ниже.",
    outOf5: "из 5",
    outOf4: "из 4",
    demo: "Демо",
    sample: "Демо · пример",
    demoHint: "Демо-разбор: его можно открыть, но он не входит в рейтинг, прогресс и сравнение.",
    scope: "Границы анализа",
    source: "Что проанализировано",
    visible: "Видно в материале",
    notVisible: "Не видно в материале",
    mainFocus: "Главный фокус",
    why: "Почему это важно",
    goalLink: "Связь с вашей целью роста",
    microAction: "Микродействие на следующий урок",
    when: "Когда",
    teacherDoes: "Что вы говорите / делаете",
    studentsDo: "Что делают учащиеся",
    rehearsal: "Отрепетируйте перед уроком",
    successCheck: "Как понять, что сработало",
    teacherCheck: "Ваше действие",
    studentCheck: "Свидетельство у учащихся",
    nextAttempt: "Что принести в следующий раз",
    descriptors: "Дескрипторы",
    rubric: "Рубрика (1–5)",
  },
  kk: {
    insufficient: "Дерек жеткіліксіз",
    insufficientHint: "Бұл критерийді мұндай материалдан әділ көру мүмкін емес, сондықтан ол орташа ұпайға кірмейді.",
    overall: "Жалпы баға",
    noOverall: "Жалпы баға қойылмады: бұл материалда 3-тен аз критерий көрінеді. Критерийлер бойынша профиль төменде.",
    outOf5: "5-тен",
    outOf4: "4-тен",
    demo: "Демо",
    sample: "Демо · үлгі",
    demoHint: "Демо-талдау: оны ашуға болады, бірақ ол рейтингке, прогреске және салыстыруға кірмейді.",
    scope: "Талдау шекарасы",
    source: "Не талданды",
    visible: "Материалда көрінеді",
    notVisible: "Материалда көрінбейді",
    mainFocus: "Басты фокус",
    why: "Неліктен маңызды",
    goalLink: "Даму мақсатыңызбен байланыс",
    microAction: "Келесі сабаққа микроәрекет",
    when: "Қашан",
    teacherDoes: "Сіз не айтасыз / істейсіз",
    studentsDo: "Оқушылар не істейді",
    rehearsal: "Сабаққа дейін жаттығыңыз",
    successCheck: "Нәтижені қалай білуге болады",
    teacherCheck: "Сіздің әрекетіңіз",
    studentCheck: "Оқушылардағы дәлел",
    nextAttempt: "Келесі жолы не әкелу керек",
    descriptors: "Дескрипторлар",
    rubric: "Рубрика (1–5)",
  },
  en: {
    insufficient: "Insufficient data",
    insufficientHint: "This criterion cannot be seen fairly in this kind of material, so it is left out of the average.",
    overall: "Overall score",
    noOverall: "No overall score: fewer than 3 criteria are visible in this material. See the criteria profile below.",
    outOf5: "out of 5",
    outOf4: "out of 4",
    demo: "Demo",
    sample: "Demo · sample",
    demoHint: "Demo review: you can open it, but it does not count towards ranking, progress or comparison.",
    scope: "Scope of this analysis",
    source: "What was analysed",
    visible: "Visible in the material",
    notVisible: "Not visible in the material",
    mainFocus: "Main focus",
    why: "Why it matters",
    goalLink: "Link to your growth goal",
    microAction: "Micro-action for the next lesson",
    when: "When",
    teacherDoes: "What you say / do",
    studentsDo: "What learners do",
    rehearsal: "Rehearse before the lesson",
    successCheck: "How to know it worked",
    teacherCheck: "Your action",
    studentCheck: "Learner evidence",
    nextAttempt: "What to bring next time",
    descriptors: "Descriptors",
    rubric: "Rubric (1–5)",
  },
};

const rubric11State = { criteria: null, loading: null };

function r11Lang() {
  return (typeof state !== "undefined" && state.lang) || localStorage.getItem("coteach.lang") || "ru";
}

function r11() {
  return RUBRIC11_I18N[r11Lang()] || RUBRIC11_I18N.ru;
}

function r11Esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
}

/* Stored rubric average (1–4) → honest 1–5 scale: 1 + 4 × (S − 1) / 3. */
function score5(value) {
  if (value == null || value === "" || Number.isNaN(Number(value))) return null;
  const v = Number(value);
  if (v < 1 || v > 4) return null;
  return Math.round((1 + 4 * (v - 1) / 3) * 10) / 10;
}

function formatScore5Value(value) {
  if (value == null || Number.isNaN(Number(value))) return "—";
  const lang = r11Lang();
  return Number(value).toLocaleString(lang === "kk" ? "kk-KZ" : lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
}

function isDemoRow(row) {
  return Boolean(row && (row.is_demo || row.source_mode === "demo" || row.source_mode === "sample"));
}

function demoBadgeHtml(row) {
  if (!isDemoRow(row)) return "";
  const i = r11();
  const label = row.source_mode === "sample" ? i.sample : i.demo;
  return `<span class="demo-badge" title="${r11Esc(i.demoHint)}">${r11Esc(label)}</span>`;
}

function loadRubricMeta() {
  if (rubric11State.criteria) return Promise.resolve(rubric11State.criteria);
  if (!rubric11State.loading) {
    rubric11State.loading = fetch("/api/rubric")
      .then((res) => (res.ok ? res.json() : []))
      .then((items) => {
        rubric11State.criteria = {};
        (items || []).forEach((item) => { rubric11State.criteria[item.id] = item; });
        return rubric11State.criteria;
      })
      .catch(() => ({}));
  }
  return rubric11State.loading;
}

function rubricTooltip(id) {
  const item = rubric11State.criteria && rubric11State.criteria[id];
  if (!item || !item.descriptors) return "";
  const lang = r11Lang();
  return ["1", "2", "3", "4"].map((n) => `${formatScore5Value(score5(Number(n)))}: ${(item.descriptors[n] || {})[lang] || (item.descriptors[n] || {}).ru || ""}`).join("\n");
}

function storedScoreClass(value) {
  const n = Number(value);
  if (!Number.isInteger(n) || n < 1 || n > 4) return "";
  return `s${n}`;
}

function formatCriterionScore(value) {
  const shown = score5(value);
  return shown == null ? null : formatScore5Value(shown);
}

function showBusyStatus(el, message) {
  if (!el) return;
  if (message) {
    let text = el.querySelector("#status-text, [data-busy-text]");
    if (!el.querySelector(":scope > .spinner") || !text) {
      el.innerHTML = `<span class="spinner" aria-hidden="true"></span><span data-busy-text></span>`;
      text = el.querySelector("[data-busy-text]");
    }
    text.textContent = message;
    el.classList.remove("hidden");
    el.scrollIntoView({ behavior: "smooth", block: "center" });
  } else {
    el.classList.add("hidden");
  }
}

function setBusyButton(btn, message) {
  if (!btn) return;
  if (message) {
    btn.disabled = true;
    btn.classList.add("is-busy");
    btn.innerHTML = `<span class="spinner" aria-hidden="true"></span><span>${r11Esc(message)}</span>`;
  } else {
    btn.disabled = false;
    btn.classList.remove("is-busy");
  }
}

function rubricItemHtml(item) {
  const i = r11();
  const na = item.score == null || item.status === "insufficient_data";
  const tip = rubricTooltip(item.id);
  const details = tip
    ? `<details class="descriptor-details"><summary>${r11Esc(i.descriptors)}</summary><ol>${tip.split("\n").map((line) => `<li>${r11Esc(line.replace(/^[0-9.,\s]+(?:\s*:\s*)/, ""))}</li>`).join("")}</ol></details>`
    : "";
  if (na) {
    return `
    <article class="rubric-item is-na">
      <div class="rubric-head">
        <strong>${r11Esc(item.label || item.id)}</strong>
        <span class="na-badge" title="${r11Esc(i.insufficientHint)}">${r11Esc(i.insufficient)}</span>
      </div>
      <p class="evidence">${r11Esc(item.reason || i.insufficientHint)}</p>
      ${details}
    </article>`;
  }
  return `
    <article class="rubric-item">
      <div class="rubric-head">
        <strong>${r11Esc(item.label || item.id)}</strong>
        <div class="score ${r11Esc(storedScoreClass(item.score))}" title="${r11Esc(tip)}">${r11Esc(formatCriterionScore(item.score))}</div>
      </div>
      <p class="evidence">${r11Esc(item.evidence || "")}</p>
      ${details}
    </article>`;
}

function overallScoreHtml(result) {
  const i = r11();
  const s5 = score5(result.average_score);
  if (s5 == null) return `<span class="no-overall">${r11Esc(i.noOverall)}</span>`;
  return `${r11Esc(i.overall)}: <span class="average">${r11Esc(formatScore5Value(s5))} / 5</span>`;
}

function criterionName(id) {
  const item = rubric11State.criteria && rubric11State.criteria[id];
  const lang = r11Lang();
  return (item && (item[lang] || item.ru)) || id || "";
}

/* v1.1 coaching cards. Old (v1) reviews have none of these fields and render as before. */
function coachingCardsHtml(fb) {
  const i = r11();
  const out = { scope: "", focus: "" };
  const scope = fb.analysis_scope;
  if (scope && (scope.source || (scope.visible || []).length || (scope.not_visible || []).length)) {
    const list = (items) => (items || []).map((v) => `<li>${r11Esc(v)}</li>`).join("");
    out.scope = `
    <article class="card scope-card">
      <h2 class="card-heading"><i data-lucide="scan-search"></i> ${r11Esc(i.scope)}</h2>
      ${scope.source ? `<p class="meta"><strong>${r11Esc(i.source)}:</strong> ${r11Esc(scope.source)}</p>` : ""}
      <div class="scope-cols">
        <section><h3><i data-lucide="eye"></i> ${r11Esc(i.visible)}</h3><ul>${list(scope.visible)}</ul></section>
        <section><h3><i data-lucide="eye-off"></i> ${r11Esc(i.notVisible)}</h3><ul>${list(scope.not_visible)}</ul></section>
      </div>
    </article>`;
  }
  const focus = fb.main_focus;
  const micro = fb.micro_action;
  const check = fb.success_check;
  if (focus || micro || fb.rehearsal || check || fb.next_attempt) {
    out.focus = `
    <article class="card focus-card">
      <h2 class="card-heading"><i data-lucide="crosshair" class="icon-gold"></i> ${r11Esc(i.mainFocus)}${focus && focus.criterion ? `: <span class="focus-name">${r11Esc(criterionName(focus.criterion))}</span>` : ""}</h2>
      ${focus && focus.why ? `<p><strong>${r11Esc(i.why)}:</strong> ${r11Esc(focus.why)}</p>` : ""}
      ${focus && focus.evidence ? `<p class="quote">“${r11Esc(focus.evidence)}”</p>` : ""}
      ${focus && focus.goal_link ? `<p class="goal-link"><i data-lucide="target"></i> <strong>${r11Esc(i.goalLink)}:</strong> ${r11Esc(focus.goal_link)}</p>` : ""}
    </article>
    ${micro && (micro.when || micro.teacher_says_or_does || micro.students_do) ? `
    <article class="card micro-card">
      <h2 class="card-heading"><i data-lucide="zap" class="icon-gold"></i> ${r11Esc(i.microAction)}</h2>
      <ol class="micro-steps">
        ${micro.when ? `<li><span>${r11Esc(i.when)}</span><p>${r11Esc(micro.when)}</p></li>` : ""}
        ${micro.teacher_says_or_does ? `<li><span>${r11Esc(i.teacherDoes)}</span><p>${r11Esc(micro.teacher_says_or_does)}</p></li>` : ""}
        ${micro.students_do ? `<li><span>${r11Esc(i.studentsDo)}</span><p>${r11Esc(micro.students_do)}</p></li>` : ""}
      </ol>
      ${fb.rehearsal ? `<div class="rehearsal"><strong><i data-lucide="mic"></i> ${r11Esc(i.rehearsal)}</strong><p>${r11Esc(fb.rehearsal)}</p></div>` : ""}
    </article>` : (fb.rehearsal ? `<article class="card"><h2 class="card-heading"><i data-lucide="mic"></i> ${r11Esc(i.rehearsal)}</h2><p>${r11Esc(fb.rehearsal)}</p></article>` : "")}
    ${check && (check.teacher_action_check || check.student_evidence_check) || fb.next_attempt ? `
    <article class="card check-card">
      <h2 class="card-heading"><i data-lucide="badge-check"></i> ${r11Esc(i.successCheck)}</h2>
      ${check && check.teacher_action_check ? `<p><strong>${r11Esc(i.teacherCheck)}:</strong> ${r11Esc(check.teacher_action_check)}</p>` : ""}
      ${check && check.student_evidence_check ? `<p><strong>${r11Esc(i.studentCheck)}:</strong> ${r11Esc(check.student_evidence_check)}</p>` : ""}
      ${fb.next_attempt ? `<p class="next-attempt"><i data-lucide="calendar-check"></i> <strong>${r11Esc(i.nextAttempt)}:</strong> ${r11Esc(fb.next_attempt)}</p>` : ""}
    </article>` : ""}`;
  }
  return out;
}

loadRubricMeta();
