/* «Improved presentation»: explained, selectable edits to the teacher's own .pptx. */
const IMPROVE_I18N = {
  ru: {
    title: "Презентация с улучшениями",
    intro: "Коуч предложит точечные правки к вашей же презентации по итогам разбора. Вы сами выбираете, какие принять.",
    button: "Сделать презентацию с улучшениями",
    pptxOnly: "Улучшенная презентация доступна, если разбор сделан по файлу PPTX.",
    loading: "Коуч готовит правки по вашим слайдам…",
    learn: "Посмотрите, что изменилось и почему — попробуйте сами внести похожую правку в следующий урок.",
    slide: "Слайд",
    newAfter: "Новый слайд после слайда",
    newStart: "Новый слайд в начале",
    types: { rewrite_text: "Переписать текст", trim_text: "Сократить текст", add_slide_after: "Добавить слайд", add_speaker_notes: "Подсказка в заметках" },
    targets: { title: "заголовок", body: "основной текст" },
    notes: "В заметках докладчика:",
    why: "Почему:",
    summary: "Добавить в конец слайд «Что изменено и почему»",
    download: "Скачать улучшенную версию",
    regenerate: "Предложить другие правки",
    after: "Готово! Проведите урок по новой версии, а потом загрузите её снова — во вкладке «Мои уроки и прогресс» сравните «Было → Стало».",
    demo: "Демо-режим: правки собраны по вашей презентации без ИИ.",
    reupload: "Исходный файл этого разбора не сохранился. Загрузите тот же .pptx ещё раз, чтобы получить правки.",
    reuploadBtn: "Загрузить .pptx",
    tagNote: "Изменённые и новые слайды помечены зелёной меткой «CoTeach», подсказки — в заметках с префиксом «CoTeach:».",
    noneChecked: "Выберите хотя бы одну правку.",
    errors: {
      pptx_only: "Эта функция работает только с презентациями PPTX.",
      pptx_reupload: "Загрузите исходный .pptx ещё раз.",
      pptx_not_pptx: "Это не похоже на файл PowerPoint (.pptx).",
      pptx_too_large: "Файл больше 20 МБ.",
      pptx_unreadable: "Не удалось прочитать презентацию.",
      pptx_no_slides: "В презентации нет слайдов.",
      pptx_regen_limit: "Лимит новых вариантов правок для этого урока исчерпан.",
      pptx_no_edits: "Выберите хотя бы одну правку.",
      pptx_plan_missing: "Сначала получите список правок.",
      generic: "Не получилось. Попробуйте ещё раз.",
    },
  },
  kk: {
    title: "Жақсартылған презентация",
    intro: "Коуч талдау қорытындысы бойынша өз презентацияңызға нақты түзетулер ұсынады. Қайсысын қабылдауды өзіңіз таңдайсыз.",
    button: "Жақсартылған презентация жасау",
    pptxOnly: "Жақсартылған презентация талдау PPTX файлы бойынша жасалса қолжетімді.",
    loading: "Коуч слайдтарыңызға түзетулер дайындап жатыр…",
    learn: "Не өзгергенін және неге екенін қараңыз — келесі сабақта осындай түзетуді өзіңіз енгізіп көріңіз.",
    slide: "Слайд",
    newAfter: "Мына слайдтан кейін жаңа слайд:",
    newStart: "Басында жаңа слайд",
    types: { rewrite_text: "Мәтінді қайта жазу", trim_text: "Мәтінді қысқарту", add_slide_after: "Слайд қосу", add_speaker_notes: "Жазбадағы кеңес" },
    targets: { title: "тақырып", body: "негізгі мәтін" },
    notes: "Баяндамашы жазбасында:",
    why: "Неге:",
    summary: "Соңына «Не өзгерді және неге» слайдын қосу",
    download: "Жақсартылған нұсқаны жүктеу",
    regenerate: "Басқа түзетулер ұсыну",
    after: "Дайын! Сабақты жаңа нұсқамен өткізіп, оны қайта жүктеңіз — «Сабақтарым және прогресс» бөлімінде «Бұрын → Қазір» салыстырыңыз.",
    demo: "Демо режим: түзетулер презентацияңыз бойынша ЖИ-сіз құрылды.",
    reupload: "Бұл талдаудың бастапқы файлы сақталмаған. Түзетулер алу үшін сол .pptx файлын қайта жүктеңіз.",
    reuploadBtn: ".pptx жүктеу",
    tagNote: "Өзгерген және жаңа слайдтар жасыл «CoTeach» белгісімен белгіленген, кеңестер — «CoTeach:» префиксімен жазбаларда.",
    noneChecked: "Кемінде бір түзетуді таңдаңыз.",
    errors: {
      pptx_only: "Бұл функция тек PPTX презентацияларымен жұмыс істейді.",
      pptx_reupload: "Бастапқы .pptx файлын қайта жүктеңіз.",
      pptx_not_pptx: "Бұл PowerPoint (.pptx) файлына ұқсамайды.",
      pptx_too_large: "Файл 20 МБ-тан үлкен.",
      pptx_unreadable: "Презентацияны оқу мүмкін болмады.",
      pptx_no_slides: "Презентацияда слайд жоқ.",
      pptx_regen_limit: "Бұл сабақ үшін жаңа түзетулер лимиті таусылды.",
      pptx_no_edits: "Кемінде бір түзетуді таңдаңыз.",
      pptx_plan_missing: "Алдымен түзетулер тізімін алыңыз.",
      generic: "Сәтсіз болды. Қайта көріңіз.",
    },
  },
  en: {
    title: "Improved presentation",
    intro: "The coach suggests targeted edits to your own deck based on the review. You choose which ones to keep.",
    button: "Make an improved presentation",
    pptxOnly: "The improved presentation is available when the review was made from a PPTX file.",
    loading: "The coach is preparing edits for your slides…",
    learn: "See what changed and why — then try making a similar edit yourself in your next lesson.",
    slide: "Slide",
    newAfter: "New slide after slide",
    newStart: "New slide at the start",
    types: { rewrite_text: "Rewrite text", trim_text: "Trim text", add_slide_after: "Add slide", add_speaker_notes: "Speaker-notes hint" },
    targets: { title: "title", body: "body text" },
    notes: "In speaker notes:",
    why: "Why:",
    summary: "Add a final “What changed and why” slide",
    download: "Download improved version",
    regenerate: "Suggest different edits",
    after: "Done! Teach with the new version, then upload it again — compare Before → After under “My lessons & progress”.",
    demo: "Demo mode: edits were built from your deck without AI.",
    reupload: "The original file for this review was not kept. Upload the same .pptx again to get edits.",
    reuploadBtn: "Upload .pptx",
    tagNote: "Edited and new slides carry a small green “CoTeach” tag; hints are in speaker notes prefixed “CoTeach:”.",
    noneChecked: "Select at least one edit.",
    errors: {
      pptx_only: "This feature works with PPTX presentations only.",
      pptx_reupload: "Upload the original .pptx again.",
      pptx_not_pptx: "This does not look like a PowerPoint (.pptx) file.",
      pptx_too_large: "The file is larger than 20 MB.",
      pptx_unreadable: "Could not read the presentation.",
      pptx_no_slides: "The presentation has no slides.",
      pptx_regen_limit: "No more new edit suggestions for this lesson.",
      pptx_no_edits: "Select at least one edit.",
      pptx_plan_missing: "Get the list of edits first.",
      generic: "Something went wrong. Please try again.",
    },
  },
};

