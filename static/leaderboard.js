/* Live teacher leaderboard and ranks table for the /app workspace. */
const LEADERBOARD_I18N = {
  ru: {
    eyebrow: "Геймификация",
    title: "Рейтинг",
    intro: "Живая таблица лидеров и все звания CoTeach. Место определяет качество практики (из 5), активность показана отдельно. Демо-разборы не учитываются.",
    leadersKicker: "Таблица лидеров",
    leadersTitle: "Кто сейчас впереди",
    livePill: "Живой рейтинг",
    filterAll: "Все",
    filterSchool: "Школа",
    filterUniversity: "Университет",
    filterOnline: "Онлайн-курсы",
    colPlace: "№",
    colTeacher: "Преподаватель",
    colScore: "Качество практики",
    colContext: "Где преподаёт",
    colExperience: "Опыт",
    colLessons: "Активность: уроков",
    contextSchool: "Школа",
    contextUniversity: "Университет",
    contextOnline: "Онлайн-курсы",
    expLt1: "менее 1 года",
    exp13: "1–3 года",
    exp37: "3–7 лет",
    exp7: "7+ лет",
    emptyTitle: "Станьте первым в рейтинге",
    emptyText: "Пока здесь нет преподавателей с разобранными уроками. Разберите первый урок — и вы можете появиться в таблице.",
    emptyCta: "Разобрать урок",
    ranksKicker: "Таблица званий",
    ranksTitle: "Как учителя растут в CoTeach",
    ranksFormula: "Звание зависит только от качества практики за последние 10 уроков. Первые 5 уроков с оценкой формируют базовую линию.",
    ranksCalibration: "Базовая линия формируется",
    scoreOutOf: "из 5",
    youLabel: "Вы",
    yourPlace: "Ваше место в этой таблице: {n}",
    hiddenPlace: "Вы скрыты из таблицы лидеров. Это можно изменить в профиле.",
    loadError: "Не удалось загрузить рейтинг. Попробуйте обновить страницу.",
  },
  kk: {
    eyebrow: "Геймификация",
    title: "Рейтинг",
    intro: "Тірі көшбасшылар кестесі және CoTeach атақтары. Орынды тәжірибе сапасы (5-тен) анықтайды, белсенділік бөлек көрсетіледі. Демо-талдаулар есептелмейді.",
    leadersKicker: "Көшбасшылар кестесі",
    leadersTitle: "Қазір кім алда",
    livePill: "Тірі рейтинг",
    filterAll: "Барлығы",
    filterSchool: "Мектеп",
    filterUniversity: "Университет",
    filterOnline: "Онлайн-курстар",
    colPlace: "№",
    colTeacher: "Оқытушы",
    colScore: "Тәжірибе сапасы",
    colContext: "Қайда сабақ береді",
    colExperience: "Тәжірибе",
    colLessons: "Белсенділік: сабақ",
    contextSchool: "Мектеп",
    contextUniversity: "Университет",
    contextOnline: "Онлайн-курстар",
    expLt1: "1 жылдан аз",
    exp13: "1–3 жыл",
    exp37: "3–7 жыл",
    exp7: "7+ жыл",
    emptyTitle: "Рейтингте бірінші болыңыз",
    emptyText: "Қазір мұнда талданған сабағы бар оқытушылар жоқ. Алғашқы сабақты талдаңыз — кестеде пайда болуыңыз мүмкін.",
    emptyCta: "Сабақты талдау",
    ranksKicker: "Атақтар кестесі",
    ranksTitle: "CoTeach-та мұғалімдер қалай өседі",
    ranksFormula: "Атақ тек соңғы 10 сабақтағы тәжірибе сапасына байланысты. Бағаланған алғашқы 5 сабақ бастапқы деңгейді қалыптастырады.",
    ranksCalibration: "Бастапқы деңгей қалыптасуда",
    scoreOutOf: "5-тен",
    youLabel: "Сіз",
    yourPlace: "Осы кестедегі орныңыз: {n}",
    hiddenPlace: "Сіз көшбасшылар кестесінен жасырынсыз. Мұны профильден өзгертуге болады.",
    loadError: "Рейтингті жүктеу мүмкін болмады. Бетті жаңартып көріңіз.",
  },
  en: {
    eyebrow: "Gamification",
    title: "Leaderboard",
    intro: "The live teacher leaderboard and every CoTeach rank. Places follow practice quality (out of 5); activity is shown separately. Demo reviews do not count.",
    leadersKicker: "Teacher leaderboard",
    leadersTitle: "Who is ahead right now",
    livePill: "Live ranking",
    filterAll: "All",
    filterSchool: "School",
    filterUniversity: "University",
    filterOnline: "Online courses",
    colPlace: "#",
    colTeacher: "Teacher",
    colScore: "Practice quality",
    colContext: "Where they teach",
    colExperience: "Experience",
    colLessons: "Activity: lessons",
    contextSchool: "School",
    contextUniversity: "University",
    contextOnline: "Online courses",
    expLt1: "under 1 year",
    exp13: "1–3 years",
    exp37: "3–7 years",
    exp7: "7+ years",
    emptyTitle: "Be the first on the leaderboard",
    emptyText: "No teachers with reviewed lessons are on the board yet. Review your first lesson and you can appear here.",
    emptyCta: "Review a lesson",
    ranksKicker: "Ranks table",
    ranksTitle: "How teachers level up in CoTeach",
    ranksFormula: "Your rank depends only on practice quality over your last 10 lessons. Your first 5 scored lessons form your baseline.",
    ranksCalibration: "Baseline forming",
    scoreOutOf: "out of 5",
    youLabel: "You",
    yourPlace: "Your place in this table: {n}",
    hiddenPlace: "You are hidden from the leaderboard. You can change this in your profile.",
    loadError: "Could not load the leaderboard. Please refresh the page.",
  },
};

