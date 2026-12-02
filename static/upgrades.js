/* Sample lessons, export, comparison, coach chat, and shareable progress card. */
const UPGRADES_I18N = {
  ru: {
    sampleLabel: "Попробовать на примере урока",
    sampleSchool: "Школа: Алгебра, 8 класс · Линейные функции",
    sampleUniversity: "Университет: Алгоритмы, 2 курс · Лекция",
    sampleOnline: "Онлайн-курс: Python для начинающих · Вебинар",
    sampleApplied: "Пример подставлен в форму. Можно сразу нажать «Получить обратную связь».",
    exportPdf: "Скачать PDF",
    exportDocx: "Скачать DOCX",
    exportError: "Не удалось скачать файл. Попробуйте ещё раз.",
    chatTitle: "Спросить коуча по этому уроку",
    chatIntro: "Коуч видит этот разбор и ваш профиль. Спросите, как усилить конкретный приём.",
    chatSend: "Отправить",
    chatPlaceholder: "Например: Как переформулировать задание для более слабых учеников?",
    chatChip1: "Как усилить вовлечённость?",
    chatChip2: "Дай 3 вопроса для класса",
    chatChip3: "Как улучшить тайминг?",
    chatError: "Не удалось отправить вопрос. Попробуйте ещё раз.",
    chatEmpty: "Пока нет сообщений — выберите подсказку или напишите свой вопрос.",
    chatWaiting: "Коуч отвечает… это может занять до минуты",
    you: "Вы",
    coach: "Коуч",
    compareTitle: "Сравнить уроки",
    compareIntro: "Выберите более ранний разбор («Было») и более поздний («Стало»), чтобы увидеть точную разницу в оценках и речи. Демо-разборы в сравнение по умолчанию не попадают.",
    compareBefore: "Было",
    compareAfter: "Стало",
    compareRun: "Сравнить уроки",
    compareNeed: "Нужны два разных разбора.",
    compareError: "Не удалось сравнить уроки. Попробуйте ещё раз.",
    outOf5: "из 5",
    shareProgress: "Поделиться прогрессом",
    shareTitle: "Карточка прогресса",
    shareClose: "Закрыть",
    shareDownload: "Скачать PNG",
    shareCopy: "Скопировать текст для поста",
    shareCopied: "Текст для поста скопирован.",
    shareCopyFail: "Не удалось скопировать текст — выделите его вручную.",
    shareCardKicker: "ИИ-коуч для роста учителя",
    shareLessons: "разобранных уроков",
    shareScore: "качество практики",
    shareSite: "coteach-84g6.onrender.com",
    shareCaption: "В CoTeach я — {rank}. Качество практики {score} / 5, разобрано уроков: {n}. Профессиональный рост после каждого занятия: coteach-84g6.onrender.com",
    shareCalibration: "базовая линия формируется",
    contextSchool: "Школа",
    contextUniversity: "Университет",
    contextOnline: "Онлайн-курсы",
  },
  kk: {
    sampleLabel: "Үлгі сабақпен байқап көру",
    sampleSchool: "Мектеп: Алгебра, 8-сынып · Сызықтық функциялар",
    sampleUniversity: "Университет: Алгоритмдер, 2-курс · Дәріс",
    sampleOnline: "Онлайн-курс: Бастаушыларға арналған Python · Вебинар",
    sampleApplied: "Үлгі формаға қойылды. Бірден «Кері байланыс алу» түймесін басуға болады.",
    exportPdf: "PDF жүктеу",
    exportDocx: "DOCX жүктеу",
    exportError: "Файлды жүктеу мүмкін болмады. Қайта көріңіз.",
    chatTitle: "Осы сабақ бойынша коучтан сұрау",
    chatIntro: "Коуч осы талдау мен профиліңізді көреді. Нақты тәсілді қалай күшейтуге болатынын сұраңыз.",
    chatSend: "Жіберу",
    chatPlaceholder: "Мысалы: Әлсіз оқушыларға тапсырманы қалай қайта құрамын?",
    chatChip1: "Тартқыштықты қалай күшейтемін?",
    chatChip2: "Сыныпқа 3 сұрақ беріңіз",
    chatChip3: "Таймингті қалай жақсартамын?",
    chatError: "Сұрақты жіберу мүмкін болмады. Қайта көріңіз.",
    chatEmpty: "Әзірге хабарлама жоқ — кеңесті таңдаңыз немесе өз сұрағыңызды жазыңыз.",
    chatWaiting: "Коуч жауап беріп жатыр… бұл бір минутқа дейін созылуы мүмкін",
    you: "Сіз",
    coach: "Коуч",
    compareTitle: "Сабақтарды салыстыру",
    compareIntro: "Ертерек талдауды («Бұрын») және кейінгісін («Кейін») таңдап, баға мен сөйлеудегі нақты айырманы көріңіз. Демо-талдаулар әдепкі салыстыруға кірмейді.",
    compareBefore: "Бұрын",
    compareAfter: "Кейін",
    compareRun: "Сабақтарды салыстыру",
    compareNeed: "Екі әртүрлі талдау қажет.",
    compareError: "Салыстыру мүмкін болмады. Қайта көріңіз.",
    outOf5: "5-тен",
    shareProgress: "Прогреспен бөлісу",
    shareTitle: "Прогресс карточкасы",
    shareClose: "Жабу",
    shareDownload: "PNG жүктеу",
    shareCopy: "Пост мәтінін көшіру",
    shareCopied: "Пост мәтіні көшірілді.",
    shareCopyFail: "Көшіру мүмкін болмады — мәтінді қолмен белгілеңіз.",
    shareCardKicker: "Мұғалім өсуіне арналған ЖИ-коуч",
    shareLessons: "талданған сабақ",
    shareScore: "тәжірибе сапасы",
    shareSite: "coteach-84g6.onrender.com",
    shareCaption: "CoTeach-та мен — {rank}. Тәжірибе сапасы {score} / 5, талданған сабақ: {n}. Әр сабақтан кейінгі кәсіби өсу: coteach-84g6.onrender.com",
    shareCalibration: "бастапқы деңгей қалыптасуда",
    contextSchool: "Мектеп",
    contextUniversity: "Университет",
    contextOnline: "Онлайн-курстар",
  },
  en: {
    sampleLabel: "Try it on a sample lesson",
    sampleSchool: "School: Algebra, Grade 8 · Linear functions",
    sampleUniversity: "University: Algorithms, Year 2 · Lecture",
    sampleOnline: "Online course: Python for beginners · Webinar",
    sampleApplied: "The sample is in the form. You can press “Get coaching feedback” right away.",
    exportPdf: "Download PDF",
    exportDocx: "Download DOCX",
    exportError: "Could not download the file. Please try again.",
    chatTitle: "Ask the coach about this lesson",
    chatIntro: "The coach can see this review and your profile. Ask how to strengthen a specific move.",
    chatSend: "Send",
    chatPlaceholder: "For example: How should I rework the task for learners who need more support?",
    chatChip1: "How can I deepen engagement?",
    chatChip2: "Give me 3 questions for the class",
    chatChip3: "How can I improve the timing?",
    chatError: "Could not send the question. Please try again.",
    chatEmpty: "No messages yet — pick a prompt or write your own question.",
    chatWaiting: "The coach is answering… this may take up to a minute",
    you: "You",
    coach: "Coach",
    compareTitle: "Compare lessons",
    compareIntro: "Pick an earlier review (Before) and a later one (After) to see the exact change in scores and talk time. Demo reviews are not selected by default.",
    compareBefore: "Before",
    compareAfter: "After",
    compareRun: "Compare lessons",
    compareNeed: "Please choose two different reviews.",
    compareError: "Could not compare the lessons. Please try again.",
    outOf5: "out of 5",
    shareProgress: "Share my progress",
    shareTitle: "Progress card",
    shareClose: "Close",
    shareDownload: "Download PNG",
    shareCopy: "Copy caption for a post",
    shareCopied: "The caption has been copied.",
    shareCopyFail: "Could not copy the text — please copy it manually.",
    shareCardKicker: "An AI coach for teacher growth",
    shareLessons: "lessons reviewed",
    shareScore: "practice quality",
    shareSite: "coteach-84g6.onrender.com",
    shareCaption: "In CoTeach I am a {rank}. Practice quality {score} / 5, lessons reviewed: {n}. Professional growth after every lesson: coteach-84g6.onrender.com",
    shareCalibration: "baseline forming",
    contextSchool: "School",
    contextUniversity: "University",
    contextOnline: "Online courses",
  },
};

