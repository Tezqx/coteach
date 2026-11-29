(() => {
  const LANG_KEY = "coteach.lang";
  const I18N = {
    ru: {
      title: "CoTeach — ИИ-коуч для роста учителя после каждого урока",
      description: "Разбор планов, лекций и аудиозанятий для школы, вуза и онлайн-курсов плюс персональный план развития за пару минут. Для преподавателей Казахстана и не только.",
      navLabel: "Разделы сайта",
      langLabel: "Язык",
      menuLabel: "Меню",
      previewsLabel: "Возможности CoTeach",
      audioChartLabel: "Баланс речи на уроке",
      navAbout: "О проекте",
      navProblems: "Проблемы",
      navHow: "Как работает",
      navContacts: "Контакты",
      navAudience: "Для кого",
      openApp: "Открыть CoTeach →",
      heroEyebrow: "Для учителей школ, вузов и онлайн-курсов",
      heroTitle: "ИИ-коуч для роста учителя после каждого урока",
      heroLede: "Разбор планов, лекций и аудиозанятий для школы, вуза и онлайн-курсов — плюс персональный план развития за пару минут.",
      tryFree: "Попробовать бесплатно →",
      seeHow: "Как это работает",
      heroImageAlt: "Объёмная учительская доска с надписью CoTeach, написанной мелом",
      cardScoreKicker: "Разбор урока",
      cardScoreTitle: "Оценка урока",
      cardScoreItem1: "Ясные цели урока",
      cardScoreItem2: "Вопросы высокого уровня",
      cardScoreItem3: "Время на практику",
      cardAudioKicker: "Запись занятия",
      cardAudioTitle: "Аудиоаналитика",
      teacher: "Учитель",
      students: "Обучающиеся",
      silence: "Тишина",
      cardPlanKicker: "Следующий шаг",
      cardPlanTitle: "План роста",
      step1Title: "Разбор урока",
      step1Text: "Сильные стороны и точки роста",
      step2Title: "Фокус недели",
      step2Text: "Больше открытых вопросов",
      step3Title: "Повторная практика",
      step3Text: "Новый урок и сравнение прогресса",
      aboutEyebrow: "Кто мы",
      aboutTitle: "О проекте",
      aboutLead: "CoTeach — ИИ-коуч профессионального роста для преподавателей школ, университетов и онлайн-курсов в Казахстане и за его пределами. Он помогает разбирать занятия бережно и по делу: не как проверка сверху, а как спокойный диалог о практике.",
      aboutPoint1Title: "Қазақша, русский, English",
      aboutPoint1Text: "Интерфейс и обратная связь на трёх языках — учитель выбирает тот, на котором ему удобнее думать о своём уроке.",
      aboutPoint2Title: "Личные аккаунты",
      aboutPoint2Text: "Разборы, аудиоаналитика и программа роста хранятся в частном профиле учителя — это его рабочее пространство, а не витрина для инспекции.",
      aboutPoint3Title: "Коучинг вместо проверки",
      aboutPoint3Text: "CoTeach отмечает сильное, точно называет, что улучшить, и предлагает следующий шаг. Без ярлыков и давления сверху.",
      audienceEyebrow: "Для кого",
      audienceTitle: "Для кого подходит",
      audienceDek: "Один и тот же коуч — разные контексты. На старте вы рассказываете, где преподаёте, и рекомендации подстраиваются под школу, университет или онлайн-курсы.",
      audienceSchoolTitle: "Школа",
      audienceSchoolText: "Планы уроков, живой класс и возрастные задачи 1–11 классов. Коуч помогает с вовлечением, структурой и понятными целями.",
      audienceUniversityTitle: "Университет",
      audienceUniversityText: "Лекции, семинары и практика. Акцент на глубине аргументации, дискуссии и связи теории с профессиональной задачей.",
      audienceOnlineTitle: "Онлайн-школа / курсы",
      audienceOnlineText: "Вебинары и дистанционные занятия. Коуч подсказывает, как удерживать внимание на экране и делать занятие интерактивным.",
      problemsEyebrow: "Зачем это нужно",
      problemsTitle: "Какие проблемы решаем",
      problemsDek: "Учитель редко получает быструю и конкретную обратную связь по живому уроку. CoTeach закрывает этот разрыв.",
      painLabel: "Сложность",
      pain1: "Обратная связь приходит редко и слишком поздно",
      solve1: "CoTeach разбирает план или запись урока за несколько минут и даёт оценку по понятным критериям.",
      pain2: "Трудно увидеть, сколько говорят учитель и ученики",
      solve2: "Аудиоаналитика показывает баланс речи, паузы и динамику занятия — как зеркало живого класса.",
      pain3: "Проверка урока часто ощущается как инспекция",
      solve3: "CoTeach работает как поддерживающий коуч: без ярлыков, с акцентом на рост, а не на контроль.",
      pain4: "После замечаний нет ясного плана, что делать дальше",
      solve4: "Персональная программа роста ставит фокус на неделю и помогает отслеживать прогресс от урока к уроку.",
      howEyebrow: "Три шага",
      howTitle: "Как это работает",
      howDek: "От материала урока — к ясной обратной связи и следующему шагу в практике.",
      how1Title: "Загрузите урок",
      how1Text: "План урока, лекцию или вебинар в PDF, DOCX, PPTX или TXT — либо аудиозапись занятия с телефона.",
      how2Title: "Получите разбор",
      how2Text: "Структурированная обратная связь по критериям и аналитика времени речи преподавателя и обучающихся.",
      how3Title: "Растите по плану",
      how3Text: "Следуйте персональной программе роста и смотрите, как меняется практика от урока к уроку.",
      ctaEyebrow: "Готовы попробовать",
      ctaTitle: "Разберите первый урок уже сегодня",
      ctaText: "Откройте CoTeach, расскажите, где преподаёте, загрузите план или аудио — и получите бережный разбор с понятным следующим шагом.",
      ctaButton: "Открыть CoTeach →",
      contactKicker: "Проект",
      kazakhstan: "Казахстан",
      contactAbout: "ИИ-коуч профессионального роста для учителей школ, вузов и онлайн-курсов. Открытый код и развитие проекта — в публичном репозитории.",
      contactLinks: "Связь",
      contactTitle: "Контакты",
      contactText: "Публичная точка входа сейчас — GitHub. Почту и Telegram добавим сюда, как только они будут готовы для учителей.",
    },
    kk: {
      title: "CoTeach — Әр сабақтан кейін мұғалімнің өсуіне көмектесетін ЖИ-коуч",
      description: "Мектеп, университет және онлайн-курстарға арналған жоспар, дәріс пен аудиожазбаны талдау және жеке даму жоспары — бірнеше минутта. Қазақстан оқытушыларына және одан тысқары.",
      navLabel: "Бөлімдер",
      langLabel: "Тіл",
      menuLabel: "Мәзір",
      previewsLabel: "CoTeach мүмкіндіктері",
      audioChartLabel: "Сабақтағы сөйлеу балансы",
      navAbout: "Жоба туралы",
      navProblems: "Мәселелер",
      navHow: "Қалай жұмыс істейді",
      navContacts: "Байланыс",
      navAudience: "Кімге арналған",
      openApp: "CoTeach ашу →",
      heroEyebrow: "Мектеп, жоғары оқу орны және онлайн-курс оқытушыларына",
      heroTitle: "Әр сабақтан кейін мұғалімнің өсуіне көмектесетін ЖИ-коуч",
      heroLede: "Мектеп, университет және онлайн-курстарға арналған жоспар, дәріс пен аудиожазбаны талдау — және жеке даму жоспары, бірнеше минутта.",
      tryFree: "Тегін байқап көру →",
      seeHow: "Қалай жұмыс істейді",
      heroImageAlt: "Бормен CoTeach деп жазылған көлемді мұғалім тақтасы",
      cardScoreKicker: "Сабақ талдауы",
      cardScoreTitle: "Сабақ бағасы",
      cardScoreItem1: "Сабақтың айқын мақсаттары",
      cardScoreItem2: "Жоғары деңгейлі сұрақтар",
      cardScoreItem3: "Практикаға берілген уақыт",
      cardAudioKicker: "Сабақ жазбасы",
      cardAudioTitle: "Аудиоаналитика",
      teacher: "Мұғалім",
      students: "Білім алушылар",
      silence: "Тыныштық",
      cardPlanKicker: "Келесі қадам",
      cardPlanTitle: "Өсу жоспары",
      step1Title: "Сабақ талдауы",
      step1Text: "Күшті тұстар мен өсу нүктелері",
      step2Title: "Апта фокусы",
      step2Text: "Ашық сұрақтарды көбейту",
      step3Title: "Қайта практика",
      step3Text: "Жаңа сабақ және прогресті салыстыру",
      aboutEyebrow: "Біз кімбіз",
      aboutTitle: "Жоба туралы",
      aboutLead: "CoTeach — мектеп, университет және онлайн-курс оқытушыларына арналған кәсіби дамудың ЖИ-коучі. Ол сабақты жоғарыдан тексермей, ұқыпты әрі нақты талдауға көмектеседі: бұл тәжірибе туралы байыпты диалог.",
      aboutPoint1Title: "Қазақша, орысша, English",
      aboutPoint1Text: "Интерфейс пен кері байланыс үш тілде — мұғалім сабағы туралы ойлауға ыңғайлы тілді өзі таңдайды.",
      aboutPoint2Title: "Жеке аккаунттар",
      aboutPoint2Text: "Талдаулар, аудиоаналитика және өсу бағдарламасы мұғалімнің жеке профилінде сақталады. Бұл оның жұмыс кеңістігі, инспекцияға арналған көрме емес.",
      aboutPoint3Title: "Тексеру емес, коучинг",
      aboutPoint3Text: "CoTeach күшті тұсты атап, нені жақсарту керектігін нақты айтып, келесі қадамды ұсынады. Жарлықсыз, қысымсыз.",
      audienceEyebrow: "Кімге арналған",
      audienceTitle: "Кімге пайдалы",
      audienceDek: "Бір коуч — әртүрлі контекст. Бастапқыда қайда сабақ беретініңізді айтасыз, ұсыныстар мектепке, университетке немесе онлайн-курстарға бейімделеді.",
      audienceSchoolTitle: "Мектеп",
      audienceSchoolText: "Сабақ жоспарлары, тірі сынып және 1–11 сынып жасына сай міндеттер. Коуч тартқыштық, құрылым және айқын мақсаттар бойынша көмектеседі.",
      audienceUniversityTitle: "Университет",
      audienceUniversityText: "Дәрістер, семинарлар және практика. Негізгі назар — дәлелдеу тереңдігі, пікірталас және теорияны кәсіби міндетпен байланыстыру.",
      audienceOnlineTitle: "Онлайн-мектеп / курстар",
      audienceOnlineText: "Вебинарлар мен қашықтан сабақтар. Коуч экрандағы назарды ұстауға және сабақты интерактивті етуге кеңес береді.",
      problemsEyebrow: "Не үшін керек",
      problemsTitle: "Қандай мәселелерді шешеміз",
      problemsDek: "Мұғалім тірі сабақ бойынша жылдам әрі нақты кері байланысты сирек алады. CoTeach осы олқылықты жабады.",
      painLabel: "Қиындық",
      pain1: "Кері байланыс сирек және кеш келеді",
      solve1: "CoTeach сабақ жоспарын немесе жазбаны бірнеше минутта талдап, түсінікті критерийлер бойынша баға береді.",
      pain2: "Мұғалім мен оқушының қанша сөйлейтінін көру қиын",
      solve2: "Аудиоаналитика сөйлеу балансын, паузаларды және сабақ ырғағын көрсетеді — тірі сыныптың айнасы іспетті.",
      pain3: "Сабақты тексеру жиі инспекциядай сезіледі",
      solve3: "CoTeach қолдау көрсететін коуч ретінде жұмыс істейді: бақылау емес, өсуге баса назар аударады.",
      pain4: "Ескертуден кейін не істеу керектігі белгісіз",
      solve4: "Жеке өсу бағдарламасы апталық фокус қойып, сабақтан сабаққа прогресті қадағалауға көмектеседі.",
      howEyebrow: "Үш қадам",
      howTitle: "Қалай жұмыс істейді",
      howDek: "Сабақ материалынан — түсінікті кері байланысқа және тәжірибедегі келесі қадамға.",
      how1Title: "Сабақты жүктеңіз",
      how1Text: "PDF, DOCX, PPTX немесе TXT форматындағы сабақ жоспары, дәріс не вебинар — немесе телефоннан түсірілген аудиожазба.",
      how2Title: "Талдау алыңыз",
      how2Text: "Критерийлер бойынша құрылымды кері байланыс және оқытушы мен білім алушы сөйлеу уақытының аналитикасы.",
      how3Title: "Жоспармен өсіңіз",
      how3Text: "Жеке өсу бағдарламасын орындап, тәжірибенің сабақтан сабаққа қалай өзгеретінін көріңіз.",
      ctaEyebrow: "Байқап көруге дайынсыз ба",
      ctaTitle: "Алғашқы сабақты бүгін-ақ талдаңыз",
      ctaText: "CoTeach-ты ашып, қайда сабақ беретініңізді айтыңыз, жоспар немесе аудио жүктеңіз — ұқыпты талдау мен түсінікті келесі қадамды аласыз.",
      ctaButton: "CoTeach ашу →",
      contactKicker: "Жоба",
      kazakhstan: "Қазақстан",
      contactAbout: "Мектеп, жоғары оқу орны және онлайн-курс мұғалімдеріне арналған кәсіби дамудың ЖИ-коучі. Ашық код және жобаның дамуы — жария репозиторийде.",
      contactLinks: "Байланыс",
      contactTitle: "Байланыс",
      contactText: "Қазіргі жария кіру нүктесі — GitHub. Пошта мен Telegram мұғалімдерге дайын болғанда осында пайда болады.",
    },
    en: {
      title: "CoTeach — an AI coach that helps teachers grow after every lesson",
      description: "Lesson-plan, lecture, and audio review for schools, universities, and online courses, plus a personal growth plan — in a few minutes. Built for teachers in Kazakhstan and beyond.",
      navLabel: "Site sections",
      langLabel: "Language",
      menuLabel: "Menu",
      previewsLabel: "CoTeach previews",
      audioChartLabel: "Classroom talk-time balance",
      navAbout: "About",
      navProblems: "Problems",
      navHow: "How it works",
      navContacts: "Contact",
      navAudience: "Who it’s for",
      openApp: "Open CoTeach →",
      heroEyebrow: "For school, university, and online-course teachers",
      heroTitle: "An AI coach that helps teachers grow after every lesson",
      heroLede: "Review plans, lectures, and audio sessions for school, university, or online courses — plus a personal growth plan, in a few minutes.",
      tryFree: "Try it free →",
      seeHow: "How it works",
      heroImageAlt: "A 3D classroom chalkboard with CoTeach written in chalk",
      cardScoreKicker: "Lesson review",
      cardScoreTitle: "Lesson score",
      cardScoreItem1: "Clear lesson goals",
      cardScoreItem2: "Higher-order questions",
      cardScoreItem3: "Time for practice",
      cardAudioKicker: "Class recording",
      cardAudioTitle: "Audio analytics",
      teacher: "Teacher",
      students: "Learners",
      silence: "Silence",
      cardPlanKicker: "Next step",
      cardPlanTitle: "Growth plan",
      step1Title: "Lesson review",
      step1Text: "Strengths and growth points",
      step2Title: "Weekly focus",
      step2Text: "More open questions",
      step3Title: "Practice again",
      step3Text: "A new lesson and a progress comparison",
      aboutEyebrow: "Who we are",
      aboutTitle: "About the project",
      aboutLead: "CoTeach is an AI professional-growth coach for teachers in schools, universities, and online courses in Kazakhstan and beyond. It reviews sessions with care and precision — not as a top-down inspection, but as a calm conversation about practice.",
      aboutPoint1Title: "Kazakh, Russian, and English",
      aboutPoint1Text: "The interface and feedback work in three languages, so a teacher can reflect in the one that feels most natural.",
      aboutPoint2Title: "Private accounts",
      aboutPoint2Text: "Reviews, audio analytics, and the growth program live in the teacher’s private profile — a workspace, not a showcase for inspection.",
      aboutPoint3Title: "Coaching, not inspection",
      aboutPoint3Text: "CoTeach names what already works, says exactly what to improve, and offers a next step. No labels, no pressure from above.",
      audienceEyebrow: "Who it’s for",
      audienceTitle: "Built for every teaching setting",
      audienceDek: "One coach, three contexts. At sign-up you say where you teach, and the feedback adapts for school, university, or online courses.",
      audienceSchoolTitle: "School",
      audienceSchoolText: "Lesson plans, live classrooms, and age-appropriate work for grades 1–11. The coach helps with engagement, structure, and clear goals.",
      audienceUniversityTitle: "University",
      audienceUniversityText: "Lectures, seminars, and practicals. The focus is on academic depth, discussion, and linking theory to professional practice.",
      audienceOnlineTitle: "Online school / courses",
      audienceOnlineText: "Webinars and remote sessions. The coach helps hold attention on screen and keep the session interactive.",
      problemsEyebrow: "Why it matters",
      problemsTitle: "Problems we solve",
      problemsDek: "Teachers rarely get fast, specific feedback on a live lesson. CoTeach closes that gap.",
      painLabel: "The challenge",
      pain1: "Feedback arrives rarely, and usually too late",
      solve1: "CoTeach reviews a plan or recording in minutes and scores it against clear criteria.",
      pain2: "It’s hard to see how much the teacher talks versus the students",
      solve2: "Audio analytics show talk-time balance, pauses, and the rhythm of the lesson — a mirror of the live classroom.",
      pain3: "Lesson review often feels like an inspection",
      solve3: "CoTeach works as a supportive coach: no labels, with the emphasis on growth rather than control.",
      pain4: "After comments, there is no clear plan for what to do next",
      solve4: "A personal growth program sets a weekly focus and helps track progress from lesson to lesson.",
      howEyebrow: "Three steps",
      howTitle: "How it works",
      howDek: "From a lesson artifact to clear feedback and a practical next step.",
      how1Title: "Upload a lesson",
      how1Text: "A lesson plan, lecture, or webinar as PDF, DOCX, PPTX, or TXT — or an audio recording from your phone.",
      how2Title: "Get a review",
      how2Text: "Structured criteria-based feedback, plus analytics of teacher and learner talk time.",
      how3Title: "Follow a growth plan",
      how3Text: "Work through a personal program and watch your practice change from lesson to lesson.",
      ctaEyebrow: "Ready to try",
      ctaTitle: "Review your first lesson today",
      ctaText: "Open CoTeach, tell us where you teach, upload a plan or an audio file, and get a careful review with a clear next step.",
      ctaButton: "Open CoTeach →",
      contactKicker: "The project",
      kazakhstan: "Kazakhstan",
      contactAbout: "An AI professional-growth coach for school, university, and online-course teachers. The open source and the project’s development live in the public repository.",
      contactLinks: "Get in touch",
      contactTitle: "Contact",
      contactText: "The public entry point today is GitHub. We’ll add email and Telegram here once they are ready for teachers.",
    },
  };

  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const saved = localStorage.getItem(LANG_KEY);
  let lang = saved && I18N[saved] ? saved : "ru";

  function applyLang(next) {
    lang = next;
    localStorage.setItem(LANG_KEY, lang);
    const pack = I18N[lang];
    document.documentElement.lang = lang === "kk" ? "kk" : lang;
    document.title = pack.title;
    const desc = document.querySelector('meta[name="description"]');
    if (desc) desc.setAttribute("content", pack.description);
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (pack[key]) el.textContent = pack[key];
    });
    document.querySelectorAll("[data-i18n-aria]").forEach((el) => {
      const key = el.getAttribute("data-i18n-aria");
      if (pack[key]) el.setAttribute("aria-label", pack[key]);
    });
    document.querySelectorAll("[data-i18n-alt]").forEach((el) => {
      const key = el.getAttribute("data-i18n-alt");
      if (pack[key]) el.setAttribute("alt", pack[key]);
    });
    document.querySelectorAll("[data-set-lang]").forEach((btn) => {
      btn.classList.toggle("is-active", btn.getAttribute("data-set-lang") === lang);
    });
  }

  applyLang(lang);

  document.querySelectorAll("[data-set-lang]").forEach((btn) => {
    btn.addEventListener("click", () => applyLang(btn.getAttribute("data-set-lang")));
  });

  const menuBtn = document.getElementById("menu-toggle");
  const navLinks = document.getElementById("nav-links");
  function closeMenu() {
    if (!menuBtn || !navLinks) return;
    menuBtn.setAttribute("aria-expanded", "false");
    navLinks.classList.remove("is-open");
  }
  menuBtn?.addEventListener("click", () => {
    const open = menuBtn.getAttribute("aria-expanded") !== "true";
    menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    navLinks.classList.toggle("is-open", open);
  });
  navLinks?.querySelectorAll("a").forEach((a) => a.addEventListener("click", closeMenu));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeMenu(); });

  const bar = document.getElementById("scroll-bar");
  const sectionIds = ["about", "problems", "how", "contacts"];
  function onScroll() {
    const doc = document.documentElement;
    const max = doc.scrollHeight - doc.clientHeight;
    const p = max > 0 ? (doc.scrollTop || document.body.scrollTop) / max : 0;
    if (bar) bar.style.width = `${Math.min(100, Math.max(0, p * 100))}%`;
    const fromTop = 240;
    let current = "";
    sectionIds.forEach((id) => {
      const el = document.getElementById(id);
      if (el && el.getBoundingClientRect().top <= fromTop) current = id;
    });
    navLinks?.querySelectorAll("a").forEach((a) => {
      a.classList.toggle("is-active", current && a.getAttribute("href") === `#${current}`);
    });
  }
  document.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  const revealIO = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("is-visible");
      if (!reduce) revealIO.unobserve(entry.target);
    });
  }, { threshold: 0.18, rootMargin: "0px 0px -8% 0px" });

  document.querySelectorAll(".reveal").forEach((el) => {
    if (reduce) el.classList.add("is-visible");
    else revealIO.observe(el);
  });

  const previews = document.querySelector(".previews");
  const ringCard = document.querySelector('[data-animate="ring"]');
  const barsCard = document.querySelector('[data-animate="bars"]');
  const stepsCard = document.querySelector('[data-animate="steps"]');
  const ringCircle = ringCard && ringCard.querySelector(".score-ring .value");
  const ringLabel = ringCard && ringCard.querySelector("[data-count]");
  const barRows = [...(barsCard ? barsCard.querySelectorAll(".bar-row") : [])].map((row) => ({
    fill: row.querySelector(".bar-fill"),
    label: row.querySelector("[data-count]"),
    target: Number((row.querySelector("[data-count]") || {}).getAttribute?.("data-count") || 0),
  }));
  const stepItems = [...(stepsCard ? stepsCard.querySelectorAll(".milestones li") : [])];
  const stepLine = stepsCard && stepsCard.querySelector(".milestone-line-fill");
  const stepThresholds = [0.20, 0.55, 0.85];
  const barSpans = [[0.05, 0.85], [0.15, 0.92], [0.25, 1]];

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }
  function span(p, a, b) {
    return clamp((p - a) / (b - a), 0, 1);
  }

  function computeProgress() {
    if (!previews) return 0;
    // At the very top of the page the metrics stay clearly empty.
    if (window.scrollY <= 5) return 0;
    const rect = previews.getBoundingClientRect();
    const vh = window.innerHeight || 1;
    const start = vh * 0.90;
    const end = vh * 0.12;
    const positional = clamp((start - rect.top) / Math.max(start - end, 1), 0, 1);
    const gate = clamp((window.scrollY - 5) / 40, 0, 1);
    return positional * gate;
  }

  function applyProgress(p) {
    if (previews) previews.dataset.scrub = p.toFixed(3);
    if (ringCircle) {
      ringCircle.style.strokeDasharray = "92 100";
      ringCircle.style.strokeDashoffset = (92 * (1 - p)).toFixed(3);
    }
    if (ringLabel) ringLabel.textContent = (4.6 * p).toFixed(1);
    barRows.forEach((row, i) => {
      const t = span(p, barSpans[i][0], barSpans[i][1]);
      const value = row.target * t;
      if (row.fill) row.fill.style.width = `${value}%`;
      if (row.label) row.label.textContent = `${Math.round(value)}%`;
    });
    if (stepLine) stepLine.style.height = `${(span(p, 0.05, 0.95) * 100).toFixed(2)}%`;
    stepItems.forEach((item, i) => item.classList.toggle("is-done", p >= stepThresholds[i]));
  }

  // Always scrub the preview metrics with the scroll, even when the OS
  // asks for reduced motion (common on Windows battery saver). Decorative
  // continuous motion such as the chalkboard tilt stays gated below.
  let current = 0;
  applyProgress(0);
  const tick = () => {
    const target = computeProgress();
    current += (target - current) * 0.18;
    if (Math.abs(target - current) < 0.002 || (target === 0 && current < 0.02)) current = target;
    applyProgress(current);
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);

  const tilt = document.getElementById("hero-tilt");
  if (tilt && !reduce) {
    let px = 0, py = 0, tx = 0, ty = 0, sy = 0;
    const visual = tilt.closest(".hero-visual");
    visual?.addEventListener("pointermove", (e) => {
      const r = visual.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - 0.5;
      const y = (e.clientY - r.top) / r.height - 0.5;
      tx = x * 8;
      ty = y * -6;
    });
    visual?.addEventListener("pointerleave", () => { tx = 0; ty = 0; });
    const loop = () => {
      px += (tx - px) * 0.08;
      py += (ty - py) * 0.08;
      const rect = tilt.getBoundingClientRect();
      const mid = rect.top + rect.height / 2;
      const targetSy = Math.max(-28, Math.min(28, (window.innerHeight / 2 - mid) * 0.06));
      sy += (targetSy - sy) * 0.08;
      tilt.style.transform = `translate3d(0, ${sy}px, 0) rotateX(${py}deg) rotateY(${px}deg)`;
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
})();
