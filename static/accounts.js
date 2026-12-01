/* Session secrets live exclusively in HttpOnly cookies, never localStorage. */
const accountState = { user: null, register: false, init: null, profileChart: null, step: 1, pendingProfile: false };
const ACCOUNT_COPY = {
  ru: {
    welcomeEyebrow: "ЛИЧНОЕ ПРОСТРАНСТВО УЧИТЕЛЯ", welcome: "Ваш следующий шаг — сильный урок.", welcomeText: "Сохраняйте идеи, наблюдайте за своим ростом и пробуйте новое вместе с CoTeach.", welcomeNote: "Каждый разобранный урок — часть вашего профессионального пути.", login: "Войти", register: "Создать аккаунт", loginTitle: "С возвращением", loginText: "Войдите, чтобы продолжить свою практику.", registerTitle: "Начнём ваш путь", registerText: "Создайте личный кабинет для уроков и программ роста.", displayName: "Ваше имя", username: "Логин", usernameHint: "3–32 символа: латинские буквы, цифры, точка, дефис или _", email: "Электронная почта", identifier: "Почта или логин", password: "Пароль", passwordHint: "От 8 до 128 символов", remember: "Запомнить меня", rememberNote: "Сохраним вход на этом устройстве на 30 дней. Без этой отметки — сеанс браузера, до 12 часов.", backToAccount: "Вернуться в текущий аккаунт", profile: "Мой профиль", addAccount: "Добавить аккаунт", logout: "Выйти", yourPractice: "ВАША ПРАКТИКА", profileIntro: "Ваши уроки, активность и маленькие победы в одном месте.", activity: "Активность за 12 недель", activityNote: "Считаем завершённые разборы уроков и отправленные недели программы. Вход на сайт сам по себе не добавляет активность.", lessonCount: "Разобрано уроков", activeDays: "Дней практики", streak: "Дней подряд", completed: "Программ завершено", rankTitle: "Игровое звание CoTeach", ranks: ["Начинающий", "Практикант", "Доцент", "Учитель", "Профессор", "Академик", "Легенда CoTeach"], beforeRank: "Первый шаг впереди", beforeRankText: "Загрузите первый урок и получите разбор, чтобы открыть своё звание.", rankNote: "Звание определяется лучшим сохранённым баллом за урок или неделю программы и не снижается. Это игровое достижение, а не квалификация.", nextRank: "Следующее звание", maxRank: "Высшее звание достигнуто", best: "Лучший результат", rankRules: "Как получать звания", thresholds: ["0–1,00", "1,01–1,49", "1,50–1,99", "2,00–2,49", "2,50–3,49", "3,50–3,99", "4,00"], scoreChart: "Как меняются ваши уроки", noScores: "После первого разбора здесь появится график баллов.", start: "Разобрать урок", refresh: "Обновить", loading: "Загружаем профиль…", retry: "Не удалось загрузить профиль. Попробуйте обновить.", week: "Неделя", events: "Завершённых действий", auth_invalid: "Неверная почта, логин или пароль.", auth_exists: "Этот логин или почта уже заняты. Попробуйте войти или выберите другие.", auth_username: "Используйте логин из 3–32 латинских букв, цифр и символов . _ -", auth_fields: "Проверьте поля формы. Пароль при регистрации — не меньше 8 символов.", auth_rate_limit: "Слишком много попыток. Повторите через 15 минут.", auth_origin: "Обновите страницу и попробуйте ещё раз.", auth_network: "Не удалось подключиться. Проверьте соединение и повторите.", sessionExpired: "Войдите в аккаунт, чтобы продолжить.", accountOnly: "История доступна только в вашем аккаунте.", onboardingTitle: "Расскажите о своей практике", onboardingText: "Так коуч сможет давать рекомендации именно для школы, вуза или онлайн-курсов.", onboardingIntro: "Несколько коротких вопросов, чтобы настроить обратную связь под ваш контекст.", whereTeach: "Где вы преподаёте?", contextSchool: "Школа", contextSchoolHint: "1–11 классы", contextUniversity: "Университет", contextUniversityHint: "Бакалавриат, магистратура, аспирантура", contextOnline: "Онлайн-школа / курсы", contextOnlineHint: "Вебинары и дистанционные занятия", experienceLabel: "Опыт преподавания", expLt1: "До 1 года", exp13: "1–3 года", exp37: "3–7 лет", exp7: "7+ лет", primarySubject: "Основной предмет / направление", growthGoal: "Что хотите развить в своих уроках?", goalEngagement: "Вовлечённость и диалог", goalStructure: "Структура и тайминг", goalFeedback: "Обратная связь", goalOnline: "Онлайн-интерактив", goalDiscussion: "Дискуссия и глубина", goalCustom: "Свой вариант", goalCustomPlaceholder: "Опишите, что хотите улучшить", onboardingContinue: "Далее", onboardingCreate: "Создать аккаунт", onboardingSave: "Сохранить и продолжить", onboardingBack: "Назад", onboardingSkip: "Заполнить позже", onboardingRequired: "Выберите место преподавания, опыт, предмет и цель роста.", practiceTitle: "О себе как преподавателе", practiceIntro: "Эти данные помогают коучу подстраивать разбор под школу, вуз или онлайн-курсы. Их можно изменить в любой момент.", practiceSave: "Сохранить профиль", showInLeaderboard: "Показывать меня в таблице лидеров", showInLeaderboardHint: "Имя, средняя оценка, формат работы и опыт будут видны в общем рейтинге. Это можно в любой момент отключить.", practiceSaved: "Профиль обновлён.", auth_profile: "Проверьте поля практики: место преподавания, опыт, предмет и цель роста.", score: "Средний балл"
  },
  en: {
    welcomeEyebrow: "YOUR TEACHER WORKSPACE", welcome: "Your next step: a stronger lesson.", welcomeText: "Save ideas, follow your growth and try something new with CoTeach.", welcomeNote: "Every reviewed lesson is part of your professional journey.", login: "Sign in", register: "Create account", loginTitle: "Welcome back", loginText: "Sign in to continue your practice.", registerTitle: "Start your journey", registerText: "Create a private workspace for lessons and growth programs.", displayName: "Your name", username: "Username", usernameHint: "3–32 Latin letters, numbers, dots, hyphens or _", email: "Email", identifier: "Email or username", password: "Password", passwordHint: "8–128 characters", remember: "Remember me", rememberNote: "Stay signed in on this device for 30 days. Otherwise: a browser session, up to 12 hours.", backToAccount: "Return to current account", profile: "My profile", addAccount: "Add account", logout: "Sign out", yourPractice: "YOUR PRACTICE", profileIntro: "Your lessons, activity and small wins, together.", activity: "Activity over 12 weeks", activityNote: "Counts completed lesson reviews and submitted program weeks. Signing in alone does not count.", lessonCount: "Lessons reviewed", activeDays: "Practice days", streak: "Day streak", completed: "Programs completed", rankTitle: "CoTeach game rank", ranks: ["Beginner", "Trainee", "Docent", "Teacher", "Professor", "Academician", "CoTeach Legend"], beforeRank: "Your first step awaits", beforeRankText: "Upload your first lesson and get feedback to unlock your rank.", rankNote: "Based on your best saved lesson or program-week score. An earned rank stays with you. This is a game achievement, not a qualification.", nextRank: "Next rank", maxRank: "Highest rank reached", best: "Best result", rankRules: "How ranks work", thresholds: ["0–1.00", "1.01–1.49", "1.50–1.99", "2.00–2.49", "2.50–3.49", "3.50–3.99", "4.00"], scoreChart: "How your lessons evolve", noScores: "Your score chart will appear after your first review.", start: "Review a lesson", refresh: "Refresh", loading: "Loading profile…", retry: "Could not load your profile. Please refresh.", week: "Week", events: "Completed actions", auth_invalid: "Incorrect email, username or password.", auth_exists: "This username or email is already in use. Sign in or choose another.", auth_username: "Use 3–32 Latin letters, numbers and . _ -", auth_fields: "Check the form. Registration passwords need at least 8 characters.", auth_rate_limit: "Too many attempts. Try again in 15 minutes.", auth_origin: "Refresh the page and try again.", auth_network: "Could not connect. Check your connection and try again.", sessionExpired: "Sign in to continue.", accountOnly: "Your history is private to your account.", onboardingTitle: "Tell us about your practice", onboardingText: "The coach can then tailor feedback for school, university, or online courses.", onboardingIntro: "A few short questions so feedback fits your teaching context.", whereTeach: "Where do you teach?", contextSchool: "School", contextSchoolHint: "Grades 1–11", contextUniversity: "University", contextUniversityHint: "Bachelor’s, master’s, doctoral", contextOnline: "Online school / courses", contextOnlineHint: "Webinars and remote sessions", experienceLabel: "Teaching experience", expLt1: "Under 1 year", exp13: "1–3 years", exp37: "3–7 years", exp7: "7+ years", primarySubject: "Main subject / field", growthGoal: "What do you want to develop in your lessons?", goalEngagement: "Engagement and dialogue", goalStructure: "Structure and timing", goalFeedback: "Feedback to learners", goalOnline: "Online interaction", goalDiscussion: "Discussion and depth", goalCustom: "Something else", goalCustomPlaceholder: "Describe what you want to improve", onboardingContinue: "Continue", onboardingCreate: "Create account", onboardingSave: "Save and continue", onboardingBack: "Back", onboardingSkip: "I’ll do this later", onboardingRequired: "Choose your teaching setting, experience, subject, and growth goal.", practiceTitle: "About your teaching", practiceIntro: "This helps the coach tailor reviews for school, university, or online courses. You can edit it anytime.", practiceSave: "Save profile", showInLeaderboard: "Show me on the teacher leaderboard", showInLeaderboardHint: "Your name, average score, teaching context and experience will be visible in the public ranking. You can turn this off at any time.", practiceSaved: "Profile updated.", auth_profile: "Check your practice fields: teaching setting, experience, subject, and growth goal.", score: "Average score"
  },
  kk: {
    welcomeEyebrow: "МҰҒАЛІМНІҢ ЖЕКЕ КЕҢІСТІГІ", welcome: "Келесі қадамыңыз — нәтижелі сабақ.", welcomeText: "Идеяларды сақтаңыз, дамуыңызды бақылаңыз және CoTeach-пен жаңаны сынап көріңіз.", welcomeNote: "Әр талданған сабақ — кәсіби жолыңыздың бір бөлігі.", login: "Кіру", register: "Аккаунт ашу", loginTitle: "Қайта қош келдіңіз", loginText: "Тәжірибеңізді жалғастыру үшін кіріңіз.", registerTitle: "Жолыңызды бастайық", registerText: "Сабақтар мен даму бағдарламаларына арналған жеке кабинет ашыңыз.", displayName: "Атыңыз", username: "Логин", usernameHint: "3–32 латын әрпі, цифр, нүкте, дефис немесе _", email: "Электрондық пошта", identifier: "Пошта немесе логин", password: "Құпиясөз", passwordHint: "8–128 таңба", remember: "Мені есте сақтау", rememberNote: "Осы құрылғыда 30 күн кіріп тұрасыз. Белгісіз — браузер сеансы, 12 сағатқа дейін.", backToAccount: "Ағымдағы аккаунтқа оралу", profile: "Менің профилім", addAccount: "Аккаунт қосу", logout: "Шығу", yourPractice: "СІЗДІҢ ТӘЖІРИБЕҢІЗ", profileIntro: "Сабақтарыңыз, белсенділігіңіз және шағын жетістіктеріңіз бір жерде.", activity: "12 аптадағы белсенділік", activityNote: "Аяқталған сабақ талдаулары мен бағдарлама апталары есептеледі. Сайтқа кірудің өзі есептелмейді.", lessonCount: "Талданған сабақтар", activeDays: "Тәжірибе күндері", streak: "Қатарынан күндер", completed: "Аяқталған бағдарламалар", rankTitle: "CoTeach ойын атағы", ranks: ["Бастаушы", "Практикант", "Доцент", "Мұғалім", "Профессор", "Академик", "CoTeach аңызы"], beforeRank: "Алғашқы қадам алда", beforeRankText: "Атағыңызды ашу үшін алғашқы сабақты жүктеп, талдау алыңыз.", rankNote: "Атақ сабақ немесе бағдарлама аптасының ең жақсы сақталған ұпайына негізделеді және төмендемейді. Бұл біліктілік емес, ойын жетістігі.", nextRank: "Келесі атақ", maxRank: "Ең жоғары атаққа жеттіңіз", best: "Үздік нәтиже", rankRules: "Атақ алу шарттары", thresholds: ["0–1,00", "1,01–1,49", "1,50–1,99", "2,00–2,49", "2,50–3,49", "3,50–3,99", "4,00"], scoreChart: "Сабақтарыңыздың өзгеруі", noScores: "Алғашқы талдаудан кейін ұпайлар графигі пайда болады.", start: "Сабақты талдау", refresh: "Жаңарту", loading: "Профиль жүктелуде…", retry: "Профиль жүктелмеді. Қайта жаңартыңыз.", week: "Апта", events: "Аяқталған әрекеттер", auth_invalid: "Пошта, логин немесе құпиясөз қате.", auth_exists: "Логин немесе пошта қолданылуда. Кіріңіз немесе басқасын таңдаңыз.", auth_username: "3–32 латын әрпін, цифрды және . _ - таңбаларын қолданыңыз", auth_fields: "Пішінді тексеріңіз. Тіркелу құпиясөзі кемінде 8 таңба болуы керек.", auth_rate_limit: "Әрекет тым көп. 15 минуттан кейін қайталаңыз.", auth_origin: "Бетті жаңартып, қайта көріңіз.", auth_network: "Қосылу мүмкін болмады. Байланысты тексеріңіз.", sessionExpired: "Жалғастыру үшін аккаунтқа кіріңіз.", accountOnly: "Тарих тек сіздің аккаунтыңызда қолжетімді.", onboardingTitle: "Тәжірибеңіз туралы айтыңыз", onboardingText: "Коуч мектеп, жоғары оқу орны немесе онлайн-курстарға сай ұсыныс бере алады.", onboardingIntro: "Кері байланысты сіздің контекстіңізге бейімдеу үшін бірнеше қысқа сұрақ.", whereTeach: "Қайда сабақ бересіз?", contextSchool: "Мектеп", contextSchoolHint: "1–11 сыныптар", contextUniversity: "Университет", contextUniversityHint: "Бакалавриат, магистратура, докторантура", contextOnline: "Онлайн-мектеп / курстар", contextOnlineHint: "Вебинарлар мен қашықтан сабақтар", experienceLabel: "Оқыту өтілі", expLt1: "1 жылға дейін", exp13: "1–3 жыл", exp37: "3–7 жыл", exp7: "7+ жыл", primarySubject: "Негізгі пән / бағыт", growthGoal: "Сабақтарыңызда нені дамытқыңыз келеді?", goalEngagement: "Тартқыштық пен диалог", goalStructure: "Құрылым мен тайминг", goalFeedback: "Кері байланыс", goalOnline: "Онлайн-интерактив", goalDiscussion: "Пікірталас пен тереңдік", goalCustom: "Өз нұсқам", goalCustomPlaceholder: "Нені жақсартқыңыз келетінін жазыңыз", onboardingContinue: "Келесі", onboardingCreate: "Аккаунт құру", onboardingSave: "Сақтап жалғастыру", onboardingBack: "Артқа", onboardingSkip: "Кейінірек толтыру", onboardingRequired: "Оқыту орнын, өтілді, пәнді және даму мақсатын таңдаңыз.", practiceTitle: "Оқытушы ретінде өзім туралы", practiceIntro: "Бұл деректер коучқа талдауды мектепке, жоғары оқу орнына немесе онлайн-курстарға бейімдеуге көмектеседі. Кез келген уақытта өзгертуге болады.", practiceSave: "Профильді сақтау", showInLeaderboard: "Мені көшбасшылар кестесінде көрсету", showInLeaderboardHint: "Есіміңіз, орташа бағаңыз, оқыту форматы мен тәжірибеңіз ортақ рейтингте көрінеді. Мұны кез келген уақытта өшіруге болады.", practiceSaved: "Профиль жаңартылды.", auth_profile: "Тәжірибе өрістерін тексеріңіз: оқыту орны, өтіл, пән және даму мақсаты.", score: "Орташа ұпай"
  }
};