const leaderboardState = { context: "all", ranks: null, board: null, bound: false };

function lt() {
  const lang = (typeof state !== "undefined" && state.lang) || localStorage.getItem("coteach.lang") || "ru";
  return LEADERBOARD_I18N[lang] || LEADERBOARD_I18N.ru;
}

function boardLang() {
  return (typeof state !== "undefined" && state.lang) || localStorage.getItem("coteach.lang") || "ru";
}

function applyLeaderboardCopy() {
  const pack = lt();
  document.querySelectorAll("[data-li18n]").forEach((el) => {
    const key = el.getAttribute("data-li18n");
    if (pack[key]) el.textContent = pack[key];
  });
}

function contextLabelApp(value) {
  const pack = lt();
  return ({ school: pack.contextSchool, university: pack.contextUniversity, online_courses: pack.contextOnline }[value]) || value || "—";
}

function experienceLabelApp(value) {
  const pack = lt();
  return ({ "<1": pack.expLt1, "1-3": pack.exp13, "3-7": pack.exp37, "7+": pack.exp7 }[value]) || value || "—";
}

function rankTitleApp(rank) {
  const lang = boardLang();
  if (!rank || rank.level == null) return lt().ranksCalibration;
  if (rank.title && typeof rank.title === "object") return rank.title[lang] || rank.title.ru || "";
  if (typeof rank.title === "string") return rank.title;
  const catalog = leaderboardState.ranks;
  if (catalog && catalog.levels[rank.level]) {
    const titles = catalog.levels[rank.level].title;
    return titles[lang] || titles.ru;
  }
  return "";
}

function rankColorApp(rank) {
  if (rank && rank.color) return rank.color;
  const catalog = leaderboardState.ranks;
  if (rank && rank.level != null && catalog && catalog.levels[rank.level]) return catalog.levels[rank.level].color;
  return "#94A3B8";
}

function renderAppRanks() {
  const grid = document.getElementById("app-ranks-grid");
  const formula = document.getElementById("app-ranks-formula");
  const pack = lt();
  const lang = boardLang();
  const catalog = leaderboardState.ranks;
  if (formula) formula.textContent = (catalog && catalog.formula && (catalog.formula[lang] || catalog.formula.ru)) || pack.ranksFormula;
  if (!grid) return;
  if (!catalog) { grid.innerHTML = ""; return; }
  const currentLevel = leaderboardState.board && typeof accountState !== "undefined" && accountState.user
    ? (leaderboardState.board.entries.find((row) => row.is_current) || {}).rank
    : null;
  grid.innerHTML = catalog.levels.map((item) => {
    const title = item.title[lang] || item.title.ru;
    const criteria = item.criteria[lang] || item.criteria.ru;
    const description = item.description[lang] || item.description.ru;
    const current = currentLevel && currentLevel.level === item.level;
    return `<article class="rank-tile${current ? " is-current" : ""}" style="--rank-color:${esc(item.color)}">
      <span class="rank-tile-level">${item.level + 1}</span>
      <h4>${esc(title)}</h4>
      <p class="rank-tile-criteria">${esc(criteria)}</p>
      <p>${esc(description)}</p>
    </article>`;
  }).join("");
}