const improveState = { labels: null, plan: null, lessonId: null };

function it() {
  const lang = (typeof upgradeLang === "function" && upgradeLang()) || "ru";
  return IMPROVE_I18N[lang] || IMPROVE_I18N.ru;
}

function improveLang() {
  return (typeof upgradeLang === "function" && upgradeLang()) || "ru";
}

function improveEsc(value) {
  return typeof esc === "function" ? esc(value) : String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

async function improveLabels() {
  if (improveState.labels) return improveState.labels;
  try {
    const res = await fetch("/api/rubric");
    const rows = res.ok ? await res.json() : [];
    improveState.labels = Object.fromEntries(rows.map((row) => [row.id, row]));
  } catch (err) {
    improveState.labels = {};
  }
  return improveState.labels;
}

function improveErrorText(detail) {
  const pack = it();
  if (typeof detail === "string" && pack.errors[detail]) return pack.errors[detail];
  if (typeof detail === "string" && detail.length < 300) return detail;
  return pack.errors.generic;
}

function isPptxResult(result) {
  return Boolean(result && result.filename && /\.pptx$/i.test(result.filename));
}

function mountImprovePptx(result, tools) {
  const id = result && (result.id || result.analysis_id);
  const host = tools && tools.querySelector(".lesson-tools-card");
  if (!id || !host) return;
  const pack = it();
  improveState.lessonId = id;
  improveState.plan = null;
  const section = document.createElement("section");
  section.id = "improve-pptx";
  section.className = "improve-pptx";
  if (!isPptxResult(result)) {
    section.innerHTML = `<p class="improve-hint"><i data-lucide="presentation"></i> ${improveEsc(pack.pptxOnly)}</p>`;
  } else {
    section.innerHTML = `
      <h2 class="card-heading"><i data-lucide="presentation"></i> ${improveEsc(pack.title)}</h2>
      <p class="audio-explainer">${improveEsc(pack.intro)}</p>
      <button type="button" class="btn primary" id="improve-pptx-start"><i data-lucide="wand-sparkles"></i> ${improveEsc(pack.button)}</button>
      <div id="improve-pptx-body" aria-live="polite"></div>
      <p id="improve-pptx-error" class="error hidden" role="alert"></p>
    `;
  }
  const chat = host.querySelector(".lesson-chat");
  host.insertBefore(section, chat || null);
  section.querySelector("#improve-pptx-start")?.addEventListener("click", () => startImprove(id));
  if (typeof refreshIcons === "function") refreshIcons();
}

function improveError(detail) {
  const box = document.getElementById("improve-pptx-error");
  if (!box) return;
  if (!detail) { box.classList.add("hidden"); box.textContent = ""; return; }
  box.textContent = improveErrorText(detail);
  box.classList.remove("hidden");
}

async function startImprove(id, regenerate = false) {
  const pack = it();
  const body = document.getElementById("improve-pptx-body");
  const start = document.getElementById("improve-pptx-start");
  improveError(null);
  if (!body) return;
  if (start) start.disabled = true;
  body.innerHTML = `<p class="muted improve-loading">${improveEsc(pack.loading)}</p>`;
  try {
    const statusRes = await fetch(`/api/lessons/${id}/improve-pptx`);
    const status = statusRes.ok ? await statusRes.json() : null;
    if (status && !status.has_file) {
      renderReupload(id);
      return;
    }
    const res = await fetch(`/api/lessons/${id}/improve-pptx/plan`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CoTeach-Request": "1" },
      body: JSON.stringify({ language: improveLang(), regenerate }),
    });
    const data = await res.json().catch(() => ({}));
    if (res.status === 409 && data.detail === "pptx_reupload") { renderReupload(id); return; }
    if (!res.ok) throw new Error(data.detail || "generic");
    improveState.plan = data;
    await renderImprovePlan(id, data);
    if (start) start.classList.add("hidden");
  } catch (err) {
    body.innerHTML = "";
    improveError(err.message);
  } finally {
    if (start) start.disabled = false;
  }
}