Object.assign(ACCOUNT_COPY.ru, {calibration:'Калибровка', calibrationText:'До звания осталось разобрать уроков', averageLabel:'Средний балл всех уроков', experience:'Уникальных уроков', ratingLabel:'Рейтинг CoTeach', collection:'Коллекция значков', formula:'Рейтинг = 25 × средний балл × (0,6 + 0,4 × min(число уроков / 20; 1)). Первые 5 уникальных уроков — калибровка. Повторный разбор идентичного материала обновляет его оценку, но не добавляет опыт.', rankNote:'Текущее звание определяется рейтингом и может меняться. Открытые значки сохраняются. Это игровые достижения, а не квалификация.', thresholds:['0–25','>25–<40','40–<50','50–<65','65–<80','80–<95','95–100']});
Object.assign(ACCOUNT_COPY.en, {calibration:'Calibration', calibrationText:'More lessons to unlock your rank', averageLabel:'Average across all lessons', experience:'Unique lessons', ratingLabel:'CoTeach rating', collection:'Badge collection', formula:'Rating = 25 × average score × (0.6 + 0.4 × min(lessons / 20; 1)). First 5 unique lessons are calibration. Re-reviewing identical material updates its score without adding experience.', rankNote:'Your current rank follows your rating and can change. Unlocked badges stay with you. Game achievements are not qualifications.', thresholds:['0–25','>25–<40','40–<50','50–<65','65–<80','80–<95','95–100']});
Object.assign(ACCOUNT_COPY.kk, {calibration:'Калибрлеу', calibrationText:'Атақты ашуға қалған сабақтар', averageLabel:'Барлық сабақтардың орташа ұпайы', experience:'Бірегей сабақтар', ratingLabel:'CoTeach рейтингі', collection:'Белгілер жинағы', formula:'Рейтинг = 25 × орташа ұпай × (0,6 + 0,4 × min(сабақ саны / 20; 1)). Алғашқы 5 бірегей сабақ — калибрлеу. Бірдей материалды қайта талдау тәжірибені арттырмай, ұпайын жаңартады.', rankNote:'Ағымдағы атақ рейтингке байланысты өзгереді. Ашылған белгілер сақталады. Бұл біліктілік емес, ойын жетістіктері.', thresholds:['0–25','>25–<40','40–<50','50–<65','65–<80','80–<95','95–100']});
// Rubric v1.1: rank = practice quality only; activity is shown separately.
Object.assign(ACCOUNT_COPY.ru, {calibration:'Базовая линия формируется', calibrationText:'Уроков с оценкой до звания', averageLabel:'Качество практики (последние 10 уроков)', experience:'Уникальных уроков', ratingLabel:'Рейтинг качества', activityHeading:'Активность (не влияет на звание)', demoLessons:'Демо-разборов (не учитываются)', formula:'Звание зависит только от качества практики: среднего балла из 5 за последние 10 уникальных уроков (без демо-разборов и примеров). Балл урока = 1 + 4 × (средний балл рубрики − 1) / 3; критерии с «недостаточно данных» не учитываются. Рейтинг качества = 25 × (балл − 1), от 0 до 100. Число уроков, дни подряд и программы — это активность: она видна отдельно и не повышает звание. Первые 5 уроков с оценкой формируют базовую линию.', rankNote:'Текущее звание следует за качеством последних уроков и может меняться. Открытые значки сохраняются. Это игровые достижения, а не квалификация.', thresholds:['1,0–2,0','>2,0–<2,6','2,6–2,9','3,0–3,5','3,6–4,1','4,2–4,7','4,8–5,0'], score:'Балл урока'});
Object.assign(ACCOUNT_COPY.en, {calibration:'Baseline forming', calibrationText:'Scored lessons until your rank', averageLabel:'Practice quality (last 10 lessons)', experience:'Unique lessons', ratingLabel:'Quality rating', activityHeading:'Activity (does not affect rank)', demoLessons:'Demo reviews (not counted)', formula:'Your rank depends only on practice quality: the average score out of 5 of your last 10 unique lessons (demo reviews and samples excluded). Lesson score = 1 + 4 × (rubric average − 1) / 3; criteria marked “insufficient data” are skipped. Quality rating = 25 × (score − 1), from 0 to 100. Lessons, streak and programs are activity: shown separately, never raising your rank. Your first 5 scored lessons form your baseline.', rankNote:'Your current rank follows the quality of your recent lessons and can change. Unlocked badges stay with you. Game achievements are not qualifications.', thresholds:['1.0–2.0','>2.0–<2.6','2.6–2.9','3.0–3.5','3.6–4.1','4.2–4.7','4.8–5.0'], score:'Lesson score'});
Object.assign(ACCOUNT_COPY.kk, {calibration:'Бастапқы деңгей қалыптасуда', calibrationText:'Атаққа дейін бағаланған сабақтар', averageLabel:'Тәжірибе сапасы (соңғы 10 сабақ)', experience:'Бірегей сабақтар', ratingLabel:'Сапа рейтингі', activityHeading:'Белсенділік (атаққа әсер етпейді)', demoLessons:'Демо-талдаулар (есептелмейді)', formula:'Атақ тек тәжірибе сапасына байланысты: соңғы 10 бірегей сабақтың 5-тен орташа ұпайы (демо-талдаулар мен үлгілерсіз). Сабақ ұпайы = 1 + 4 × (рубрика орташасы − 1) / 3; «дерек жеткіліксіз» критерийлері есептелмейді. Сапа рейтингі = 25 × (ұпай − 1), 0-ден 100-ге дейін. Сабақ саны, қатарынан күндер және бағдарламалар — белсенділік: бөлек көрсетіледі, атақты көтермейді. Бағаланған алғашқы 5 сабақ бастапқы деңгейді қалыптастырады.', rankNote:'Ағымдағы атақ соңғы сабақтардың сапасына байланысты өзгереді. Ашылған белгілер сақталады. Бұл біліктілік емес, ойын жетістіктері.', thresholds:['1,0–2,0','>2,0–<2,6','2,6–2,9','3,0–3,5','3,6–4,1','4,2–4,7','4,8–5,0'], score:'Сабақ ұпайы'});
function ac() { return ACCOUNT_COPY[state.lang] || ACCOUNT_COPY.ru; }
const accountFetch = window.fetch.bind(window);
window.fetch = async (input, options = {}) => {
  const url = new URL(typeof input === "string" ? input : input.url, window.location.href);
  if (url.origin !== location.origin || !url.pathname.startsWith("/api/")) return accountFetch(input, options);
  const headers = new Headers(options.headers || (input instanceof Request ? input.headers : undefined));
  headers.set("X-CoTeach-Request", "1");
  const response = await accountFetch(input, { ...options, headers });
  if (response.status === 401 && !url.pathname.startsWith("/api/auth/")) {
    accountState.user = null; showAccountScreen();
  }
  return response;
};
function applyAccountLanguage() {
  const i = ac();
  document.querySelectorAll("[data-acopy]").forEach(el => { if (typeof i[el.dataset.acopy] === "string") el.textContent = i[el.dataset.acopy]; });
  const onboarding = accountState.step === 2;
  if (onboarding) {
    $("auth-title").textContent = i.onboardingTitle;
    document.querySelector(".auth-subtitle").textContent = i.onboardingText;
    $("auth-submit").textContent = accountState.pendingProfile ? i.onboardingSave : i.onboardingCreate;
  } else {
    $("auth-title").textContent = accountState.register ? i.registerTitle : i.loginTitle;
    document.querySelector(".auth-subtitle").textContent = accountState.register ? i.registerText : i.loginText;
    $("auth-submit").textContent = accountState.register ? i.onboardingContinue : i.login;
  }
  const custom = $("onboard-goal-custom");
  if (custom) custom.placeholder = i.goalCustomPlaceholder;
  document.querySelectorAll("[data-auth-lang]").forEach(btn => btn.classList.toggle("is-active", btn.dataset.authLang === state.lang));
  if (accountState.user && $("tab-profile")) {
    ["teacher-name", "progress-name", "p-name"].forEach(id => { if ($(id)) { $(id).readOnly = true; $(id).title = i.accountOnly; } });
    $("tab-profile").setAttribute("aria-label", `${i.profile}: ${accountState.user.display_name}`);
    if ($("view-profile") && !$("view-profile").classList.contains("hidden")) loadProfile();
  }
  if (typeof updateVerifyBanner === "function") updateVerifyBanner();
}
function showAuthStep(step) {
  accountState.step = step;
  const onboarding = step === 2;
  const credentials = $("auth-credentials");
  const panel = $("auth-onboarding");
  if (credentials) credentials.classList.toggle("hidden", onboarding);
  if (panel) { panel.classList.toggle("hidden", !onboarding); panel.hidden = !onboarding; }
  document.querySelector(".auth-tabs")?.classList.toggle("hidden", onboarding);
  $("auth-back-step")?.classList.toggle("hidden", !onboarding);
  $("auth-skip")?.classList.toggle("hidden", !(onboarding && accountState.pendingProfile));
  $("auth-cancel")?.classList.toggle("hidden", onboarding || !accountState.user || accountState.pendingProfile);
  $("auth-password").required = !onboarding;
  $("auth-identifier").required = !onboarding && !accountState.register;
  applyAccountLanguage();
}
function authMode(register) {
  accountState.register = register;
  accountState.pendingProfile = false;
  $("register-fields").classList.toggle("hidden", !register);
  $("login-identifier-field").classList.toggle("hidden", register);
  $("auth-identifier").required = !register; $("auth-identifier").disabled = register;
  ["auth-name", "auth-email", "auth-username"].forEach(id => { $(id).required = register; $(id).disabled = !register; });
  $("auth-password").minLength = register ? 8 : 1;
  $("auth-password").autocomplete = register ? "new-password" : "current-password";
  $("password-hint").classList.toggle("hidden", !register);
  $("auth-forgot")?.classList.toggle("hidden", register);
  $("auth-login-tab").setAttribute("aria-pressed", String(!register)); $("auth-register-tab").setAttribute("aria-pressed", String(register));
  showError($("auth-error"), "");
  showAuthStep(1);
}
function bindPracticeChoice(root, key, value) {
  if (!root) return;
  root.querySelectorAll(`[data-practice="${key}"]`).forEach(btn => {
    const on = btn.dataset.value === value;
    btn.classList.toggle("is-active", on);
    btn.setAttribute("aria-pressed", String(on));
  });
}
function practiceIds(prefix) {
  return { teaching_context: `${prefix}-context`, experience_years: `${prefix}-experience`, growth_goal: `${prefix}-goal`, subject: `${prefix}-subject`, custom: `${prefix}-goal-custom` };
}
function selectedPractice(key, prefix = "onboard") {
  return ($(practiceIds(prefix)[key])?.value || "").trim();
}
function setPracticeValue(key, value, root = document, prefix = "onboard") {
  const ids = practiceIds(prefix);
  if ($(ids[key])) $(ids[key]).value = value;
  bindPracticeChoice(root, key, value);
  if (key === "growth_goal") {
    const custom = $(ids.custom);
    if (custom) {
      const known = ["engagement","structure","feedback","online_interaction","discussion_depth","custom"];
      const isCustom = value === "custom" || (value && !known.includes(value));
      custom.classList.toggle("hidden", !isCustom);
      if (isCustom && value !== "custom") custom.value = value;
    }
  }
}
function collectPractice(required, prefix = "onboard") {
  const i = ac();
  const ids = practiceIds(prefix);
  const context = selectedPractice("teaching_context", prefix);
  const experience = selectedPractice("experience_years", prefix);
  const subject = ($(ids.subject)?.value || "").trim();
  let goal = selectedPractice("growth_goal", prefix);
  const custom = ($(ids.custom)?.value || "").trim();
  if (goal === "custom") goal = custom;
  if (required && (!context || !experience || !subject || !goal)) {
    throw new Error(i.onboardingRequired);
  }
  return { teaching_context: context || null, experience_years: experience || null, primary_subject: subject || null, growth_goal: goal || null };
}
function fillPracticeForm(account, root = document, prefix = "onboard") {
  if (!account) return;
  setPracticeValue("teaching_context", account.teaching_context || "", root, prefix);
  setPracticeValue("experience_years", account.experience_years || "", root, prefix);
  const ids = practiceIds(prefix);
  if ($(ids.subject)) $(ids.subject).value = account.primary_subject || "";
  setPracticeValue("growth_goal", account.growth_goal || "", root, prefix);
}
function showAccountScreen() {
  document.body.classList.add("session-pending"); $("auth-screen").classList.remove("hidden");
  $("auth-password").value = ""; $("auth-cancel").classList.toggle("hidden", !accountState.user);
  window.scrollTo({ top: 0 });
}
function bindAccount() {
  if (!accountState.user) return;
  const name = accountState.user.display_name;
  const user = accountState.user;
  localStorage.setItem("coteach.teacherName", name);
  ["teacher-name", "progress-name", "p-name"].forEach(id => { if ($(id)) { $(id).value = name; $(id).readOnly = true; } });
  if (user.teaching_context) {
    localStorage.setItem("coteach.teachingContext", user.teaching_context);
    ["teaching-context", "p-teaching-context"].forEach(id => { if ($(id)) $(id).value = user.teaching_context; });
  }
  if (user.primary_subject) {
    if ($("subject") && !$("subject").value) $("subject").value = user.primary_subject;
    if ($("p-subject") && !$("p-subject").value) $("p-subject").value = user.primary_subject;
    if (!$("subject")?.value) localStorage.setItem("coteach.subject", user.primary_subject);
    else if (!localStorage.getItem("coteach.subject")) localStorage.setItem("coteach.subject", $("subject").value);
  }
  if (typeof fillAudienceSelects === "function") fillAudienceSelects();
  updateProfile(); applyAccountLanguage();
}
function clearAccountData() {
  ["coteach.teacherName", "coteach.programId", "coteach.view", "coteach.subject", "coteach.grade", "coteach.teachingContext"].forEach(key => localStorage.removeItem(key));
}
function enterWorkspace() {
  $("auth-password").value = "";
  $("auth-screen").classList.add("hidden");
  document.body.classList.remove("session-pending");
  if (typeof accountState.init === "function") accountState.init();
  else location.reload();
}
async function startAccounts(init) {
  accountState.init = init;
  $("auth-login-tab").onclick = () => authMode(false); $("auth-register-tab").onclick = () => authMode(true);
  document.querySelectorAll("[data-auth-lang]").forEach(btn => btn.onclick = () => { state.lang = btn.dataset.authLang; localStorage.setItem("coteach.lang", state.lang); applyAccountLanguage(); });
  $("auth-cancel").onclick = () => { $("auth-screen").classList.add("hidden"); document.body.classList.remove("session-pending"); applyLanguage(); };
  $("auth-back-step").onclick = () => { showError($("auth-error"), ""); showAuthStep(1); };
  $("auth-skip").onclick = () => { if (accountState.pendingProfile) finishAuthSession(accountState.user); };
  document.getElementById("auth-form").addEventListener("click", event => {
    const btn = event.target.closest("[data-practice]");
    if (!btn || !event.currentTarget.contains(btn)) return;
    setPracticeValue(btn.dataset.practice, btn.dataset.value, event.currentTarget, "onboard");
    if (btn.dataset.practice === "growth_goal" && btn.dataset.value === "custom") $("onboard-goal-custom")?.focus();
  });
  $("account-add").onclick = () => { authMode(false); $("auth-identifier").value = ""; $("auth-remember").checked = false; showAccountScreen(); };
  $("account-logout").onclick = async () => {
    $("account-logout").disabled = true;
    try {
      const res = await fetch("/api/auth/logout", { method: "POST" });
      if (!res.ok && res.status !== 401) throw new Error();
      clearAccountData(); location.reload();
    } catch { showError($("auth-error"), ac().auth_network); showAccountScreen(); }
    finally { $("account-logout").disabled = false; }
  };
  $("tab-profile").onclick = () => setView("profile");
  $("auth-form").noValidate = true;
  $("auth-form").onsubmit = async event => {
    event.preventDefault(); showError($("auth-error"), "");
    if (accountState.step === 1) {
      const fields = accountState.register ? ["auth-name", "auth-username", "auth-email", "auth-password"] : ["auth-identifier", "auth-password"];
      for (const id of fields) {
        if ($(id) && !$(id).checkValidity()) { $(id).reportValidity(); return; }
      }
      if (accountState.register) { showAuthStep(2); return; }
    }
    $("auth-submit").disabled = true;
    try {
      if (accountState.pendingProfile) {
        const practice = collectPractice(true);
        const res = await fetch("/api/auth/profile", { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(practice) });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(ac()[data.detail] || ac().auth_profile);
        finishAuthSession(data.account);
        return;
      }
      const payload = { password: $("auth-password").value, remember: $("auth-remember").checked };
      if (accountState.register) Object.assign(payload, { username: $("auth-username").value.trim(), email: $("auth-email").value.trim(), display_name: $("auth-name").value.trim() }, collectPractice(true));
      else payload.identifier = $("auth-identifier").value.trim();
      const res = await fetch(`/api/auth/${accountState.register ? "register" : "login"}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(ac()[data.detail] || ac().auth_fields);
      const account = data.account;
      if (!accountState.register && account?.needs_onboarding) {
        accountState.user = account;
        accountState.pendingProfile = true;
        fillPracticeForm(account);
        showAccountScreen();
        showAuthStep(2);
        return;
      }
      finishAuthSession(account);
    } catch (err) { showError($("auth-error"), err.message || ac().auth_network); }
    finally { $("auth-submit").disabled = false; }
  };
  authMode(false);
  try {
    const res = await fetch("/api/auth/me");
    if (res.status === 401) { clearAccountData(); showAccountScreen(); return; }
    if (!res.ok) throw new Error();
    const account = (await res.json()).account;
    const previousId = localStorage.getItem("coteach.accountId");
    if (previousId !== String(account.id)) clearAccountData();
    if (account.needs_onboarding) {
      accountState.user = account;
      accountState.pendingProfile = true;
      fillPracticeForm(account);
      showAccountScreen();
      showAuthStep(2);
      return;
    }
    finishAuthSession(account, { skipClear: previousId === String(account.id) });
  } catch { showAccountScreen(); showError($("auth-error"), ac().auth_network); }
}
function finishAuthSession(account, { skipClear = false } = {}) {
  if (!skipClear) clearAccountData();
  accountState.user = account;
  accountState.pendingProfile = false;
  localStorage.setItem("coteach.accountId", String(account.id));
  localStorage.setItem("coteach.teacherName", account.display_name);
  $("auth-password").value = "";
  $("auth-screen").classList.add("hidden");
  document.body.classList.remove("session-pending");
  if (typeof accountState.init === "function") accountState.init();
  else location.reload();
}
async function loadProfile() {
  $("profile-content").textContent = ac().loading; showError($("profile-error"), "");
  try {
    const res = await fetch(`/api/profile?timezone_offset=${-new Date().getTimezoneOffset()}`);
    if (!res.ok) throw new Error(); renderAccountProfile(await res.json());
  } catch { $("profile-content").textContent = ""; showError($("profile-error"), ac().retry); }
}
const RANK_ICONS = ['sprout', 'notebook-pen', 'book-open', 'sun', 'graduation-cap', 'flame', 'star'];
function rankBadge(level, extra='') {
  return `<span class="rank-badge badge-${level} ${extra}"><i data-lucide="${RANK_ICONS[level]}"></i></span>`;
}
function renderAccountProfile(data) {
  const i = ac(), rank = data.rank;
  const name = rank.level === null ? i.calibration : i.ranks[rank.level];
  const number = value => new Intl.NumberFormat(state.lang === 'kk' ? 'kk-KZ' : state.lang, { maximumFractionDigits: 2 }).format(value);
  const dateLabel = value => new Intl.DateTimeFormat(state.lang === 'kk' ? 'kk-KZ' : state.lang, { day: 'numeric', month: 'short' }).format(new Date(`${value}T12:00:00`));
  if (accountState.profileChart) accountState.profileChart.forEach(chart => chart.destroy());
  accountState.profileChart = [];
  const account = data.account || accountState.user || {};
  $('profile-content').innerHTML = `
    <article class="card practice-card" id="practice-card">
      <span class="eyebrow">${esc(i.yourPractice)}</span>
      <h2>${esc(i.practiceTitle)}</h2>
      <p class="audio-explainer">${esc(i.practiceIntro)}</p>
      <form id="practice-form">
        <fieldset class="choice-fieldset">
          <legend>${esc(i.whereTeach)}</legend>
          <div class="choice-grid" role="radiogroup">
            <button type="button" class="choice-card" data-practice="teaching_context" data-value="school"><strong>${esc(i.contextSchool)}</strong><small>${esc(i.contextSchoolHint)}</small></button>
            <button type="button" class="choice-card" data-practice="teaching_context" data-value="university"><strong>${esc(i.contextUniversity)}</strong><small>${esc(i.contextUniversityHint)}</small></button>
            <button type="button" class="choice-card" data-practice="teaching_context" data-value="online_courses"><strong>${esc(i.contextOnline)}</strong><small>${esc(i.contextOnlineHint)}</small></button>
          </div>
          <input type="hidden" id="profile-context" />
        </fieldset>
        <fieldset class="choice-fieldset">
          <legend>${esc(i.experienceLabel)}</legend>
          <div class="choice-pills" role="radiogroup">
            <button type="button" class="choice-pill" data-practice="experience_years" data-value="&lt;1">${esc(i.expLt1)}</button>
            <button type="button" class="choice-pill" data-practice="experience_years" data-value="1-3">${esc(i.exp13)}</button>
            <button type="button" class="choice-pill" data-practice="experience_years" data-value="3-7">${esc(i.exp37)}</button>
            <button type="button" class="choice-pill" data-practice="experience_years" data-value="7+">${esc(i.exp7)}</button>
          </div>
          <input type="hidden" id="profile-experience" />
        </fieldset>
        <label><span>${esc(i.primarySubject)}</span><input id="profile-subject" maxlength="200" value="${esc(account.primary_subject || "")}" /></label>
        <fieldset class="choice-fieldset">
          <legend>${esc(i.growthGoal)}</legend>
          <div class="chip-row" role="radiogroup">
            <button type="button" class="choice-chip" data-practice="growth_goal" data-value="engagement">${esc(i.goalEngagement)}</button>
            <button type="button" class="choice-chip" data-practice="growth_goal" data-value="structure">${esc(i.goalStructure)}</button>
            <button type="button" class="choice-chip" data-practice="growth_goal" data-value="feedback">${esc(i.goalFeedback)}</button>
            <button type="button" class="choice-chip" data-practice="growth_goal" data-value="online_interaction">${esc(i.goalOnline)}</button>
            <button type="button" class="choice-chip" data-practice="growth_goal" data-value="discussion_depth">${esc(i.goalDiscussion)}</button>
            <button type="button" class="choice-chip" data-practice="growth_goal" data-value="custom">${esc(i.goalCustom)}</button>
          </div>
          <input type="hidden" id="profile-goal" />
          <input id="profile-goal-custom" class="hidden" maxlength="500" placeholder="${esc(i.goalCustomPlaceholder)}" />
        </fieldset>
        <label class="remember-label leaderboard-toggle"><input type="checkbox" id="profile-leaderboard" ${account.show_in_leaderboard === false ? "" : "checked"} /><span>${esc(i.showInLeaderboard)}</span></label>
        <p class="auth-remember-note">${esc(i.showInLeaderboardHint)}</p>
        <p id="practice-error" class="error hidden" role="alert"></p>
        <p id="practice-saved" class="practice-saved hidden">${esc(i.practiceSaved)}</p>
        <button class="btn primary" type="submit" id="practice-save">${esc(i.practiceSave)}</button>
      </form>
    </article>
    <div class="profile-overview">
      <article class="card profile-identity"><div class="profile-avatar">${esc(data.account.display_name.slice(0,1).toUpperCase())}</div><h2>${esc(data.account.display_name)}</h2><p>@${esc(data.account.username)}</p><span>${esc(data.account.email)}</span>${typeof verifiedBadgeHtml === "function" ? verifiedBadgeHtml() : ""}</article>
      <article class="card rank-card">
        <span class="eyebrow">${esc(i.rankTitle)}</span><h2>${rank.level === null ? '<i data-lucide="hourglass"></i>' : rankBadge(rank.level)}${esc(name)}</h2>
        <div class="rating-summary"><div><strong>${number(rank.rating)}<small>/100</small></strong><span>${esc(i.ratingLabel)}</span></div><div><strong>${data.quality_score == null ? '—' : number(data.quality_score)}<small>/5</small></strong><span>${esc(i.averageLabel)}</span></div><div><strong>${data.unique_lessons}</strong><span>${esc(i.experience)}</span></div></div>
        <div class="mini-progress big"><span style="width:${rank.progress}%"></span></div>
        <p class="meta">${esc(rank.calibration_remaining ? `${i.calibrationText}: ${rank.calibration_remaining}` : rank.next_rating === null ? i.maxRank : `${i.nextRank}: ${i.ranks[rank.level+1]} · ${rank.next_score5 != null ? (rank.next_rating === 25 ? '>' : '') + number(rank.next_score5) + ' / 5' : rank.next_rating + ' / 100'}`)}</p>
        ${rank.calibration_remaining ? `<button id="profile-start" class="btn primary" type="button">${esc(i.start)}</button>` : ''}
        <p class="audio-explainer">${esc(i.rankNote)}</p>
        <details><summary>${esc(i.rankRules)}</summary><p class="audio-explainer">${esc(i.formula)}</p><ol class="rank-list">${i.ranks.map((label,n)=>`<li class="${rank.level===n?'current-rank':''}"><span>${esc(label)}</span><strong>${esc(i.thresholds[n])}</strong></li>`).join('')}</ol></details>
      </article>
    </div>
    <article class="card"><h2>${esc(i.collection)}</h2><div class="badge-collection">${i.ranks.map((label,n)=>`<div class="collection-item ${data.unlocked_levels.includes(n)?'':'badge-locked'}" title="${esc(label)}">${rankBadge(n)}<span>${esc(label)}</span></div>`).join('')}</div></article>
    <h2 class="activity-heading">${esc(i.activityHeading)}</h2>
    <div class="profile-stats">${[[data.unique_lessons,i.experience],[data.active_days,i.activeDays],[data.streak,i.streak],[data.completed_programs,i.completed]].concat(data.demo_lessons ? [[data.demo_lessons,i.demoLessons]] : []).map(([value,label])=>`<article class="stat-card"><div><small>${esc(label)}</small><strong>${value}</strong></div></article>`).join('')}</div>
    <article class="card activity-card"><div class="section-heading"><h2>${esc(i.activity)}</h2><button class="text-button" type="button" id="profile-refresh">${esc(i.refresh)}</button></div><p class="audio-explainer">${esc(i.activityNote)}</p><div class="activity-calendar">${data.activity.map(day=>`<div tabindex="0" class="activity-day activity-${Math.min(day.count,3)}" title="${esc(dateLabel(day.date))}: ${day.count}" aria-label="${esc(dateLabel(day.date))}: ${day.count}"></div>`).join('')}</div><div class="timeline-labels"><span>${esc(dateLabel(data.activity[0].date))}</span><span>${esc(dateLabel(data.activity.at(-1).date))}</span></div><div class="activity-chart-wrap"><canvas id="activity-chart" aria-label="${esc(i.activity)}" role="img"></canvas></div></article>
    <article class="card"><h2>${esc(i.scoreChart)}</h2>${data.scores.length?`<div class="activity-chart-wrap"><canvas id="profile-scores-chart" aria-label="${esc(i.scoreChart)}" role="img"></canvas></div>`:`<p class="muted">${esc(i.noScores)}</p>`}</article>`;
  const practiceForm = $('practice-form');
  if (practiceForm) {
    fillPracticeForm(account, practiceForm, "profile");
    practiceForm.addEventListener("click", event => {
      const btn = event.target.closest("[data-practice]");
      if (!btn) return;
      setPracticeValue(btn.dataset.practice, btn.dataset.value, practiceForm, "profile");
      if (btn.dataset.practice === "growth_goal" && btn.dataset.value === "custom") $("profile-goal-custom")?.focus();
    });
    practiceForm.onsubmit = async event => {
      event.preventDefault();
      showError($("practice-error"), "");
      $("practice-saved").classList.add("hidden");
      $("practice-save").disabled = true;
      try {
        const payload = collectPractice(true, "profile");
        payload.show_in_leaderboard = !!$("profile-leaderboard")?.checked;
        const res = await fetch("/api/auth/profile", { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
        const body = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(ac()[body.detail] || ac().auth_profile);
        accountState.user = body.account;
        bindAccount();
        $("practice-saved").classList.remove("hidden");
      } catch (err) {
        showError($("practice-error"), err.message || ac().auth_network);
      } finally {
        $("practice-save").disabled = false;
      }
    };
  }
  $('profile-refresh').onclick=loadProfile;
  if ($('profile-start')) $('profile-start').onclick=()=>setView('analyze');
  if (typeof Chart!=='undefined') {
    const counts=Array.from({length:12},(_,n)=>data.activity.slice(n*7,n*7+7).reduce((sum,d)=>sum+d.count,0));
    accountState.profileChart.push(new Chart($('activity-chart'),{type:'bar',data:{labels:counts.map((_,n)=>dateLabel(data.activity[n*7].date)),datasets:[{label:i.events,data:counts,backgroundColor:'#0f766e',borderRadius:5}]},options:{responsive:true,maintainAspectRatio:false,scales:{y:{beginAtZero:true,title:{display:true,text:i.events},ticks:{precision:0}},x:{title:{display:true,text:i.week},grid:{display:false}}},plugins:{legend:{display:false}}}}));
    if(data.scores.length) accountState.profileChart.push(new Chart($('profile-scores-chart'),{type:'line',data:{labels:data.scores.map(row=>dateLabel(row.created_at.slice(0,10))),datasets:[{label:i.score,data:data.scores.map(row=>row.score5 ?? score5(row.average_score)),borderColor:'#0f766e',backgroundColor:'#e7f2eb',fill:true,tension:.2,pointRadius:4}]},options:{responsive:true,maintainAspectRatio:false,scales:{y:{min:1,max:5,title:{display:true,text:i.score+' / 5'}}},plugins:{legend:{display:false}}}}));
  }
  refreshIcons();
}
