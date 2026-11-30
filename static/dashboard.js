/* Dashboard uses the existing analysis and growth APIs; no separate user store. */
const DASHBOARD_I18N = {
  ru: {
    workspace: "КАБИНЕТ УЧИТЕЛЯ", home: "Главная", lessons: "Мои уроки и прогресс", program: "Программа роста", leaderboard: "Рейтинг", personalSpace: "Личное пространство", teacher: "Учитель", hello: "Добрый день", tagline: "Каждый урок — шаг вперёд", yourSpace: "ВАШЕ ПРОСТРАНСТВО РОСТА", headline: "Что улучшим в следующем уроке?", intro: "Загрузите план урока, лекцию или вебинар — и получите конкретные идеи для занятия.", oneStep: "ОТ ИДЕИ К ПРАКТИКЕ", newLesson: "Новый разбор урока", uploadTab: "Загрузить файл", textTab: "Вставить текст", dropTitle: "Перетащите сюда материал урока", formats: "PDF, DOCX, PPTX, TXT или MD · до 20 МБ", chooseFile: "Выбрать файл", removeFile: "Убрать", supportNote: "Рекомендации коуча для развития вашей практики, а не официальная оценка.", coachTip: "СОВЕТ КОУЧА", defaultTip: "Задайте вопрос, на который можно ответить несколькими способами.", progressTitle: "Ваш прогресс", allLessons: "Все разборы →", recent: "Последние разборы", refresh: "Обновить", yourGrowth: "ШАГ ЗА ШАГОМ", historyIntro: "История уроков и динамика по шести критериям. Сравнивайте разборы и выбирайте следующий шаг.", programIntro: "Одна практика каждую неделю. Небольшие шаги для заметных изменений.", noProgram: "Начните свою программу роста", noProgramText: "Выберите 1–2 направления и двигайтесь к цели с поддержкой коуча в течение 2–8 недель.", startProgram: "Выбрать направление", openTask: "Открыть задание", openReport: "Посмотреть итоги", completed: "Программа завершена", week: "Неделя", of: "из", completedWeeks: "Недель пройдено", noHistory: "Здесь появится история ваших уроков", noHistoryText: "Отправьте первый материал — сохраним рекомендации и начнём отслеживать прогресс.", needName: "Начнём знакомство", needNameText: "Укажите ваше имя в форме выше. По нему CoTeach найдёт ваши разборы и программы.", total: "Разборов сохранено", latest: "Последний средний балл", change: "Изменение с первого разбора", noScore: "После первого разбора", noComparison: "Нужно хотя бы два разбора", outOf: "из 4", ready: "Разбор готов", loading: "Загружаем ваш кабинет…", unavailable: "Не удалось загрузить данные. Попробуйте обновить.", unsupported: "Выберите файл PDF, DOCX, PPTX, TXT или MD.", emptyMaterial: "Загрузите файл или вставьте текст урока.", savedName: "Имя используется для поиска вашей истории на сервере. Это не защищённый вход в аккаунт.", noProgramData: "Программа временно недоступна", finishTask: "Откройте программу, чтобы продолжить работу с коучем.", retry: "Повторить"
  },
  en: {
    workspace: "TEACHER WORKSPACE", home: "Home", lessons: "Lessons & progress", program: "Growth program", leaderboard: "Leaderboard", personalSpace: "Personal workspace", teacher: "Teacher", hello: "Good afternoon", tagline: "Every lesson is a step forward", yourSpace: "YOUR SPACE TO GROW", headline: "What will your next lesson improve?", intro: "Upload a lesson plan, lecture, or webinar and get practical ideas for your session.", oneStep: "FROM IDEAS TO PRACTICE", newLesson: "New lesson review", uploadTab: "Upload a file", textTab: "Paste text", dropTitle: "Drop your lesson materials here", formats: "PDF, DOCX, PPTX, TXT or MD · up to 20 MB", chooseFile: "Choose file", removeFile: "Remove", supportNote: "Coaching support for your practice, not an official evaluation.", coachTip: "COACH’S TIP", defaultTip: "Ask a question that can be answered in several different ways.", progressTitle: "Your progress", allLessons: "All reviews →", recent: "Recent reviews", refresh: "Refresh", yourGrowth: "STEP BY STEP", historyIntro: "Your lesson history and trends across six criteria. Review your feedback and choose your next step.", programIntro: "One practice each week. Small steps towards meaningful change.", noProgram: "Start your growth program", noProgramText: "Choose 1–2 focus areas and work towards your goal with a coach over 2–8 weeks.", startProgram: "Choose a focus", openTask: "Open assignment", openReport: "View final report", completed: "Program completed", week: "Week", of: "of", completedWeeks: "Weeks completed", noHistory: "Your lessons will appear here", noHistoryText: "Submit your first lesson to save recommendations and start tracking your progress.", needName: "Let’s get acquainted", needNameText: "Enter your name in the form above to find your reviews and programs.", total: "Saved reviews", latest: "Latest average score", change: "Change since first review", noScore: "After your first review", noComparison: "At least two reviews needed", outOf: "out of 4", ready: "Review ready", loading: "Loading your workspace…", unavailable: "Could not load your data. Please try refreshing.", unsupported: "Choose a PDF, DOCX, PPTX, TXT or MD file.", emptyMaterial: "Upload a file or paste your lesson text.", savedName: "Your name is used to find your server history. This is not a secure account login.", noProgramData: "Program temporarily unavailable", finishTask: "Open your program to continue working with your coach.", retry: "Retry"
  },
  kk: {
    workspace: "МҰҒАЛІМ КАБИНЕТІ", home: "Басты бет", lessons: "Сабақтарым және прогресс", program: "Даму бағдарламасы", leaderboard: "Рейтинг", personalSpace: "Жеке кеңістік", teacher: "Мұғалім", hello: "Қайырлы күн", tagline: "Әр сабақ — алға қадам", yourSpace: "ДАМУ КЕҢІСТІГІҢІЗ", headline: "Келесі сабақта нені жақсартамыз?", intro: "Сабақ жоспарын, дәрісті немесе вебинарды жүктеп, нақты ұсыныстар алыңыз.", oneStep: "ИДЕЯДАН ТӘЖІРИБЕГЕ", newLesson: "Сабақты талдау", uploadTab: "Файл жүктеу", textTab: "Мәтін енгізу", dropTitle: "Сабақ материалын осында сүйреңіз", formats: "PDF, DOCX, PPTX, TXT немесе MD · 20 МБ дейін", chooseFile: "Файл таңдау", removeFile: "Алып тастау", supportNote: "Бұл ресми бағалау емес, тәжірибеңізді дамытуға арналған коуч қолдауы.", coachTip: "КОУЧ КЕҢЕСІ", defaultTip: "Бірнеше тәсілмен жауап беруге болатын сұрақ қойыңыз.", progressTitle: "Сіздің прогресіңіз", allLessons: "Барлық талдаулар →", recent: "Соңғы талдаулар", refresh: "Жаңарту", yourGrowth: "ҚАДАМ-ҚАДАММЕН", historyIntro: "Сабақтар тарихы және алты критерий бойынша динамика. Талдауларды салыстырып, келесі қадамды таңдаңыз.", programIntro: "Әр аптада бір тәжірибе. Елеулі өзгерістерге шағын қадамдар.", noProgram: "Даму бағдарламаңызды бастаңыз", noProgramText: "1–2 бағытты таңдап, 2–8 апта бойы коуч қолдауымен мақсатыңызға жетіңіз.", startProgram: "Бағыт таңдау", openTask: "Тапсырманы ашу", openReport: "Қорытындыны көру", completed: "Бағдарлама аяқталды", week: "Апта", of: "/", completedWeeks: "Аяқталған апталар", noHistory: "Сабақтарыңыз осында пайда болады", noHistoryText: "Алғашқы материалды жіберіңіз — ұсыныстар сақталып, прогресс бақыланады.", needName: "Танысайық", needNameText: "Жоғарыдағы пішінге атыңызды енгізіңіз. CoTeach талдаулар мен бағдарламаларыңызды табады.", total: "Сақталған талдаулар", latest: "Соңғы орташа ұпай", change: "Алғашқы талдаудан бергі өзгеріс", noScore: "Алғашқы талдаудан кейін", noComparison: "Кемінде екі талдау қажет", outOf: "/ 4", ready: "Талдау дайын", loading: "Кабинетіңіз жүктелуде…", unavailable: "Деректер жүктелмеді. Қайта жаңартып көріңіз.", unsupported: "PDF, DOCX, PPTX, TXT немесе MD файлын таңдаңыз.", emptyMaterial: "Файл жүктеңіз немесе сабақ мәтінін енгізіңіз.", savedName: "Атыңыз сервердегі тарихыңызды іздеу үшін қолданылады. Бұл қорғалған аккаунт емес.", noProgramData: "Бағдарлама уақытша қолжетімсіз", finishTask: "Коучпен жұмысты жалғастыру үшін бағдарламаны ашыңыз.", retry: "Қайталау"
  }
};