const upgradesState = { samples: [], progress: [], profile: null, bound: false };

function ut() {
  const lang = (typeof state !== "undefined" && state.lang) || localStorage.getItem("coteach.lang") || "ru";
  return UPGRADES_I18N[lang] || UPGRADES_I18N.ru;
}

function upgradeLang() {
  return (typeof state !== "undefined" && state.lang) || localStorage.getItem("coteach.lang") || "ru";
}

function applyUpgradeCopy() {
  const pack = ut();
  document.querySelectorAll("[data-ui18n]").forEach((el) => {
    const key = el.getAttribute("data-ui18n");
    if (pack[key]) el.textContent = pack[key];
  });
  renderSamplePills();
}

// Honest 1–5 scale: 1 + 4 × (S − 1) / 3 (see rubric11.js).
function scoreOutOfFive(value) {
  return score5(value);
}

function formatScore5(value) {
  return formatScore5Value(value);
}

async function loadSamples() {
  try {
    const res = await fetch(`/api/samples?language=${encodeURIComponent(upgradeLang())}`);
    if (!res.ok) return;
    const data = await res.json();
    upgradesState.samples = data.samples || [];
    renderSamplePills();
  } catch (err) {
    upgradesState.samples = upgradesState.samples || [];
  }
}

function renderSamplePills() {
  const root = document.getElementById("sample-pills");
  if (!root) return;
  const pack = ut();
  const fallback = [
    { id: "school", title: pack.sampleSchool },
    { id: "university", title: pack.sampleUniversity },
    { id: "online_courses", title: pack.sampleOnline },
  ];
  const items = upgradesState.samples.length ? upgradesState.samples : fallback;
  root.innerHTML = items.map((item) => `<button type="button" class="chip sample-pill" data-sample="${esc(item.id)}">${esc(item.title)}</button>`).join("");
  root.querySelectorAll("[data-sample]").forEach((btn) => {
    btn.addEventListener("click", () => applySample(btn.getAttribute("data-sample")));
  });
}