function renderReupload(id) {
  const pack = it();
  const body = document.getElementById("improve-pptx-body");
  body.innerHTML = `
    <div class="improve-reupload">
      <p>${improveEsc(pack.reupload)}</p>
      <label class="btn ghost"><i data-lucide="upload"></i> ${improveEsc(pack.reuploadBtn)}
        <input type="file" id="improve-pptx-file" accept=".pptx,application/vnd.openxmlformats-officedocument.presentationml.presentation" class="sr-only">
      </label>
    </div>`;
  body.querySelector("#improve-pptx-file").addEventListener("change", async (event) => {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    const form = new FormData();
    form.append("file", file);
    try {
      const res = await fetch(`/api/lessons/${id}/improve-pptx/file`, { method: "POST", body: form, headers: { "X-CoTeach-Request": "1" } });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || "generic");
      startImprove(id);
    } catch (err) {
      improveError(err.message);
    }
  });
  if (typeof refreshIcons === "function") refreshIcons();
}

function editPreview(edit, pack) {
  if (edit.type === "add_slide_after" && edit.new_slide) {
    const bullets = (edit.new_slide.bullets || []).map((b) => `<li>${improveEsc(b)}</li>`).join("");
    return `<div class="improve-preview"><strong>${improveEsc(edit.new_slide.title || "")}</strong>${bullets ? `<ul>${bullets}</ul>` : ""}</div>`;
  }
  if (edit.type === "add_speaker_notes") return "";
  const target = pack.targets[edit.target] || "";
  const lines = String(edit.new_text || "").split("\n").map((l) => improveEsc(l)).join("<br>");
  return `<div class="improve-preview"><span class="muted">${improveEsc(target)}:</span><br>${lines}</div>`;
}