function renderAppLeaderboard() {
  applyLeaderboardCopy();
  const wrap = document.getElementById("app-leaderboard-table");
  const empty = document.getElementById("app-leaderboard-empty");
  const live = document.getElementById("app-leaderboard-live");
  const note = document.getElementById("app-leaderboard-position");
  const pack = lt();
  const lang = boardLang();
  const data = leaderboardState.board;
  const rows = (data && data.entries) || [];
  if (live) live.classList.toggle("hidden", !rows.length);
  if (empty) empty.classList.toggle("hidden", rows.length > 0);
  if (note) {
    if (data && data.current_user_position) {
      note.textContent = pack.yourPlace.replace("{n}", String(data.current_user_position));
      note.classList.remove("hidden");
    } else if (typeof accountState !== "undefined" && accountState.user && accountState.user.show_in_leaderboard === false) {
      note.textContent = pack.hiddenPlace;
      note.classList.remove("hidden");
    } else {
      note.textContent = "";
      note.classList.add("hidden");
    }
  }
  if (!wrap) return;
  if (!rows.length) { wrap.innerHTML = ""; return; }
  const pretty = (value) => (value == null ? "—" : Number(value).toLocaleString(lang === "kk" ? "kk-KZ" : lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 }));
  wrap.innerHTML = `<table class="board-table">
    <thead>
      <tr>
        <th>${esc(pack.colPlace)}</th>
        <th>${esc(pack.colTeacher)}</th>
        <th>${esc(pack.colScore)}</th>
        <th>${esc(pack.colContext)}</th>
        <th>${esc(pack.colExperience)}</th>
        <th>${esc(pack.colLessons)}</th>
      </tr>
    </thead>
    <tbody>
      ${rows.map((row) => {
        const you = row.is_current ? `<span class="you-pill">${esc(pack.youLabel)}</span>` : "";
        return `<tr class="${row.is_current ? "is-you" : ""}">
          <td data-label="${esc(pack.colPlace)}"><span class="board-place">${row.position}</span></td>
          <td data-label="${esc(pack.colTeacher)}"><div class="board-teacher"><strong>${esc(row.display_name)}</strong>${you}<span class="rank-chip" style="--rank-color:${esc(rankColorApp(row.rank))}">${esc(rankTitleApp(row.rank))}</span></div></td>
          <td data-label="${esc(pack.colScore)}"><strong class="board-score">${esc(pretty(row.avg_score))}</strong> <span class="board-scale">/ 5</span></td>
          <td data-label="${esc(pack.colContext)}">${esc(contextLabelApp(row.teaching_context))}</td>
          <td data-label="${esc(pack.colExperience)}">${esc(experienceLabelApp(row.experience_years))}</td>
          <td data-label="${esc(pack.colLessons)}">${esc(row.lessons_count)}</td>
        </tr>`;
      }).join("")}
    </tbody>
  </table>`;
  if (typeof refreshIcons === "function") refreshIcons();
}

async function loadAppLeaderboard() {
  const error = document.getElementById("leaderboard-error");
  if (error) { error.classList.add("hidden"); error.textContent = ""; }
  try {
    const [ranksRes, boardRes] = await Promise.all([
      fetch("/api/ranks"),
      fetch(`/api/leaderboard?context=${encodeURIComponent(leaderboardState.context)}&limit=20&language=${encodeURIComponent(boardLang())}`),
    ]);
    if (ranksRes.ok) leaderboardState.ranks = await ranksRes.json();
    if (!boardRes.ok) throw new Error();
    leaderboardState.board = await boardRes.json();
    renderAppRanks();
    renderAppLeaderboard();
  } catch (err) {
    if (error) { error.textContent = lt().loadError; error.classList.remove("hidden"); }
  }
}

function initLeaderboard() {
  applyLeaderboardCopy();
  if (leaderboardState.bound) {
    loadAppLeaderboard();
    return;
  }
  leaderboardState.bound = true;
  document.querySelectorAll("[data-app-board-context]").forEach((btn) => {
    btn.addEventListener("click", () => {
      leaderboardState.context = btn.getAttribute("data-app-board-context") || "all";
      document.querySelectorAll("[data-app-board-context]").forEach((el) => el.classList.toggle("is-active", el === btn));
      loadAppLeaderboard();
    });
  });
  const start = document.getElementById("app-leaderboard-start");
  if (start) start.addEventListener("click", () => { if (typeof setView === "function") setView("analyze"); });
  loadAppLeaderboard();
}
