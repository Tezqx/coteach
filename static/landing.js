(() => {
  const LANG_KEY = "coteach.lang";
  const I18N = {
    ru: {
      title: "CoTeach — ИИ-коуч для роста учителя после каждого урока",
      description: "Разбор планов и аудио уроков, баланс речи в классе и персональный план развития за пару минут. Для учителей Казахстана и не только.",
      navLabel: "Разделы сайта",
      langLabel: "Язык",
      menuLabel: "Меню",
      previewsLabel: "Возможности CoTeach",
      audioChartLabel: "Баланс речи на уроке",
      navAbout: "О проекте",
      navProblems: "Проблемы",
      navHow: "Как работает",
      navContacts: "Контакты",
      openApp: "Открыть CoTeach →",
      heroEyebrow: "Для учителей Казахстана и не только",
      heroTitle: "ИИ-коуч для роста учителя после каждого урока",
      heroLede: "Разбор планов и аудио уроков, баланс речи в классе и персональный план развития за пару минут.",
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
      students: "Ученики",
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
      aboutLead: "CoTeach — ИИ-коуч профессионального роста, созданный для учителей Казахстана и других стран. Он помогает разбирать уроки бережно и по делу: не как проверка сверху, а как спокойный диалог о практике.",
      aboutPoint1Title: "Қазақша, русский, English",
      aboutPoint1Text: "Интерфейс и обратная связь на трёх языках — учитель выбирает тот, на котором ему удобнее думать о своём уроке.",
      aboutPoint2Title: "Личные аккаунты",
      aboutPoint2Text: "Разборы, аудиоаналитика и программа роста хранятся в частном профиле учителя — это его рабочее пространство, а не витрина для инспекции.",
      aboutPoint3Title: "Коучинг вместо проверки",
      aboutPoint3Text: "CoTeach отмечает сильное, точно называет, что улучшить, и предлагает следующий шаг. Без ярлыков и давления сверху.",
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
      how1Text: "План занятия в PDF, DOCX, PPTX или TXT — либо аудиозапись урока с телефона.",
      how2Title: "Получите разбор",
      how2Text: "Структурированная обратная связь по критериям и аналитика времени речи учителя и учеников.",
      how3Title: "Растите по плану",
      how3Text: "Следуйте персональной программе роста и смотрите, как меняется практика от урока к уроку.",
      ctaEyebrow: "Готовы попробовать",
      ctaTitle: "Разберите первый урок уже сегодня",
      ctaText: "Откройте CoTeach, загрузите план или аудио — и получите бережный разбор с понятным следующим шагом.",
      ctaButton: "Открыть CoTeach →",
      contactKicker: "Проект",
      kazakhstan: "Казахстан",
      contactAbout: "ИИ-коуч профессионального роста для учителей. Открытый код и развитие проекта — в публичном репозитории.",
      contactLinks: "Связь",
      contactTitle: "Контакты",
      contactText: "Публичная точка входа сейчас — GitHub. Почту и Telegram добавим сюда, как только они будут готовы для учителей.",
    },
    kk: {
      title: "CoTeach — Әр сабақтан кейін мұғалімнің өсуіне көмектесетін ЖИ-коуч",
      description: "Сабақ жоспарлары мен аудиожазбаларды талдау, сыныптағы сөйлеу балансы және жеке даму жоспары — бірнеше минутта. Қазақстан мұғалімдеріне және одан тысқары.",
      navLabel: "Бөлімдер",
      langLabel: "Тіл",
      menuLabel: "Мәзір",
      previewsLabel: "CoTeach мүмкіндіктері",
      audioChartLabel: "Сабақтағы сөйлеу балансы",
      navAbout: "Жоба туралы",
      navProblems: "Мәселелер",
      navHow: "Қалай жұмыс істейді",
      navContacts: "Байланыс",
      openApp: "CoTeach ашу →",
      heroEyebrow: "Қазақстан мұғалімдеріне және одан тысқары",
      heroTitle: "Әр сабақтан кейін мұғалімнің өсуіне көмектесетін ЖИ-коуч",
      heroLede: "Сабақ жоспарлары мен аудиожазбаларды талдау, сыныптағы сөйлеу балансы және жеке даму жоспары — бірнеше минутта.",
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
      students: "Оқушылар",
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
      aboutLead: "CoTeach — Қазақстан және басқа ел мұғалімдеріне арналған кәсіби дамудың ЖИ-коучі. Ол сабақты жоғарыдан тексермей, ұқыпты әрі нақты талдауға көмектеседі: бұл тәжірибе туралы байыпты диалог.",
      aboutPoint1Title: "Қазақша, орысша, English",
      aboutPoint1Text: "Интерфейс пен кері байланыс үш тілде — мұғалім сабағы туралы ойлауға ыңғайлы тілді өзі таңдайды.",
      aboutPoint2Title: "Жеке аккаунттар",
      aboutPoint2Text: "Талдаулар, аудиоаналитика және өсу бағдарламасы мұғалімнің жеке профилінде сақталады. Бұл оның жұмыс кеңістігі, инспекцияға арналған көрме емес.",
      aboutPoint3Title: "Тексеру емес, коучинг",
      aboutPoint3Text: "CoTeach күшті тұсты атап, нені жақсарту керектігін нақты айтып, келесі қадамды ұсынады. Жарлықсыз, қысымсыз.",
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
      how1Text: "PDF, DOCX, PPTX немесе TXT форматындағы сабақ жоспары — немесе телефоннан түсірілген аудиожазба.",
      how2Title: "Талдау алыңыз",
      how2Text: "Критерийлер бойынша құрылымды кері байланыс және мұғалім мен оқушы сөйлеу уақытының аналитикасы.",
      how3Title: "Жоспармен өсіңіз",
      how3Text: "Жеке өсу бағдарламасын орындап, тәжірибенің сабақтан сабаққа қалай өзгеретінін көріңіз.",
      ctaEyebrow: "Байқап көруге дайынсыз ба",
      ctaTitle: "Алғашқы сабақты бүгін-ақ талдаңыз",
      ctaText: "CoTeach-ты ашып, жоспар немесе аудио жүктеңіз — ұқыпты талдау мен түсінікті келесі қадамды аласыз.",
      ctaButton: "CoTeach ашу →",
      contactKicker: "Жоба",
      kazakhstan: "Қазақстан",
      contactAbout: "Мұғалімдерге арналған кәсіби дамудың ЖИ-коучі. Ашық код және жобаның дамуы — жария репозиторийде.",
      contactLinks: "Байланыс",
      contactTitle: "Байланыс",
      contactText: "Қазіргі жария кіру нүктесі — GitHub. Пошта мен Telegram мұғалімдерге дайын болғанда осында пайда болады.",
    },
    en: {
      title: "CoTeach — an AI coach that helps teachers grow after every lesson",
      description: "Lesson-plan and audio review, classroom talk-time balance, and a personal growth plan — in a few minutes. Built for teachers in Kazakhstan and beyond.",
      navLabel: "Site sections",
      langLabel: "Language",
      menuLabel: "Menu",
      previewsLabel: "CoTeach previews",
      audioChartLabel: "Classroom talk-time balance",
      navAbout: "About",
      navProblems: "Problems",
      navHow: "How it works",
      navContacts: "Contact",
      openApp: "Open CoTeach →",
      heroEyebrow: "For teachers in Kazakhstan and beyond",
      heroTitle: "An AI coach that helps teachers grow after every lesson",
      heroLede: "Lesson-plan and audio review, classroom talk-time balance, and a personal growth plan — in a few minutes.",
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
      students: "Students",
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
      aboutLead: "CoTeach is an AI professional-growth coach built for teachers in Kazakhstan and beyond. It reviews lessons with care and precision — not as a top-down inspection, but as a calm conversation about practice.",
      aboutPoint1Title: "Kazakh, Russian, and English",
      aboutPoint1Text: "The interface and feedback work in three languages, so a teacher can reflect in the one that feels most natural.",
      aboutPoint2Title: "Private accounts",
      aboutPoint2Text: "Reviews, audio analytics, and the growth program live in the teacher’s private profile — a workspace, not a showcase for inspection.",
      aboutPoint3Title: "Coaching, not inspection",
      aboutPoint3Text: "CoTeach names what already works, says exactly what to improve, and offers a next step. No labels, no pressure from above.",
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
      how1Text: "A lesson plan as PDF, DOCX, PPTX, or TXT — or an audio recording from your phone.",
      how2Title: "Get a review",
      how2Text: "Structured criteria-based feedback, plus analytics of teacher and student talk time.",
      how3Title: "Follow a growth plan",
      how3Text: "Work through a personal program and watch your practice change from lesson to lesson.",
      ctaEyebrow: "Ready to try",
      ctaTitle: "Review your first lesson today",
      ctaText: "Open CoTeach, upload a plan or an audio file, and get a careful review with a clear next step.",
      ctaButton: "Open CoTeach →",
      contactKicker: "The project",
      kazakhstan: "Kazakhstan",
      contactAbout: "An AI professional-growth coach for teachers. The open source and the project’s development live in the public repository.",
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

  // Start chart animations only once the bento cards are clearly in view,
  // so the fill is visible as the user scrolls to them — not already done
  // while they are still reading the hero. A first-fold peek is not enough.
  function cardsReadyToAnimate(card) {
    const r = card.getBoundingClientRect();
    const vh = window.innerHeight || 1;
    const visible = Math.min(r.bottom, vh) - Math.max(r.top, 0);
    const ratio = visible / Math.max(r.height, 1);
    const inFocusBand = r.top < vh * 0.7;
    const scrolled = window.scrollY > 56;
    return ratio >= 0.35 && inFocusBand && (scrolled || r.top < vh * 0.55);
  }

  function startCard(card) {
    if (card.classList.contains("is-in")) return;
    card.classList.add("is-in", "is-visible");
    animateCard(card, false);
    cardIO.unobserve(card);
  }

  const cardIO = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      if (cardsReadyToAnimate(entry.target)) startCard(entry.target);
    });
  }, { threshold: [0.2, 0.35, 0.5, 0.75], rootMargin: "0px 0px -12% 0px" });

  document.addEventListener("scroll", () => {
    document.querySelectorAll("[data-animate]:not(.is-in)").forEach((card) => {
      if (cardsReadyToAnimate(card)) startCard(card);
    });
  }, { passive: true });

  document.querySelectorAll(".reveal").forEach((el) => {
    if (reduce) el.classList.add("is-visible");
    else revealIO.observe(el);
  });

  document.querySelectorAll("[data-animate]").forEach((el) => {
    if (reduce) {
      el.classList.add("is-visible", "is-in");
      animateCard(el, true);
    } else {
      cardIO.observe(el);
    }
  });

  function animateCard(card, instant) {
    const kind = card.getAttribute("data-animate");
    const duration = instant ? 0 : 1600;
    if (kind === "ring") {
      const circle = card.querySelector(".score-ring .value");
      const el = card.querySelector("[data-count]");
      if (circle) {
        // pathLength=100; 4.6/5 = 92. Drive offset in JS as well as CSS
        // so a cached stylesheet cannot leave the arc at 0.
        circle.style.strokeDasharray = "92 100";
        circle.style.strokeDashoffset = instant ? "0" : "92";
        if (!instant) {
          circle.getBoundingClientRect();
          requestAnimationFrame(() => { circle.style.strokeDashoffset = "0"; });
        }
      }
      countTo(el, 4.6, 1, duration, "");
    }
    if (kind === "bars") {
      card.querySelectorAll(".bar-row").forEach((row, i) => {
        const fill = row.querySelector(".bar-fill");
        const label = row.querySelector("[data-count]");
        const width = fill?.getAttribute("data-width") || "0%";
        const target = Number(label?.getAttribute("data-count") || 0);
        const start = () => {
          if (fill) fill.style.width = width;
          countTo(label, target, 0, duration, "%");
        };
        if (instant) start();
        else setTimeout(start, i * 160);
      });
    }
    if (kind === "steps") {
      const items = [...card.querySelectorAll(".milestones li")];
      const fill = card.querySelector(".milestone-line-fill");
      if (instant) {
        if (fill) fill.style.height = "100%";
        items.forEach((item) => item.classList.add("is-done"));
        return;
      }
      items.forEach((item, i) => {
        setTimeout(() => item.classList.add("is-done"), 280 + i * 520);
      });
    }
  }

  function countTo(el, target, decimals, duration, suffix) {
    if (!el) return;
    const ending = suffix ?? "";
    const format = (value) =>
      (decimals > 0 ? value.toFixed(decimals) : String(Math.round(value))) + ending;
    if (!duration) {
      el.textContent = format(target);
      return;
    }
    const start = performance.now();
    const tick = (now) => {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      el.textContent = format(target * eased);
      if (t < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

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