async function applySample(id) {
  let item = upgradesState.samples.find((row) => row.id === id);
  if (!item) {
    await loadSamples();
    item = upgradesState.samples.find((row) => row.id === id);
  }
  if (!item) return;
  if (typeof setMaterialMode === "function") setMaterialMode("text");
  const context = document.getElementById("teaching-context");
  if (context) {
    context.value = item.teaching_context;
    context.dispatchEvent(new Event("change"));
  }
  if (typeof fillAudienceSelects === "function") fillAudienceSelects();
  const grade = document.getElementById("grade");
  if (grade) grade.value = item.grade;
  const subject = document.getElementById("subject");
  if (subject) subject.value = item.subject;
  const type = document.getElementById("material-type");
  if (type) type.value = item.material_type;
  const text = document.getElementById("material-text");
  if (text) text.value = item.text;
  localStorage.setItem("coteach.teachingContext", item.teaching_context);
  localStorage.setItem("coteach.grade", item.grade);
  const note = document.getElementById("form-error");
  if (note) {
    note.classList.remove("error");
    note.classList.remove("hidden");
    note.textContent = ut().sampleApplied;
    note.classList.add("sample-note");
  }
}

function lessonIdFrom(result) {
  return result && (result.id || result.analysis_id);
}

function mountLessonTools(result) {
  const root = document.getElementById("feedback");
  const id = lessonIdFrom(result);
  if (!root || !id) return;
  document.getElementById("lesson-tools")?.remove();
  const pack = ut();
  const tools = document.createElement("div");
  tools.id = "lesson-tools";
  tools.innerHTML = `
    <article class="card lesson-tools-card">
      <div class="export-row">
        <button type="button" class="btn ghost" data-export="pdf"><i data-lucide="file-down"></i> ${esc(pack.exportPdf)}</button>
        <button type="button" class="btn ghost" data-export="docx"><i data-lucide="file-text"></i> ${esc(pack.exportDocx)}</button>
      </div>
      <div class="lesson-chat">
        <h2 class="card-heading"><i data-lucide="message-circle"></i> ${esc(pack.chatTitle)}</h2>
        <p class="audio-explainer">${esc(pack.chatIntro)}</p>
        <div class="chat-chips">
          <button type="button" class="chip" data-chat-chip>${esc(pack.chatChip1)}</button>
          <button type="button" class="chip" data-chat-chip>${esc(pack.chatChip2)}</button>
          <button type="button" class="chip" data-chat-chip>${esc(pack.chatChip3)}</button>
        </div>
        <div id="lesson-chat-log" class="chat-log" aria-live="polite"></div>
        <form id="lesson-chat-form" class="chat-form">
          <label class="block"><span class="sr-only">${esc(pack.chatPlaceholder)}</span>
            <textarea id="lesson-chat-input" rows="2" maxlength="4000" placeholder="${esc(pack.chatPlaceholder)}"></textarea>
          </label>
          <button type="submit" class="btn primary" id="lesson-chat-send">${esc(pack.chatSend)}</button>
        </form>
        <p id="lesson-chat-error" class="error hidden" role="alert"></p>
      </div>
    </article>
  `;
  root.appendChild(tools);
  tools.querySelectorAll("[data-export]").forEach((btn) => {
    btn.addEventListener("click", () => downloadLesson(id, btn.getAttribute("data-export"), btn));
  });
  tools.querySelectorAll("[data-chat-chip]").forEach((btn) => {
    btn.addEventListener("click", () => sendLessonChat(id, btn.textContent.trim()));
  });
  tools.querySelector("#lesson-chat-form").addEventListener("submit", (event) => {
    event.preventDefault();
    const input = document.getElementById("lesson-chat-input");
    sendLessonChat(id, (input && input.value) || "");
  });
  if (typeof mountImprovePptx === "function") mountImprovePptx(result, tools);
  loadLessonChat(id);
  if (typeof refreshIcons === "function") refreshIcons();
}

