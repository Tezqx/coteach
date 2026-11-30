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
      navExample: "Пример",
      navLeaderboard: "Рейтинг",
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
      how2Text: "Структурированная обратная связь по критериям, аналитика времени речи, чат с коучем по разбору и выгрузка отчёта в PDF или DOCX.",
      how3Title: "Растите по плану",
      how3Text: "Персональная программа роста, сравнение «Было → Стало» и карточка прогресса, которой можно поделиться.",
      exampleEyebrow: "Живой пример",
      exampleTitle: "Пример разбора урока и прогресса",
      exampleDek: "Так выглядит обратная связь CoTeach: конкретный разбор занятия и видимый рост за несколько недель. Это иллюстрация, а не данные реального учителя.",
      exampleBadge: "Демо-пример",
      exampleTabsLabel: "Примеры по формату обучения",
      exampleTabSchool: "Школа",
      exampleTabUniversity: "Университет",
      exampleTabOnline: "Онлайн-курс",
      exampleReviewKicker: "Пример разбора урока",
      exampleProgressKicker: "Пример прогресса за 4 недели",
      exampleStrengths: "Сильные стороны",
      exampleTips: "Точки роста и шаг на следующий урок",
      exampleSkills: "Освоенные фокусы",
      exampleDeltaNote: "+1.2 балла к средней оценке",
      exampleLesson: "Урок",
      exampleChartLabel: "Рост оценки за четыре урока",
      boardEyebrow: "Геймификация",
      boardTitle: "Звания и таблица лидеров",
      boardDek: "Учителя растут от разбора к разбору. Здесь видно, как устроены звания CoTeach и кто сейчас впереди по средней оценке из 5.",
      ranksKicker: "Таблица званий",
      ranksTitle: "Как учителя растут в CoTeach",
      ranksFormula: "Звание зависит только от качества практики: средний балл из 5 за последние 10 уникальных уроков (балл = 1 + 4 × (балл рубрики − 1) / 3). Активность показана отдельно. Первые 5 уроков с оценкой формируют базовую линию.",
      ranksCalibration: "Базовая линия: звание появится после 5 уроков с оценкой",
      leadersKicker: "Таблица лидеров",
      leadersTitle: "Кто сейчас впереди",
      livePill: "Живой рейтинг",
      filtersLabel: "Фильтр по формату обучения",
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
      emptyText: "Пока в живой таблице ещё нет преподавателей с разобранными уроками. Разберите первый урок — и ваше имя может появиться здесь. Ниже — наглядный демо-пример, не реальные учителя.",
      emptyCta: "Открыть CoTeach →",
      demoBadge: "Демо-пример таблицы лидеров",
      scoreOutOf: "из 5",
      youLabel: "Вы",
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
      navExample: "Үлгі",
      navLeaderboard: "Рейтинг",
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
      how2Text: "Критерийлер бойынша құрылымды кері байланыс, сөйлеу аналитикасы, талдау бойынша коуч-чат және PDF не DOCX есебі.",
      how3Title: "Жоспармен өсіңіз",
      how3Text: "Жеке өсу бағдарламасы, «Бұрын → Кейін» салыстыруы және бөлісуге болатын прогресс карточкасы.",
      exampleEyebrow: "Нақты үлгі",
      exampleTitle: "Сабақ талдауы мен прогресс үлгісі",
      exampleDek: "CoTeach кері байланысы осылай көрінеді: нақты сабақ талдауы және бірнеше аптадағы айқын өсу. Бұл иллюстрация, нақты мұғалімнің деректері емес.",
      exampleBadge: "Демо-мысал",
      exampleTabsLabel: "Оқыту форматы бойынша үлгілер",
      exampleTabSchool: "Мектеп",
      exampleTabUniversity: "Университет",
      exampleTabOnline: "Онлайн-курс",
      exampleReviewKicker: "Сабақ талдауының үлгісі",
      exampleProgressKicker: "4 аптадағы прогресс үлгісі",
      exampleStrengths: "Күшті тұстар",
      exampleTips: "Өсу нүктелері және келесі сабаққа қадам",
      exampleSkills: "Игерілген фокустар",
      exampleDeltaNote: "Орташа баға +1.2 ұпайға өсті",
      exampleLesson: "Сабақ",
      exampleChartLabel: "Төрт сабақтағы баға өсімі",
      boardEyebrow: "Геймификация",
      boardTitle: "Атақтар және көшбасшылар кестесі",
      boardDek: "Мұғалімдер талдаудан талдауға өседі. Мұнда CoTeach атақтары қалай берілетіні және 5 балдық шкала бойынша кім алда екені көрінеді.",
      ranksKicker: "Атақтар кестесі",
      ranksTitle: "CoTeach-та мұғалімдер қалай өседі",
      ranksFormula: "Атақ тек тәжірибе сапасына байланысты: соңғы 10 бірегей сабақтың 5-тен орташа ұпайы (ұпай = 1 + 4 × (рубрика ұпайы − 1) / 3). Белсенділік бөлек көрсетіледі. Бағаланған алғашқы 5 сабақ бастапқы деңгейді қалыптастырады.",
      ranksCalibration: "Бастапқы деңгей: атақ бағаланған 5 сабақтан кейін пайда болады",
      leadersKicker: "Көшбасшылар кестесі",
      leadersTitle: "Қазір кім алда",
      livePill: "Тірі рейтинг",
      filtersLabel: "Оқыту форматы бойынша сүзгі",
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
      emptyText: "Қазір тірі кестеде талданған сабағы бар оқытушылар жоқ. Алғашқы сабақты талдаңыз — есіміңіз осында пайда болуы мүмкін. Төменде — көрнекі демо-мысал, нақты мұғалімдер емес.",
      emptyCta: "CoTeach ашу →",
      demoBadge: "Көшбасшылар кестесінің демо-мысалы",
      scoreOutOf: "5-тен",
      youLabel: "Сіз",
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
      navExample: "Example",
      navLeaderboard: "Leaderboard",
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
      how2Text: "Structured criteria-based feedback, talk-time analytics, a follow-up coach chat, and a PDF or DOCX export.",
      how3Title: "Follow a growth plan",
      how3Text: "Follow a personal growth program, compare Before → After, and share a progress card.",
      exampleEyebrow: "A working example",
      exampleTitle: "Sample lesson review and progress",
      exampleDek: "This is what CoTeach feedback looks like: a concrete session review and visible growth over a few weeks. It is an illustration, not a real teacher’s data.",
      exampleBadge: "Sample example",
      exampleTabsLabel: "Examples by teaching setting",
      exampleTabSchool: "School",
      exampleTabUniversity: "University",
      exampleTabOnline: "Online course",
      exampleReviewKicker: "Sample lesson review",
      exampleProgressKicker: "Sample progress over 4 weeks",
      exampleStrengths: "Strengths",
      exampleTips: "Growth points and a next-lesson step",
      exampleSkills: "Focus skills completed",
      exampleDeltaNote: "+1.2 points on the average score",
      exampleLesson: "Lesson",
      exampleChartLabel: "Score growth across four lessons",
      boardEyebrow: "Gamification",
      boardTitle: "Ranks and the teacher leaderboard",
      boardDek: "Teachers grow from one review to the next. Here you can see how CoTeach ranks work and who currently leads on a 5-point average.",
      ranksKicker: "Ranks table",
      ranksTitle: "How teachers level up in CoTeach",
      ranksFormula: "Your rank depends only on practice quality: the average score out of 5 of your last 10 unique lessons (score = 1 + 4 × (rubric score − 1) / 3). Activity is shown separately. Your first 5 scored lessons form your baseline.",
      ranksCalibration: "Baseline: a rank appears after 5 scored lessons",
      leadersKicker: "Teacher leaderboard",
      leadersTitle: "Who is ahead right now",
      livePill: "Live ranking",
      filtersLabel: "Filter by teaching context",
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
      emptyText: "No teachers with reviewed lessons are on the live board yet. Review your first lesson and your name can appear here. Below is a clearly labeled demo, not real teachers.",
      emptyCta: "Open CoTeach →",
      demoBadge: "Demo example of the leaderboard",
      scoreOutOf: "out of 5",
      youLabel: "You",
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


  const EXAMPLES = {
    ru: {
      school: {
        title: "Алгебра, 8 класс · Линейные функции",
        type: "План урока",
        score: 4.2,
        bars: [
          { label: "Цели и структура", value: 4.4 },
          { label: "Вовлечённость", value: 3.8 },
          { label: "Обратная связь", value: 4.0 },
          { label: "Темп и ясность", value: 4.5 }
        ],
        strengths: [
          "Цель урока сформулирована просто и видна на доске с первой минуты.",
          "Задача с графиком даёт ученикам время подумать, а не только повторить формулу."
        ],
        tips: [
          { title: "Поднимите вопрос от повторения к объяснению", quote: "Как изменится график, если коэффициент k станет отрицательным?" },
          { title: "Закройте урок двумя критериями успеха", quote: "В последние 4 минуты ученик сам проверяет: «Я могу объяснить наклон прямой» и «Я могу построить график по двум точкам»." }
        ],
        lessons: [3.4, 3.8, 4.2, 4.6],
        delta: "+1.2",
        deltaNote: "+1.2 балла к средней оценке",
        talkLabel: "Речь учеников",
        talkFrom: 19,
        talkTo: 34,
        skills: ["Открытые вопросы", "Время на практику", "Видимые критерии успеха"]
      },
      university: {
        title: "Теория вероятностей, 2 курс · Семинар",
        type: "Семинар",
        score: 4.3,
        bars: [
          { label: "Цели и структура", value: 4.3 },
          { label: "Вовлечённость", value: 4.1 },
          { label: "Обратная связь", value: 4.0 },
          { label: "Темп и ясность", value: 4.6 }
        ],
        strengths: [
          "Задача со страховым случаем сразу связывает условную вероятность с профессиональной практикой.",
          "После вопроса остаётся пауза: студенты успевают сформулировать гипотезу до объяснения."
        ],
        tips: [
          { title: "Сделайте дискуссию столкновением аргументов", quote: "Почему здесь работает формула Байеса, а не простое отношение частот?" },
          { title: "Закрепите мысль выходным билетом", quote: "В одном предложении: где эта модель ломается, если данные смещены?" }
        ],
        lessons: [3.5, 3.9, 4.2, 4.5],
        delta: "+1.0",
        deltaNote: "+1.0 балла к средней оценке",
        talkLabel: "Речь студентов",
        talkFrom: 22,
        talkTo: 38,
        skills: ["Дискуссия в семинаре", "Связь теории с практикой", "Обратная связь по аргументации"]
      },
      online_courses: {
        title: "Python для начинающих · Живой вебинар",
        type: "Вебинар",
        score: 4.1,
        bars: [
          { label: "Цели и структура", value: 4.2 },
          { label: "Вовлечённость", value: 3.9 },
          { label: "Обратная связь", value: 4.0 },
          { label: "Темп и ясность", value: 4.3 }
        ],
        strengths: [
          "Ошибка в коде разбирается вслух и в чате одновременно — новички не теряются за быстрым набором.",
          "Короткие паузы «попробуйте сами 90 секунд» уже появляются, хотя их пока мало."
        ],
        tips: [
          { title: "Перед демо соберите прогноз в чате", quote: "Что выведет этот цикл — 4, 5 или ошибку? Разберём самый частый ответ." },
          { title: "После новой конструкции дайте шаблон ответа", quote: "Напишите в чат одну строку, где вы используете этот метод на своих данных." }
        ],
        lessons: [3.3, 3.7, 4.0, 4.4],
        delta: "+1.1",
        deltaNote: "+1.1 балла к средней оценке",
        talkLabel: "Ответы участников",
        talkFrom: 14,
        talkTo: 29,
        skills: ["Интерактив в чате", "Паузы на практику", "Удержание внимания на экране"]
      }
    },
    kk: {
      school: {
        title: "Алгебра, 8-сынып · Сызықтық функциялар",
        type: "Сабақ жоспары",
        score: 4.2,
        bars: [
          { label: "Мақсат пен құрылым", value: 4.4 },
          { label: "Тартқыштық", value: 3.8 },
          { label: "Кері байланыс", value: 4.0 },
          { label: "Қарқын мен айқындық", value: 4.5 }
        ],
        strengths: [
          "Сабақ мақсаты қарапайым тұжырымдалған және алғашқы минуттан тақтада көрінеді.",
          "График есебі оқушыларға тек формуланы қайталамай, ойлануға уақыт береді."
        ],
        tips: [
          { title: "Сұрақты қайталаудан түсіндіруге көтеріңіз", quote: "k коэффициенті теріс болса, график қалай өзгереді?" },
          { title: "Сабақты екі табыс критерийімен жабыңыз", quote: "Соңғы 4 минутта оқушы өзі тексереді: «Түзудің еңісін түсіндіре аламын» және «Екі нүкте бойынша график тұрғыза аламын»." }
        ],
        lessons: [3.4, 3.8, 4.2, 4.6],
        delta: "+1.2",
        deltaNote: "Орташа баға +1.2 ұпайға өсті",
        talkLabel: "Оқушылардың сөйлеуі",
        talkFrom: 19,
        talkTo: 34,
        skills: ["Ашық сұрақтар", "Практикаға уақыт", "Көрінетін табыс критерийлері"]
      },
      university: {
        title: "Ықтималдықтар теориясы, 2-курс · Семинар",
        type: "Семинар",
        score: 4.3,
        bars: [
          { label: "Мақсат пен құрылым", value: 4.3 },
          { label: "Тартқыштық", value: 4.1 },
          { label: "Кері байланыс", value: 4.0 },
          { label: "Қарқын мен айқындық", value: 4.6 }
        ],
        strengths: [
          "Сақтандыру жағдайындағы есеп шартты ықтималдықты кәсіби тәжірибемен бірден байланыстырады.",
          "Сұрақтан кейін үзіліс қалады: студенттер түсіндірмеге дейін болжам айтуға үлгереді."
        ],
        tips: [
          { title: "Пікірталасты дәлелдер қақтығысына айналдырыңыз", quote: "Мұнда неге қарапайым жиілік қатынасы емес, Байес формуласы жұмыс істейді?" },
          { title: "Ойды шығу билетімен бекітіңіз", quote: "Бір сөйлеммен: деректер ығысқанда бұл модель қай жерде бұзылады?" }
        ],
        lessons: [3.5, 3.9, 4.2, 4.5],
        delta: "+1.0",
        deltaNote: "Орташа баға +1.0 ұпайға өсті",
        talkLabel: "Студенттердің сөйлеуі",
        talkFrom: 22,
        talkTo: 38,
        skills: ["Семинардағы пікірталас", "Теория мен тәжірибенің байланысы", "Дәлелге кері байланыс"]
      },
      online_courses: {
        title: "Бастаушыларға арналған Python · Тікелей вебинар",
        type: "Вебинар",
        score: 4.1,
        bars: [
          { label: "Мақсат пен құрылым", value: 4.2 },
          { label: "Тартқыштық", value: 3.9 },
          { label: "Кері байланыс", value: 4.0 },
          { label: "Қарқын мен айқындық", value: 4.3 }
        ],
        strengths: [
          "Кодтағы қате дауыстап және чатта бірге талданады — бастаушылар жылдам теруден адаспайды.",
          "«90 секунд өзіңіз көріңіз» сияқты қысқа үзілістер пайда болған, бірақ әзірге аз."
        ],
        tips: [
          { title: "Демоның алдында чатта болжам жинаңыз", quote: "Бұл цикл не шығарады — 4, 5 пе, әлде қате ме? Ең жиі жауапты талдаймыз." },
          { title: "Жаңа конструкциядан кейін жауап үлгісін беріңіз", quote: "Чатқа осы әдісті өз деректеріңізде қолданатын бір жол жазыңыз." }
        ],
        lessons: [3.3, 3.7, 4.0, 4.4],
        delta: "+1.1",
        deltaNote: "Орташа баға +1.1 ұпайға өсті",
        talkLabel: "Қатысушылардың жауаптары",
        talkFrom: 14,
        talkTo: 29,
        skills: ["Чаттағы интерактив", "Практикаға үзілістер", "Экрандағы назарды ұстау"]
      }
    },
    en: {
      school: {
        title: "Algebra, grade 8 · Linear functions",
        type: "Lesson plan",
        score: 4.2,
        bars: [
          { label: "Goals and structure", value: 4.4 },
          { label: "Engagement", value: 3.8 },
          { label: "Feedback", value: 4.0 },
          { label: "Pacing and clarity", value: 4.5 }
        ],
        strengths: [
          "The lesson objective is plainly worded and visible on the board from the first minute.",
          "The graphing task gives students time to think, not only to repeat a formula."
        ],
        tips: [
          { title: "Lift the question from recall to explanation", quote: "How will the graph change if the coefficient k becomes negative?" },
          { title: "Close the lesson with two success criteria", quote: "In the last 4 minutes, students self-check: “I can explain the slope” and “I can plot the graph from two points.”" }
        ],
        lessons: [3.4, 3.8, 4.2, 4.6],
        delta: "+1.2",
        deltaNote: "+1.2 points on the average score",
        talkLabel: "Student talk",
        talkFrom: 19,
        talkTo: 34,
        skills: ["Open questions", "Time for practice", "Visible success criteria"]
      },
      university: {
        title: "Probability theory, year 2 · Seminar",
        type: "Seminar",
        score: 4.3,
        bars: [
          { label: "Goals and structure", value: 4.3 },
          { label: "Engagement", value: 4.1 },
          { label: "Feedback", value: 4.0 },
          { label: "Pacing and clarity", value: 4.6 }
        ],
        strengths: [
          "An insurance-case problem immediately links conditional probability to professional practice.",
          "A pause after the question lets students form a hypothesis before the explanation."
        ],
        tips: [
          { title: "Turn discussion into a clash of arguments", quote: "Why does Bayes’ rule work here, rather than a simple ratio of frequencies?" },
          { title: "Lock the idea in with an exit ticket", quote: "In one sentence: where does this model break if the data are biased?" }
        ],
        lessons: [3.5, 3.9, 4.2, 4.5],
        delta: "+1.0",
        deltaNote: "+1.0 points on the average score",
        talkLabel: "Student talk",
        talkFrom: 22,
        talkTo: 38,
        skills: ["Seminar discussion", "Theory-to-practice links", "Feedback on argumentation"]
      },
      online_courses: {
        title: "Python for beginners · Live webinar",
        type: "Webinar",
        score: 4.1,
        bars: [
          { label: "Goals and structure", value: 4.2 },
          { label: "Engagement", value: 3.9 },
          { label: "Feedback", value: 4.0 },
          { label: "Pacing and clarity", value: 4.3 }
        ],
        strengths: [
          "A coding error is unpacked aloud and in chat at once, so beginners are not lost in fast typing.",
          "Short “try it yourself for 90 seconds” pauses are already appearing, even if there are still too few."
        ],
        tips: [
          { title: "Collect a prediction in chat before the demo", quote: "What will this loop print — 4, 5, or an error? We’ll unpack the most common answer." },
          { title: "After each new construct, give a reply template", quote: "Drop one line in chat where you use this method on your own data." }
        ],
        lessons: [3.3, 3.7, 4.0, 4.4],
        delta: "+1.1",
        deltaNote: "+1.1 points on the average score",
        talkLabel: "Participant responses",
        talkFrom: 14,
        talkTo: 29,
        skills: ["Chat interaction", "Pauses for practice", "Holding attention on screen"]
      }
    }
  };

  let exampleTab = "school";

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
    renderExample(false);
    renderRanks();
    renderLeaderboard();
  }


  function esc(value) {
    return String(value ?? "").replace(/[&<>"']/g, (ch) => (
      { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]
    ));
  }

  function exampleData() {
    const pack = EXAMPLES[lang] || EXAMPLES.ru;
    return pack[exampleTab] || pack.school;
  }

  function chartGeometry(scores) {
    const width = 320, height = 160, padX = 28, padTop = 22, padBottom = 32;
    const min = 3, max = 5;
    const innerW = width - padX * 2;
    const innerH = height - padTop - padBottom;
    const pts = scores.map((score, i) => {
      const x = padX + (i * innerW) / Math.max(1, scores.length - 1);
      const y = padTop + (1 - (score - min) / (max - min)) * innerH;
      return { x, y, score };
    });
    const line = pts.map((p, i) => `${i ? "L" : "M"}${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");
    const last = pts[pts.length - 1];
    const first = pts[0];
    const area = `${line} L${last.x.toFixed(1)} ${height - padBottom} L${first.x.toFixed(1)} ${height - padBottom} Z`;
    return { pts, line, area, width, height, padTop, padBottom, min, max };
  }

  function renderExample(animate) {
    const root = document.getElementById("example-showcase");
    const data = exampleData();
    if (!root || !data) return;
    const pack = I18N[lang] || I18N.ru;
    const title = document.getElementById("example-review-title");
    const type = document.getElementById("example-type");
    const score = document.getElementById("example-score");
    if (title) title.textContent = data.title;
    if (type) type.textContent = data.type;
    if (score) score.textContent = data.score.toFixed(1);
    const scoreWrap = document.querySelector(".example-score");
    if (scoreWrap) scoreWrap.setAttribute("aria-label", `${pack.exampleReviewKicker || ""} ${data.score.toFixed(1)} / 5`);
    const rubric = document.getElementById("example-rubric");
    if (rubric) {
      rubric.innerHTML = data.bars.map((item) => {
        const pct = Math.round((item.value / 5) * 100);
        return `<li><div class="row"><span>${esc(item.label)}</span><strong>${item.value.toFixed(1)}</strong></div><span class="example-track"><i style="--value:${pct}%"></i></span></li>`;
      }).join("");
    }
    const strengths = document.getElementById("example-strengths");
    if (strengths) strengths.innerHTML = data.strengths.map((item) => `<li>${esc(item)}</li>`).join("");
    const tips = document.getElementById("example-tips");
    if (tips) {
      tips.innerHTML = data.tips.map((item) => `<li><strong>${esc(item.title)}</strong><span class="example-quote">${esc(item.quote)}</span></li>`).join("");
    }
    const progressTitle = document.getElementById("example-progress-title");
    if (progressTitle) {
      const first = data.lessons[0].toFixed(1);
      const last = data.lessons[data.lessons.length - 1].toFixed(1);
      progressTitle.textContent = lang === "en"
        ? `From ${first} to ${last} in four lessons`
        : lang === "kk"
          ? `Төрт сабақта ${first}-тен ${last}-ке`
          : `От ${first} до ${last} за четыре урока`;
    }
    const delta = document.getElementById("example-delta");
    if (delta) delta.textContent = data.delta;
    const deltaNote = document.getElementById("example-delta-note");
    if (deltaNote) deltaNote.textContent = data.deltaNote;
    const talkLabel = document.getElementById("example-talk-label");
    const talkFrom = document.getElementById("example-talk-from");
    const talkTo = document.getElementById("example-talk-to");
    if (talkLabel) talkLabel.textContent = data.talkLabel;
    if (talkFrom) talkFrom.textContent = `${data.talkFrom}%`;
    if (talkTo) talkTo.textContent = `${data.talkTo}%`;
    const fromBar = document.getElementById("example-talk-from-bar");
    const toBar = document.getElementById("example-talk-to-bar");
    if (fromBar) fromBar.style.setProperty("--value", `${data.talkFrom}%`);
    if (toBar) toBar.style.setProperty("--value", `${data.talkTo}%`);
    const skills = document.getElementById("example-skills");
    if (skills) skills.innerHTML = data.skills.map((item) => `<li>${esc(item)}</li>`).join("");
    const svg = document.getElementById("example-chart");
    if (svg) {
      const geo = chartGeometry(data.lessons);
      const grid = svg.querySelector(".example-gridlines");
      const line = svg.querySelector(".example-line");
      const area = svg.querySelector(".example-area");
      const dots = svg.querySelector(".example-dots");
      const labels = svg.querySelector(".example-xlabels");
      const chartLabel = document.getElementById("example-chart-label");
      if (chartLabel) chartLabel.textContent = pack.exampleChartLabel || "";
      if (grid) {
        const y5 = geo.padTop;
        const y4 = geo.padTop + (geo.height - geo.padTop - geo.padBottom) / 2;
        const y3 = geo.height - geo.padBottom;
        grid.innerHTML = [y5, y4, y3].map((y) => `<line class="gridline" x1="20" x2="300" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" />`).join("");
      }
      if (line) {
        line.setAttribute("d", geo.line);
        try {
          const length = line.getTotalLength();
          line.style.strokeDasharray = String(length);
          line.style.strokeDashoffset = animate ? String(length) : "0";
        } catch {
          line.style.strokeDasharray = "none";
          line.style.strokeDashoffset = "0";
        }
      }
      if (area) area.setAttribute("d", geo.area);
      if (dots) {
        dots.innerHTML = geo.pts.map((pt, i) => (
          `<g class="example-dot-wrap" style="animation-delay:${0.15 + i * 0.12}s">
            <circle class="example-dot" cx="${pt.x.toFixed(1)}" cy="${pt.y.toFixed(1)}" r="5" style="animation-delay:${0.15 + i * 0.12}s"></circle>
            <text class="score-label" x="${pt.x.toFixed(1)}" y="${(pt.y - 10).toFixed(1)}" text-anchor="middle">${pt.score.toFixed(1)}</text>
          </g>`
        )).join("");
      }
      if (labels) {
        labels.innerHTML = geo.pts.map((pt, i) => (
          `<text class="xlabel" x="${pt.x.toFixed(1)}" y="152" text-anchor="middle">${esc(pack.exampleLesson)} ${i + 1}</text>`
        )).join("");
      }
    }
    document.querySelectorAll("[data-example-tab]").forEach((btn) => {
      const on = btn.getAttribute("data-example-tab") === exampleTab;
      btn.classList.toggle("is-active", on);
      btn.setAttribute("aria-selected", String(on));
    });
    if (animate) {
      root.classList.remove("example-showcase-ready");
      void root.offsetWidth;
      requestAnimationFrame(() => root.classList.add("example-showcase-ready"));
    } else if (root.classList.contains("is-in-view") || reduce) {
      root.classList.add("example-showcase-ready");
    }
  }

  function bindExample() {
    const root = document.getElementById("example-showcase");
    if (!root) return;
    document.querySelectorAll("[data-example-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const next = btn.getAttribute("data-example-tab");
        if (!next || next === exampleTab) return;
        exampleTab = next;
        root.classList.add("is-switching");
        window.setTimeout(() => {
          renderExample(true);
          root.classList.remove("is-switching");
        }, 140);
      });
    });
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        root.classList.add("is-in-view");
        renderExample(true);
        io.disconnect();
      });
    }, { threshold: 0.28 });
    if (reduce) {
      root.classList.add("is-in-view");
      renderExample(false);
    } else {
      io.observe(root);
    }
  }


  let ranksCatalog = null;
  let leaderboardContext = "all";
  let leaderboardLive = null;

  const DEMO_LEADERS = [
    { display_name: "Алия Нурланова", teaching_context: "school", experience_years: "7+", primary_subject: "Математика", avg_score: 4.6, lessons_count: 12, rank_level: 3 },
    { display_name: "Ерлан Сатыбалдиев", teaching_context: "university", experience_years: "3-7", primary_subject: "История", avg_score: 4.4, lessons_count: 9, rank_level: 3 },
    { display_name: "Айгерим Касымова", teaching_context: "online_courses", experience_years: "1-3", primary_subject: "Python", avg_score: 4.25, lessons_count: 8, rank_level: 2 },
    { display_name: "Нурлан Беков", teaching_context: "school", experience_years: "3-7", primary_subject: "Биология", avg_score: 4.1, lessons_count: 6, rank_level: 2 },
  ];

  function contextLabel(value) {
    const pack = I18N[lang] || I18N.ru;
    return ({ school: pack.contextSchool, university: pack.contextUniversity, online_courses: pack.contextOnline }[value]) || value || "—";
  }

  function experienceLabel(value) {
    const pack = I18N[lang] || I18N.ru;
    return ({ "<1": pack.expLt1, "1-3": pack.exp13, "3-7": pack.exp37, "7+": pack.exp7 }[value]) || value || "—";
  }

  function rankMeta(level) {
    const pack = I18N[lang] || I18N.ru;
    if (!ranksCatalog || level == null || !ranksCatalog.levels[level]) {
      return { title: pack.ranksCalibration, color: "#94A3B8", icon: "hourglass", criteria: "", description: "" };
    }
    const item = ranksCatalog.levels[level];
    return {
      title: (item.title && (item.title[lang] || item.title.ru)) || "",
      color: item.color,
      icon: item.icon,
      criteria: (item.criteria && (item.criteria[lang] || item.criteria.ru)) || "",
      description: (item.description && (item.description[lang] || item.description.ru)) || "",
    };
  }

  function renderRanks() {
    const grid = document.getElementById("ranks-grid");
    const formula = document.getElementById("ranks-formula");
    if (!grid) return;
    const pack = I18N[lang] || I18N.ru;
    if (formula && ranksCatalog && ranksCatalog.formula) {
      formula.textContent = ranksCatalog.formula[lang] || ranksCatalog.formula.ru || pack.ranksFormula;
    } else if (formula) {
      formula.textContent = pack.ranksFormula;
    }
    if (!ranksCatalog) {
      grid.innerHTML = "";
      return;
    }
    grid.innerHTML = ranksCatalog.levels.map((item) => {
      const title = item.title[lang] || item.title.ru;
      const criteria = item.criteria[lang] || item.criteria.ru;
      const description = item.description[lang] || item.description.ru;
      return `<article class="rank-tile" style="--rank-color:${esc(item.color)}">
        <span class="rank-tile-level">${item.level + 1}</span>
        <h4>${esc(title)}</h4>
        <p class="rank-tile-criteria">${esc(criteria)}</p>
        <p>${esc(description)}</p>
      </article>`;
    }).join("");
  }

  function demoEntries() {
    return DEMO_LEADERS
      .filter((row) => leaderboardContext === "all" || row.teaching_context === leaderboardContext)
      .map((row, index) => ({ ...row, position: index + 1, rank: { level: row.rank_level }, is_current: false }));
  }

  function renderLeaderboard() {
    const wrap = document.getElementById("leaderboard-table-wrap");
    const empty = document.getElementById("leaderboard-empty");
    const badge = document.getElementById("leaderboard-demo-badge");
    const live = document.getElementById("leaderboard-live");
    if (!wrap) return;
    const pack = I18N[lang] || I18N.ru;
    const isLive = !!(leaderboardLive && Array.isArray(leaderboardLive.entries) && leaderboardLive.entries.length);
    const rows = isLive ? leaderboardLive.entries : demoEntries();
    if (live) live.classList.toggle("hidden", !isLive);
    if (empty) empty.classList.toggle("hidden", isLive);
    if (badge) badge.classList.toggle("hidden", isLive);
    if (!rows.length) {
      wrap.innerHTML = "";
      return;
    }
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
          const rank = rankMeta(row.rank && row.rank.level);
          const you = row.is_current ? `<span class="you-pill">${esc(pack.youLabel)}</span>` : "";
          const score = Number(row.avg_score).toFixed(2).replace(/\.?0+$/, (m) => m.startsWith(".") ? m.replace(/0+$/, "").replace(/\.$/, ".0") : "") ;
          const pretty = Number(row.avg_score).toLocaleString(lang === "kk" ? "kk-KZ" : lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
          return `<tr class="${row.is_current ? "is-you" : ""}">
            <td data-label="${esc(pack.colPlace)}"><span class="board-place">${row.position}</span></td>
            <td data-label="${esc(pack.colTeacher)}">
              <div class="board-teacher">
                <strong>${esc(row.display_name)}</strong>${you}
                <span class="rank-chip" style="--rank-color:${esc(rank.color)}">${esc(rank.title)}</span>
              </div>
            </td>
            <td data-label="${esc(pack.colScore)}"><strong class="board-score">${esc(pretty)}</strong> <span class="board-scale">/ 5</span></td>
            <td data-label="${esc(pack.colContext)}">${esc(contextLabel(row.teaching_context))}</td>
            <td data-label="${esc(pack.colExperience)}">${esc(experienceLabel(row.experience_years))}</td>
            <td data-label="${esc(pack.colLessons)}">${esc(row.lessons_count)}</td>
          </tr>`;
        }).join("")}
      </tbody>
    </table>`;
  }

  async function loadBoardData() {
    try {
      const [ranksRes, boardRes] = await Promise.all([
        fetch("/api/ranks"),
        fetch(`/api/leaderboard?context=${encodeURIComponent(leaderboardContext)}&limit=20&language=${encodeURIComponent(lang)}`),
      ]);
      if (ranksRes.ok) ranksCatalog = await ranksRes.json();
      if (boardRes.ok) leaderboardLive = await boardRes.json();
      else leaderboardLive = { entries: [] };
    } catch (err) {
      leaderboardLive = leaderboardLive || { entries: [] };
    }
    renderRanks();
    renderLeaderboard();
  }

  function bindLeaderboard() {
    document.querySelectorAll("[data-board-context]").forEach((btn) => {
      btn.addEventListener("click", () => {
        leaderboardContext = btn.getAttribute("data-board-context") || "all";
        document.querySelectorAll("[data-board-context]").forEach((el) => {
          el.classList.toggle("is-active", el === btn);
        });
        loadBoardData();
      });
    });
    loadBoardData();
  }

  applyLang(lang);
  bindExample();
  bindLeaderboard();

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
  const sectionIds = ["about", "audience", "problems", "how", "example", "leaderboard", "contacts"];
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