async function renderImprovePlan(id, plan) {
  const pack = it();
  const labels = await improveLabels();
  const lang = improveLang();
  const body = document.getElementById("improve-pptx-body");
  const outline = Object.fromEntries((plan.outline || []).map((row) => [row.slide_index, row.title]));
  const groups = [];
  const byKey = {};
  (plan.edits || []).forEach((edit) => {
    const isNew = edit.type === "add_slide_after";
    const key = `${edit.slide_index}${isNew ? "+" : ""}`;
    if (!byKey[key]) {
      let heading;
      if (isNew) heading = edit.slide_index ? `${pack.newAfter} ${edit.slide_index}` : pack.newStart;
      else heading = `${pack.slide} ${edit.slide_index}${outline[edit.slide_index] ? ` · ${outline[edit.slide_index]}` : ""}`;
      byKey[key] = { key, order: edit.slide_index + (isNew ? 0.5 : 0), heading, edits: [] };
      groups.push(byKey[key]);
    }
    byKey[key].edits.push(edit);
  });
  groups.sort((a, b) => a.order - b.order);
  const items = groups.map((group) => `
    <div class="improve-group">
      <h3>${improveEsc(group.heading)}</h3>
      ${group.edits.map((edit) => {
        const label = labels[edit.criterion_id] ? (labels[edit.criterion_id][lang] || labels[edit.criterion_id].en) : "";
        return `
        <label class="improve-edit">
          <input type="checkbox" data-edit-id="${improveEsc(edit.edit_id)}" ${edit.default_checked === false ? "" : "checked"}>
          <div>
            <div class="improve-edit-head"><strong>${improveEsc(pack.types[edit.type] || edit.type)}</strong>${label ? `<span class="criterion-badge">${improveEsc(label)}</span>` : ""}</div>
            ${editPreview(edit, pack)}
            ${edit.notes_hint ? `<p class="improve-notes"><span>${improveEsc(pack.notes)}</span> ${improveEsc(edit.notes_hint)}</p>` : ""}
            ${edit.why ? `<p class="improve-why"><span>${improveEsc(pack.why)}</span> ${improveEsc(edit.why)}</p>` : ""}
          </div>
        </label>`;
      }).join("")}
    </div>`).join("");
  const canRegen = (plan.generations || 0) < 5;
  body.innerHTML = `
    <p class="improve-learn"><i data-lucide="lightbulb"></i> ${improveEsc(pack.learn)}</p>
    ${plan.is_demo ? `<p class="muted">${improveEsc(pack.demo)}</p>` : ""}
    <div class="improve-list">${items}</div>
    <label class="improve-edit improve-summary">
      <input type="checkbox" id="improve-pptx-summary" checked>
      <div><strong>${improveEsc(pack.summary)}</strong></div>
    </label>
    <p class="muted improve-tagnote">${improveEsc(pack.tagNote)}</p>
    <div class="export-row">
      <button type="button" class="btn primary" id="improve-pptx-download"><i data-lucide="download"></i> ${improveEsc(pack.download)}</button>
      ${canRegen ? `<button type="button" class="btn ghost" id="improve-pptx-regen"><i data-lucide="refresh-cw"></i> ${improveEsc(pack.regenerate)}</button>` : ""}
    </div>
    <p id="improve-pptx-after" class="improve-after hidden"></p>
  `;
  body.querySelector("#improve-pptx-download").addEventListener("click", (event) => downloadImproved(id, event.currentTarget));
  body.querySelector("#improve-pptx-regen")?.addEventListener("click", () => startImprove(id, true));
  if (typeof refreshIcons === "function") refreshIcons();
}

async function downloadImproved(id, btn) {
  const pack = it();
  const ids = Array.from(document.querySelectorAll("#improve-pptx [data-edit-id]:checked")).map((el) => el.getAttribute("data-edit-id"));
  improveError(null);
  if (!ids.length) { improveError("pptx_no_edits"); return; }
  if (btn) btn.disabled = true;
  try {
    const res = await fetch(`/api/lessons/${id}/improve-pptx/apply`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CoTeach-Request": "1" },
      body: JSON.stringify({ edit_ids: ids, include_summary: Boolean(document.getElementById("improve-pptx-summary")?.checked), language: improveLang() }),
    });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data.detail || "generic");
    }
    const blob = await res.blob();
    const header = res.headers.get("content-disposition") || "";
    const star = header.match(/filename\*=UTF-8''([^;]+)/i);
    const plain = header.match(/filename="([^"]+)"/);
    const name = star ? decodeURIComponent(star[1]) : (plain ? plain[1] : "presentation_CoTeach.pptx");
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = name;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    const after = document.getElementById("improve-pptx-after");
    if (after) { after.textContent = pack.after; after.classList.remove("hidden"); }
  } catch (err) {
    improveError(err.message);
  } finally {
    if (btn) btn.disabled = false;
  }
}