async function downloadLesson(id, format, btn) {
  const pack = ut();
  if (btn) btn.disabled = true;
  try {
    const res = await fetch(`/api/lessons/${id}/export?format=${encodeURIComponent(format)}&language=${encodeURIComponent(upgradeLang())}`);
    if (!res.ok) throw new Error();
    const blob = await res.blob();
    const header = res.headers.get("content-disposition") || "";
    const match = header.match(/filename="([^"]+)"/);
    const name = match ? match[1] : `CoTeach-review.${format}`;
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = name;
    link.click();
    URL.revokeObjectURL(url);
  } catch (err) {
    const box = document.getElementById("lesson-chat-error");
    if (box) { box.textContent = pack.exportError; box.classList.remove("hidden"); }
  } finally {
    if (btn) btn.disabled = false;
  }
}

function renderChatLog(messages) {
  const log = document.getElementById("lesson-chat-log");
  if (!log) return;
  const pack = ut();
  if (!messages || !messages.length) {
    log.innerHTML = `<p class="muted">${esc(pack.chatEmpty)}</p>`;
    return;
  }
  log.innerHTML = messages.map((item) => `
    <div class="chat-bubble ${item.role === "user" ? "is-user" : "is-coach"}">
      <strong>${esc(item.role === "user" ? pack.you : pack.coach)}</strong>
      <p>${esc(item.content)}</p>
    </div>
  `).join("");
  log.scrollTop = log.scrollHeight;
}