let dashboardData = { analyses: [], program: null, name: "", loaded: false };
let dashboardRequest = 0;
let materialMode = "file";
function dt() { return DASHBOARD_I18N[state.lang] || DASHBOARD_I18N.ru; }

function applyDashboardLanguage() {
  const i = dt();
  document.querySelectorAll("[data-di18n]").forEach(el => { el.textContent = i[el.dataset.di18n] || ""; });
  $("teacher-name").title = i.savedName;
  updateProfile();
  renderDashboard();
}

function updateProfile() {
  const name = localStorage.getItem("coteach.teacherName") || "";
  $("greeting").textContent = `${dt().hello}${name ? `, ${name}` : ""}!`;
  $("profile-name").textContent = name || dt().teacher;
  $("profile-avatar").textContent = (name || "C").slice(0, 1).toUpperCase();
}

function dashboardEmpty(title, text, icon = "notebook-pen") {
  return `<div class="empty-state"><i data-lucide="${icon}"></i><strong>${esc(title)}</strong><p>${esc(text)}</p></div>`;
}

function renderDashboard() {
  const i = dt();
  const { analyses, program, name } = dashboardData;
  const latest = analyses.at(-1);
  // Stats use real (non-demo) reviews with an overall score, on the 1–5 scale.
  const real = analyses.filter(a => !isDemoRow(a) && a.average_score != null);
  const score = a => a?.average_score == null ? null : score5(a.average_score);
  const lastScore = real.length ? score(real.at(-1)) : null;
  const diff = real.length > 1 && lastScore !== null && score(real[0]) !== null ? Math.round((lastScore - score(real[0])) * 10) / 10 : null;
  const number = n => new Intl.NumberFormat({ ru: "ru-RU", kk: "kk-KZ", en: "en-GB" }[state.lang], { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(n);
  $("home-stats").innerHTML = [
    ["files", name && dashboardData.loaded ? analyses.length : "—", i.total, ""],
    ["chart-no-axes-combined", lastScore !== null ? number(lastScore) : "—", i.latest, lastScore !== null ? r11().outOf5 : i.noScore],
    ["trending-up", diff === null ? "—" : `${diff > 0 ? "+" : ""}${number(diff)}`, i.change, diff === null ? i.noComparison : ""]
  ].map(([icon, value, label, note]) => `<article class="stat-card"><i data-lucide="${icon}"></i><div><small>${esc(label)}</small><strong>${esc(value)}</strong><span>${esc(note)}</span></div></article>`).join("");
  $("home-recent").innerHTML = !name ? dashboardEmpty(i.needName, i.needNameText, "hand") : !analyses.length ? dashboardEmpty(i.noHistory, i.noHistoryText) : [...analyses].reverse().slice(0, 4).map(a => `<button type="button" class="lesson-row" data-open-analysis="${esc(a.id)}"><span class="lesson-icon"><i data-lucide="file-text"></i></span><span class="lesson-info"><strong>${esc(a.subject)} · ${esc(a.grade)} ${demoBadgeHtml(a)}</strong><small>${esc(t().types[a.material_type] || a.material_type)}</small></span><time>${esc(formatWhen(a.created_at))}</time><span class="pill pill-done">${esc(i.ready)}</span><i data-lucide="arrow-up-right"></i></button>`).join("");
  $("home-tip").textContent = latest?.micro_actions?.[0] || i.defaultTip;
  const box = $("home-program");
  if (program) {
    const done = program.status === "completed";
    box.innerHTML = `<div class="section-heading"><span class="eyebrow">${esc(i.program)}</span><i data-lucide="sprout"></i></div><p class="growth-week">${esc(done ? i.completed : `${i.week} ${program.current_week} ${i.of} ${program.weeks}`)}</p><div class="accent-bar"></div><h2>${esc(program.current_task?.focus || program.plan?.title || i.program)}</h2><p>${esc(program.current_task?.task || program.plan?.overview || i.finishTask)}</p><div class="week-segments" role="img" aria-label="${esc(`${i.completedWeeks}: ${program.submitted} ${i.of} ${program.weeks}`)}">${Array.from({ length: program.weeks }, (_, n) => `<span class="${n < program.submitted ? "done" : n === program.submitted && !done ? "current" : ""}"></span>`).join("")}</div><p class="meta">${esc(i.completedWeeks)}: ${esc(program.submitted)} ${esc(i.of)} ${esc(program.weeks)}</p><button type="button" class="btn ghost" id="home-open-program">${esc(done ? i.openReport : i.openTask)}<i data-lucide="arrow-right"></i></button>`;
    $("home-open-program").onclick = () => { setView("program"); showProgram(program); };
  } else {
    box.innerHTML = `<i class="growth-sprout" data-lucide="sprout"></i><span class="eyebrow">${esc(i.program)}</span><h2>${esc(i.noProgram)}</h2><p>${esc(i.noProgramText)}</p><button type="button" class="btn ghost" id="home-start-program">${esc(i.startProgram)}<i data-lucide="arrow-right"></i></button>`;
    $("home-start-program").onclick = () => { setView("program"); setProgramScreen("home"); $("p-subject").value ||= $("subject").value; $("p-grade").value = $("grade").value; };
  }
  $("home-recent").querySelectorAll("[data-open-analysis]").forEach(btn => {
    btn.onclick = async () => {
      btn.disabled = true;
      try {
        const result = await dashboardFetch(`/api/analyses/${Number(btn.dataset.openAnalysis)}`);
        state.lastResult = result;
        setView("analyze"); renderFeedback(result);
        $("feedback").scrollIntoView({ behavior: "smooth" });
      } catch { showError($("home-error"), i.unavailable); }
      finally { btn.disabled = false; }
    };
  });
  refreshIcons();
}

async function dashboardFetch(url, missing = null) {
  const res = await fetch(url);
  if (res.status === 404) return missing;
  if (!res.ok) throw new Error(dt().unavailable);
  return res.json();
}

async function loadDashboard() {
  const request = ++dashboardRequest;
  const name = localStorage.getItem("coteach.teacherName") || "";
  showError($("home-error"), "");
  updateProfile();
  if (dashboardData.name !== name) dashboardData = { analyses: [], program: null, name, loaded: false };
  renderDashboard();
  if (!name) { $("home-refresh").disabled = false; return; }
  $("home-refresh").disabled = true;
  $("home-recent").textContent = dt().loading;
  try {
    const results = await Promise.allSettled([
      dashboardFetch(`/api/progress?teacher_name=${encodeURIComponent(name)}`, { analyses: [] }),
      dashboardFetch(`/api/programs?teacher_name=${encodeURIComponent(name)}`, { programs: [] })
    ]);
    if (request !== dashboardRequest) return;
    let failed = results.some(r => r.status === "rejected");
    if (results[0].status === "fulfilled") {
      dashboardData.analyses = results[0].value.analyses || [];
      dashboardData.loaded = true;
    }
    if (results[1].status === "fulfilled") {
      const programs = results[1].value.programs || [];
      const chosen = programs.find(p => p.status !== "completed") || programs[0];
      if (chosen) {
        try { dashboardData.program = await dashboardFetch(`/api/programs/${chosen.id}`); }
        catch { failed = true; }
      } else dashboardData.program = null;
    }
    if (request !== dashboardRequest) return;
    renderDashboard();
    if (failed) {
      showError($("home-error"), dt().unavailable);
      if (!dashboardData.loaded) $("home-recent").innerHTML = dashboardEmpty(dt().unavailable, "", "wifi-off");
    }
  } catch { if (request === dashboardRequest) showError($("home-error"), dt().unavailable); }
  finally { if (request === dashboardRequest) $("home-refresh").disabled = false; }
}

function setMaterialMode(mode) {
  materialMode = mode;
  $("upload-panel").classList.toggle("hidden", mode !== "file");
  $("text-panel").classList.toggle("hidden", mode !== "text");
  $("mode-file").setAttribute("aria-pressed", String(mode === "file"));
  $("mode-text").setAttribute("aria-pressed", String(mode === "text"));
  $("mode-audio").setAttribute("aria-pressed", String(mode === "audio"));
  $("audio-panel").classList.toggle("hidden", mode !== "audio");
  $("audio-file").disabled = mode !== "audio";
  $("material-type").disabled = mode === "audio";
  if (mode === "audio") $("material-type").value = "transcript";
  $("material-text").disabled = mode !== "text";
  $("material-file").disabled = mode !== "file";
  showError($("form-error"), "");
}

function updateSelectedFile() {
  const file = $("material-file").files[0];
  const error = file && (!/\.(txt|md|docx|pdf|pptx)$/i.test(file.name) ? dt().unsupported : file.size > 20 * 1024 * 1024 ? t().fileTooLarge : "");
  if (error) $("material-file").value = "";
  showError($("form-error"), error || "");
  $("selected-file").classList.toggle("hidden", !file || Boolean(error));
  $("selected-file-name").textContent = file && !error ? `${file.name} · ${(file.size / 1024).toFixed(0)} KB` : "";
}

function initDashboard() {
  $("tab-home").onclick = () => setView("home");
  $("home-all").onclick = () => { setView("progress"); if ($("progress-name").value.trim()) loadProgress(); };
  $("home-refresh").onclick = loadDashboard;
  document.querySelector(".wordmark").onclick = event => { event.preventDefault(); setView("home"); };
  $("mode-file").onclick = () => setMaterialMode("file");
  $("mode-text").onclick = () => setMaterialMode("text");
  $("material-file").onchange = updateSelectedFile;
  $("remove-file").onclick = () => { $("material-file").value = ""; updateSelectedFile(); };
  for (const action of ["dragenter", "dragover"]) $("dropzone").addEventListener(action, event => { event.preventDefault(); $("dropzone").classList.add("is-dragging"); });
  for (const action of ["dragleave", "drop"]) $("dropzone").addEventListener(action, event => { event.preventDefault(); $("dropzone").classList.remove("is-dragging"); });
  $("dropzone").addEventListener("drop", event => {
    if (!event.dataTransfer.files.length) return;
    const transfer = new DataTransfer(); transfer.items.add(event.dataTransfer.files[0]);
    $("material-file").files = transfer.files; updateSelectedFile();
  });
  ["teacher-name", "progress-name", "p-name"].forEach(id => $(id).addEventListener("change", () => {
    const name = $(id).value.trim();
    const old = localStorage.getItem("coteach.teacherName") || "";
    localStorage.setItem("coteach.teacherName", name);
    ["teacher-name", "progress-name", "p-name"].forEach(field => $(field).value = name);
    if (name !== old) {
      prog.view = null; localStorage.removeItem("coteach.programId"); setProgramScreen("home");
      $("program-list-card").classList.add("hidden"); delete $("program-list").dataset.loaded;
      $("progress-panel").classList.add("hidden"); $("progress-empty").classList.add("hidden");
      state.lastResult = null; $("feedback").classList.add("hidden");
    }
    loadDashboard();
  }));
  $("subject").value = localStorage.getItem("coteach.subject") || "";
  const savedContext = localStorage.getItem("coteach.teachingContext") || "school";
  ["teaching-context", "p-teaching-context"].forEach((id) => { if ($(id)) $(id).value = savedContext; });
  if (typeof fillAudienceSelects === "function") fillAudienceSelects();
  const savedGrade = localStorage.getItem("coteach.grade");
  if (savedGrade && $("grade") && [...$("grade").options].some((opt) => opt.value === savedGrade)) $("grade").value = savedGrade;
  if (savedGrade && $("p-grade") && [...$("p-grade").options].some((opt) => opt.value === savedGrade)) $("p-grade").value = savedGrade;
  ["subject", "grade"].forEach(id => $(id).addEventListener("change", () => localStorage.setItem(`coteach.${id}`, $(id).value)));
  setMaterialMode("file");
}