async function loadLessonChat(id) {
  try {
    const res = await fetch(`/api/lessons/${id}/chat`);
    if (!res.ok) return;
    const data = await res.json();
    renderChatLog(data.messages || []);
  } catch (err) { /* leave empty */ }
}

function setChatBusy(busy, message) {
  const send = document.getElementById("lesson-chat-send");
  const input = document.getElementById("lesson-chat-input");
  const pack = ut();
  if (input) input.disabled = busy;
  document.querySelectorAll("[data-chat-chip]").forEach((btn) => { btn.disabled = busy; });
  if (busy) setBusyButton(send, message || pack.chatWaiting);
  else {
    setBusyButton(send, null);
    if (send) send.textContent = pack.chatSend;
  }
}

function showChatWaiting() {
  const log = document.getElementById("lesson-chat-log");
  if (!log) return;
  const pack = ut();
  const empty = log.querySelector(".muted");
  if (empty) empty.remove();
  if (log.querySelector(".is-waiting")) return;
  log.insertAdjacentHTML("beforeend", `<div class="chat-bubble is-coach is-waiting"><strong>${esc(pack.coach)}</strong><p><span class="spinner" aria-hidden="true"></span> ${esc(pack.chatWaiting)}</p></div>`);
  log.scrollTop = log.scrollHeight;
}

async function sendLessonChat(id, content) {
  const pack = ut();
  const text = (content || "").trim();
  const error = document.getElementById("lesson-chat-error");
  const input = document.getElementById("lesson-chat-input");
  if (error) { error.classList.add("hidden"); error.textContent = ""; }
  if (!text) return;
  if (document.getElementById("lesson-chat-send") && document.getElementById("lesson-chat-send").disabled) return;
  setChatBusy(true, pack.chatWaiting);
  showChatWaiting();
  try {
    const res = await fetch(`/api/lessons/${id}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content: text, language: upgradeLang() }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const raw = typeof data.detail === "string" ? data.detail.trim() : "";
      const generic = !raw || raw.toLowerCase() === "unexpected server error.";
      throw new Error(generic ? pack.chatError : raw);
    }
    renderChatLog(data.messages || []);
    if (input) input.value = "";
  } catch (err) {
    const waiting = document.querySelector("#lesson-chat-log .is-waiting");
    if (waiting) waiting.remove();
    if (error) {
      error.textContent = (err && err.message) ? err.message : pack.chatError;
      error.classList.remove("hidden");
    }
  } finally {
    setChatBusy(false);
  }
}

function fillCompareSelects(analyses) {
  upgradesState.progress = analyses || [];
  const before = document.getElementById("compare-before");
  const after = document.getElementById("compare-after");
  if (!before || !after) return;
  const lang = upgradeLang();
  const demoText = r11();
  const options = [...(analyses || [])].map((item) => {
    const when = (typeof formatWhen === "function" ? formatWhen(item.created_at) : item.created_at) || "";
    const score = formatScore5(scoreOutOfFive(item.average_score));
    const tag = isDemoRow(item) ? ` · ${item.source_mode === "sample" ? demoText.sample : demoText.demo}` : "";
    const label = `${item.subject}, ${item.grade} · ${when} · ${score}/5${tag}`;
    return `<option value="${esc(item.id)}">${esc(label)}</option>`;
  }).join("");
  // Defaults: earliest and latest REAL reviews; demo reviews only if nothing else exists.
  const real = (analyses || []).filter((item) => !isDemoRow(item));
  const pool = real.length >= 2 ? real : (analyses || []);
  const previousBefore = before.value;
  const previousAfter = after.value;
  before.innerHTML = options;
  after.innerHTML = options;
  if (analyses.length >= 2) {
    before.value = previousBefore && [...before.options].some((o) => o.value === previousBefore) ? previousBefore : String(pool[0].id);
    after.value = previousAfter && [...after.options].some((o) => o.value === previousAfter) && previousAfter !== before.value
      ? previousAfter
      : String(pool[pool.length - 1].id);
  }
  document.getElementById("compare-card")?.classList.toggle("hidden", analyses.length < 2);
}

async function runCompare() {
  const pack = ut();
  const beforeId = Number(document.getElementById("compare-before")?.value);
  const afterId = Number(document.getElementById("compare-after")?.value);
  const error = document.getElementById("compare-error");
  const result = document.getElementById("compare-result");
  if (error) { error.classList.add("hidden"); error.textContent = ""; }
  if (!beforeId || !afterId || beforeId === afterId) {
    if (error) { error.textContent = pack.compareNeed; error.classList.remove("hidden"); }
    return;
  }
  try {
    const res = await fetch("/api/lessons/compare", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ before_id: beforeId, after_id: afterId, language: upgradeLang() }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error();
    renderCompare(data);
  } catch (err) {
    if (error) { error.textContent = pack.compareError; error.classList.remove("hidden"); }
    if (result) result.classList.add("hidden");
  }
}

function deltaPill(value, unit) {
  const cls = value > 0 ? "is-up" : value < 0 ? "is-down" : "is-flat";
  const digits = unit === "%" ? 1 : 2;
  if (value == null) return "";
  const text = `${value > 0 ? "+" : ""}${Number(value).toFixed(digits).replace(/\.?0+$/, "")}${unit || ""}`;
  return `<span class="delta-pill ${cls}">${esc(text)}</span>`;
}

function renderCompare(data) {
  const root = document.getElementById("compare-result");
  if (!root) return;
  const pack = ut();
  const labels = data.labels || {};
  const list = (items) => items && items.length
    ? `<ul>${items.map((item) => `<li>${esc(item.text)} ${item.delta != null ? deltaPill(item.delta, item.unit === "%" ? "%" : "") : ""}</li>`).join("")}</ul>`
    : "";
  const before = data.before || {};
  const after = data.after || {};
  root.innerHTML = `
    <div class="compare-pair">
      <article>
        <p class="eyebrow">${esc(pack.compareBefore)}</p>
        <h3>${esc(before.subject || "")}, ${esc(before.grade || "")}</h3>
        <p><strong>${esc(formatScore5(before.avg_score))}</strong> <span>/ 5</span></p>
      </article>
      <span class="compare-arrow" aria-hidden="true">→</span>
      <article>
        <p class="eyebrow">${esc(pack.compareAfter)}</p>
        <h3>${esc(after.subject || "")}, ${esc(after.grade || "")}</h3>
        <p><strong>${esc(formatScore5(after.avg_score))}</strong> <span>/ 5</span> ${(data.deltas || {}).avg_score == null ? "" : deltaPill(data.deltas.avg_score)}</p>
      </article>
    </div>
    <p class="compare-summary">${esc(data.summary || "")}</p>
    <div class="compare-columns">
      <section><h4>${esc(labels.improved || pack.compareAfter)}</h4>${list(data.improved)}</section>
      <section><h4>${esc(labels.dipped || "")}</h4>${list(data.dipped)}</section>
      <section><h4>${esc(labels.flat || "")}</h4>${list(data.flat)}</section>
    </div>
    ${data.next_focus ? `<p class="compare-focus"><strong>${esc(labels.next || "")}:</strong> ${esc(data.next_focus.text)}</p>` : ""}
  `;
  root.classList.remove("hidden");
}

function contextLabel(value) {
  const pack = ut();
  return ({ school: pack.contextSchool, university: pack.contextUniversity, online_courses: pack.contextOnline }[value]) || value || "";
}

async function loadShareProfile() {
  try {
    const res = await fetch("/api/profile");
    if (!res.ok) return null;
    upgradesState.profile = await res.json();
    return upgradesState.profile;
  } catch (err) {
    return upgradesState.profile;
  }
}

function sharePayload(profile) {
  const pack = ut();
  const account = (profile && profile.account) || (typeof accountState !== "undefined" && accountState.user) || {};
  const rank = (profile && profile.rank) || {};
  const titles = (typeof ac === "function" && ac().ranks) || [];
  const rankTitle = rank.level == null ? pack.shareCalibration : (titles[rank.level] || rank.title || pack.shareCalibration);
  const average = profile && profile.quality_score != null ? profile.quality_score : scoreOutOfFive(profile && profile.average_score);
  return {
    name: account.display_name || "",
    rank: rankTitle,
    score: average == null ? "—" : formatScore5(average),
    lessons: profile && profile.unique_lessons != null ? profile.unique_lessons : 0,
    context: contextLabel(account.teaching_context),
  };
}

function drawShareCard(profile) {
  const canvas = document.getElementById("share-canvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const w = 1200, h = 630;
  const pack = ut();
  const data = sharePayload(profile);
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "#FAFBF9";
  ctx.fillRect(0, 0, w, h);
  const gradient = ctx.createLinearGradient(0, 0, 0, h);
  gradient.addColorStop(0, "#0B6E4F");
  gradient.addColorStop(1, "#065F46");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 28, h);
  ctx.fillStyle = "#ECFDF5";
  ctx.fillRect(28, 0, 420, h);
  ctx.fillStyle = "#0B6E4F";
  ctx.font = "700 28px Georgia, 'Times New Roman', serif";
  ctx.fillText("CoTeach", 64, 90);
  ctx.fillStyle = "#065F46";
  ctx.font = "500 20px system-ui, sans-serif";
  ctx.fillText(pack.shareCardKicker, 64, 128);
  ctx.fillStyle = "#111827";
  ctx.font = "600 44px Georgia, 'Times New Roman', serif";
  wrapCanvasText(ctx, data.name || "CoTeach", 64, 260, 350, 52);
  ctx.fillStyle = "#0B6E4F";
  ctx.font = "700 26px system-ui, sans-serif";
  ctx.fillText(data.rank, 64, 430);
  if (data.context) {
    ctx.fillStyle = "#4B5563";
    ctx.font = "500 20px system-ui, sans-serif";
    ctx.fillText(data.context, 64, 470);
  }
  ctx.fillStyle = "#111827";
  ctx.font = "700 96px Georgia, 'Times New Roman', serif";
  ctx.fillText(String(data.score), 520, 280);
  ctx.fillStyle = "#0B6E4F";
  ctx.font = "600 28px system-ui, sans-serif";
  ctx.fillText(`/ 5  ${pack.shareScore}`, 520, 330);
  ctx.fillStyle = "#111827";
  ctx.font = "600 40px Georgia, 'Times New Roman', serif";
  ctx.fillText(String(data.lessons), 520, 430);
  ctx.fillStyle = "#4B5563";
  ctx.font = "500 22px system-ui, sans-serif";
  ctx.fillText(pack.shareLessons, 520, 470);
  ctx.fillStyle = "#0B6E4F";
  ctx.font = "600 22px system-ui, sans-serif";
  ctx.fillText(pack.shareSite, 520, 560);
}

function wrapCanvasText(ctx, text, x, y, maxWidth, lineHeight) {
  const words = String(text).split(" ");
  let line = "", cursor = y;
  for (const word of words) {
    const trial = line ? `${line} ${word}` : word;
    if (ctx.measureText(trial).width > maxWidth && line) {
      ctx.fillText(line, x, cursor);
      line = word;
      cursor += lineHeight;
    } else line = trial;
  }
  if (line) ctx.fillText(line, x, cursor);
}

async function openShareModal() {
  const modal = document.getElementById("share-modal");
  if (!modal) return;
  const profile = await loadShareProfile();
  applyUpgradeCopy();
  drawShareCard(profile);
  modal.classList.remove("hidden");
  document.getElementById("share-status")?.classList.add("hidden");
}

function closeShareModal() {
  document.getElementById("share-modal")?.classList.add("hidden");
}

function downloadShareCard() {
  const canvas = document.getElementById("share-canvas");
  if (!canvas) return;
  const link = document.createElement("a");
  link.download = "CoTeach-progress.png";
  link.href = canvas.toDataURL("image/png");
  link.click();
}

async function copyShareCaption() {
  const pack = ut();
  const data = sharePayload(upgradesState.profile);
  const text = pack.shareCaption.replace("{rank}", data.rank).replace("{score}", data.score).replace("{n}", String(data.lessons));
  const status = document.getElementById("share-status");
  try {
    await navigator.clipboard.writeText(text);
    if (status) { status.textContent = pack.shareCopied; status.classList.remove("hidden"); }
  } catch (err) {
    if (status) { status.textContent = pack.shareCopyFail + " " + text; status.classList.remove("hidden"); }
  }
}

function mountProfileShare() {
  const card = document.querySelector(".rank-card");
  if (!card || document.getElementById("profile-share-btn")) return;
  const btn = document.createElement("button");
  btn.type = "button";
  btn.id = "profile-share-btn";
  btn.className = "btn ghost";
  btn.textContent = ut().shareProgress;
  btn.addEventListener("click", openShareModal);
  card.appendChild(btn);
}

function initUpgrades() {
  if (upgradesState.bound) {
    applyUpgradeCopy();
    loadSamples();
    return;
  }
  upgradesState.bound = true;
  applyUpgradeCopy();
  loadSamples();
  document.getElementById("compare-run")?.addEventListener("click", runCompare);
  document.getElementById("share-progress-btn")?.addEventListener("click", openShareModal);
  document.getElementById("share-modal-close")?.addEventListener("click", closeShareModal);
  document.getElementById("share-download")?.addEventListener("click", downloadShareCard);
  document.getElementById("share-copy")?.addEventListener("click", copyShareCaption);
  document.getElementById("share-modal")?.addEventListener("click", (event) => {
    if (event.target.id === "share-modal") closeShareModal();
  });
  if (typeof renderFeedback === "function") {
    const original = renderFeedback;
    window.renderFeedback = function patchedRenderFeedback(result) {
      original(result);
      mountLessonTools(result);
    };
  }
  if (typeof loadProgress === "function") {
    const original = loadProgress;
    window.loadProgress = async function patchedLoadProgress(event) {
      const outcome = await original(event);
      fillCompareSelects((typeof state !== "undefined" && state.lastProgress) || upgradesState.progress);
      return outcome;
    };
  }
  if (typeof applyLanguage === "function") {
    const original = applyLanguage;
    window.applyLanguage = function patchedApplyLanguage() {
      original();
      applyUpgradeCopy();
      loadSamples();
    };
  }
  if (typeof renderAccountProfile === "function") {
    const original = renderAccountProfile;
    window.renderAccountProfile = function patchedProfile(data) {
      original(data);
      upgradesState.profile = data;
      mountProfileShare();
    };
  }
}

// Remember analyses from loadProgress by wrapping fetch isn't needed if we hook after render.
const _fetch = window.fetch;
// Patch loadProgress more reliably by capturing analyses inside a hook after history render:
document.addEventListener("click", (event) => {
  if (event.target.closest("#profile-share-btn") || event.target.id === "share-progress-btn") return;
});

// Capture progress payload by wrapping fetch for /api/progress
const nativeFetch = window.fetch.bind(window);
window.fetch = async function (input, init) {
  const response = await nativeFetch(input, init);
  try {
    const url = typeof input === "string" ? input : input.url;
    if (url && url.includes("/api/progress") && response.ok) {
      const clone = response.clone();
      clone.json().then((data) => {
        upgradesState.progress = data.analyses || [];
        fillCompareSelects(upgradesState.progress);
      }).catch(() => {});
    }
  } catch (err) { /* ignore */ }
  return response;
};

initUpgrades();
