"""One-click sample lessons for school, university, and online-course teachers."""
from __future__ import annotations

SAMPLES = [
    {
        "id": "school",
        "teaching_context": "school",
        "grade": "8",
        "material_type": "lesson_plan",
        "subject": {
            "ru": "Алгебра",
            "kk": "Алгебра",
            "en": "Algebra",
        },
        "title": {
            "ru": "Алгебра, 8 класс · Линейные функции",
            "kk": "Алгебра, 8-сынып · Сызықтық функциялар",
            "en": "Algebra, Grade 8 · Linear functions",
        },
        "text": {
            "ru": """Тема: Линейная функция y = kx + b. Класс: 8. Длительность: 45 минут.
Цель урока: учащиеся научатся распознавать линейную функцию, определять k и b по графику и формуле и приводить житейский пример (тариф такси, расход воды).
Критерии успеха: ученик записывает формулу, объясняет смысл k и b, строит график по двум точкам и отвечает на вопрос «что будет, если k увеличить?».

1. Организационный момент и актуализация (5 мин).
Приветствие. На доске — график «стоимость поездки»: старт 400 ₸, затем 150 ₸ за километр. Вопрос: «Как записать это формулой? Что здесь постоянное, а что растёт?» Парный обмен 30 секунд.

2. Объяснение нового материала (12 мин).
Ввожу y = kx + b. k — коэффициент наклона (на сколько меняется y, когда x увеличивается на 1), b — начальное значение (точка пересечения с осью y). Показываю три графика: k>0, k=0, k<0. Спрашиваю: «Какой график описывает остывание чая? Почему?»
Короткий пример у доски: y = 2x + 1, таблица значений, две точки, прямая.

3. Практика (18 мин).
Задание 1 (все): по формуле y = −0,5x + 4 найти y при x = 0, 2, 8 и отметить точки.
Задание 2 (выбор уровня):
— уровень A: построить график y = 3x − 2;
— уровень B: по графику определить k и b, записать формулу;
— уровень C: придумать свой жизненный сюжет и записать для него линейную функцию.
Работа в парах, я хожу и задаю уточняющие вопросы, а не сразу даю правильный ответ.

4. Обсуждение и рефлексия (8 мин).
3 пары показывают свои сюжеты. Вопрос классу: «Где эта модель уже не работает?» (скидка после 10 км, ночной тариф). Выходной билет: одна формула и один вопрос, который ещё остался.

Домашнее задание: найти в жизни линейную зависимость, записать формулу и построить график. Можно на казахском или русском — как удобнее объяснять.""",
            "kk": """Тақырып: Сызықтық функция y = kx + b. Сынып: 8. Ұзақтығы: 45 минут.
Сабақ мақсаты: оқушылар сызықтық функцияны таниды, график пен формуладан k мен b-ны анықтайды және тұрмыстық мысал келтіреді (такси тарифі, су шығыны).
Табыс өлшемдері: оқушы формуланы жазады, k мен b мәнін түсіндіреді, екі нүкте бойынша график тұрғызады және «k-ны үлкейтсек не болады?» деген сұраққа жауап береді.

1. Ұйымдастыру және өзектендіру (5 мин).
Сәлемдесу. Тақтада «сапар құны» графигі: бастапқы 400 ₸, кейін әр шақырымға 150 ₸. Сұрақ: «Бұны формуламен қалай жазамыз? Не тұрақты, не өседі?» Жұппен 30 секунд пікірлесу.

2. Жаңа сабақты түсіндіру (12 мин).
y = kx + b енгіземін. k — еңкіштік коэффициенті (x 1-ге өскенде y қанша өзгереді), b — бастапқы мән (y осімен қиылысу нүктесі). Үш график көрсетемін: k>0, k=0, k<0. Сұраймын: «Шайдың сууы қай графикке сай? Неге?»
Тақтада қысқа мысал: y = 2x + 1, мәндер кестесі, екі нүкте, түзу.

3. Практика (18 мин).
1-тапсырма (барлығына): y = −0,5x + 4 формуласы бойынша x = 0, 2, 8 болғандағы y-ті табу және нүктелерді белгілеу.
2-тапсырма (деңгей таңдау):
— A деңгейі: y = 3x − 2 графигін тұрғызу;
— B деңгейі: графиктен k мен b-ны анықтап, формула жазу;
— C деңгейі: өз өмірлік сюжетін ойлап, сызықтық функция жазу.
Жұппен жұмыс, мен аралап жүріп нақтылайтын сұрақтар қоямын, бірден дұрыс жауап бермеймін.

4. Талқылау және рефлексия (8 мин).
3 жұп өз сюжетін көрсетеді. Сыныпқа сұрақ: «Бұл модель қай жерде жұмыс істемейді?» (10 шақырымнан кейінгі жеңілдік, түнгі тариф). Шығу билеті: бір формула және әлі қалған бір сұрақ.

Үй жұмысы: өмірден сызықтық тәуелділік тауып, формула жазып, график тұрғызу. Қазақша немесе орысша — түсіндіруге ыңғайлы тілде.""",
            "en": """Topic: The linear function y = kx + b. Grade: 8. Duration: 45 minutes.
Lesson aim: students will recognise a linear function, find k and b from a graph and a formula, and give a real-life example (taxi fare, water use).
Success criteria: a student writes the formula, explains the meaning of k and b, plots a graph from two points, and answers “what happens if k increases?”.

1. Settling in and activation (5 min).
Greeting. On the board: a “trip cost” graph — a 400 ₸ start, then 150 ₸ per kilometre. Question: “How do we write this as a formula? What stays constant, and what grows?” 30-second pair talk.

2. New material (12 min).
I introduce y = kx + b. k is the slope (how much y changes when x increases by 1); b is the starting value (the y-intercept). I show three graphs: k>0, k=0, k<0. I ask: “Which graph describes tea cooling down? Why?”
A short board example: y = 2x + 1, a value table, two points, a straight line.

3. Practice (18 min).
Task 1 (everyone): for y = −0.5x + 4, find y when x = 0, 2, 8 and plot the points.
Task 2 (choice of level):
— Level A: plot y = 3x − 2;
— Level B: read k and b from a graph and write the formula;
— Level C: invent a real-life story and write a linear function for it.
Pair work; I circulate with probing questions rather than giving the answer at once.

4. Discussion and reflection (8 min).
Three pairs share their stories. Class question: “Where does this model already fail?” (a discount after 10 km, a night tariff). Exit ticket: one formula and one remaining question.

Homework: find a linear relationship in everyday life, write the formula, and draw the graph. Students may explain in Kazakh or Russian, whichever helps them think more clearly.""",
        },
    },
    {
        "id": "university",
        "teaching_context": "university",
        "grade": "year-2",
        "material_type": "lecture",
        "subject": {
            "ru": "Алгоритмы и структуры данных",
            "kk": "Алгоритмдер мен деректер құрылымдары",
            "en": "Algorithms and data structures",
        },
        "title": {
            "ru": "Алгоритмы и структуры данных, 2 курс · Лекция",
            "kk": "Алгоритмдер мен деректер құрылымдары, 2-курс · Дәріс",
            "en": "Algorithms and data structures, Year 2 · Lecture",
        },
        "text": {
            "ru": """Лекция, 2 курс бакалавриата, 90 минут.
Тема: сравнение массива и связного списка; асимптотика вставки, поиска и удаления.
Цель: студенты смогут выбрать структуру под задачу, оценить время операций в O-нотации и аргументировать компромисс по памяти.
К концу пары студент приводит один прикладной кейс (лента сообщений, очередь печати, словарь терминов) и объясняет, почему выбрал массив или список.

1. Вход в тему (10 мин).
Вопрос в аудиторию: «Нужно хранить 10⁵ заявок и часто вставлять в середину — что возьмёте и почему?» Собираю 4–5 гипотез на доске, не оцениваю сразу. Коротко напоминаю O(1), O(n), O(log n) на привычных примерах.

2. Объяснение (30 мин).
Массив: доступ по индексу O(1), вставка/удаление в середине O(n), непрерывная память, кэш-локальность. Связный список: вставка по известному узлу O(1), поиск O(n), дополнительная память на указатели, хуже для кэша. Рисую обе структуры, проговариваю инварианты. Показываю маленький фрагмент псевдокода вставки.
Пауза 2 минуты: студенты в парах формулируют, какая операция «дорогая» в каждой структуре.

3. Разбор кейсов (25 мин).
Кейс 1: история чата — часто добавляем в конец, редко читаем середину.
Кейс 2: расписание аудиторий — много произвольного доступа по индексу дня.
Кейс 3: очередь поддержки — FIFO, удаление из головы.
Студенты голосуют, затем 3 минуты защищают выбор. Я добавляю вопрос: «А если данные не помещаются в RAM?» — мост к следующей теме.

4. Мини-практика и вопросы (15 мин).
На слайде — таблица операций, часть ячеек пустая. Заполняем вместе, затем один студент объясняет соседу. Открытые вопросы: «Почему бинарный поиск плохо ложится на список?» «Где массив проиграет даже при редких вставках?»

5. Заключение (10 мин).
Формулируем правило выбора в одном предложении. Домашнее: описать структуру для своего курсового проекта и оценить две ключевые операции. Можно прислать на казахском или русском.""",
            "kk": """Дәріс, бакалавриаттың 2-курсы, 90 минут.
Тақырып: массив пен байланысқан тізімді салыстыру; қосу, іздеу және жою асимптотикасы.
Мақсат: студенттер міндетке сай құрылым таңдай алады, операция уақытын O-нотада бағалайды және жад бойынша ымыраны дәлелдейді.
Дәріс соңында студент бір қолданбалы кейс келтіріп (хабарлама таспасы, баспа кезегі, терминдер сөздігі), массив не тізімді неге таңдағанын түсіндіреді.

1. Тақырыпқа кіріспе (10 мин).
Аудиторияға сұрақ: «10⁵ өтінімді сақтап, ортасына жиі қосу керек — нені аласыз және неге?» Тақтаға 4–5 жорамал жинаймын, бірден бағаламаймын. O(1), O(n), O(log n) ұғымдарын таныс мысалдармен қысқа еске саламын.

2. Түсіндіру (30 мин).
Массив: индекс бойынша қол жеткізу O(1), ортасына қосу/жою O(n), үздіксіз жад, кэш-локалдылық. Байланысқан тізім: белгілі торапқа қосу O(1), іздеу O(n), көрсеткіштерге қосымша жад, кэш үшін нашарлау. Екі құрылымды сызамын, инварианттарды айтамын. Қосудың кішігірім псевдокодын көрсетемін.
2 минуттық үзіліс: студенттер жұппен әр құрылымда қай операцияның «қымбат» екенін тұжырымдайды.

3. Кейстерді талдау (25 мин).
1-кейс: чат тарихы — соңына жиі қосамыз, ортасын сирек оқимыз.
2-кейс: аудитория кестесі — күн индексі бойынша көп еркін қол жеткізу.
3-кейс: қолдау кезегі — FIFO, басынан жою.
Студенттер дауыс береді, сосын 3 минут таңдауын қорғайды. Мен сұрақ қосамын: «Деректер RAM-ға сыймаса ше?» — келесі тақырыпқа көпір.

4. Мини-практика және сұрақтар (15 мин).
Слайдта операциялар кестесі, кей ұяшықтар бос. Бірге толтырамыз, кейін бір студент көршісіне түсіндіреді. Ашық сұрақтар: «Неге екілік іздеу тізімге нашар сәйкеседі?» «Сирек қосса да массив қайда ұтылады?»

5. Қорытынды (10 мин).
Таңдау ережесін бір сөйлеммен тұжырымдаймыз. Үй жұмысы: өз курстық жобасына құрылым сипаттап, екі негізгі операцияны бағалау. Қазақша немесе орысша жіберуге болады.""",
            "en": """Lecture, bachelor’s year 2, 90 minutes.
Topic: arrays versus linked lists; the asymptotics of insert, search, and delete.
Aim: students will choose a structure for a task, estimate operation time in O-notation, and justify the memory trade-off.
By the end of the session a student offers one applied case (a message feed, a print queue, a glossary) and explains why they chose an array or a list.

1. Entering the topic (10 min).
Question to the room: “You need to store 10⁵ requests and often insert in the middle — what do you pick, and why?” I collect 4–5 hypotheses on the board without judging them yet. A short reminder of O(1), O(n), and O(log n) with familiar examples.

2. Explanation (30 min).
Array: index access O(1), insert/delete in the middle O(n), contiguous memory, cache locality. Linked list: insert at a known node O(1), search O(n), extra pointer memory, weaker cache behaviour. I draw both structures and state the invariants, then show a short insertion pseudocode.
Two-minute pause: pairs name the “expensive” operation in each structure.

3. Case work (25 min).
Case 1: chat history — frequent appends, rare reads in the middle.
Case 2: room timetable — lots of random access by day index.
Case 3: support queue — FIFO, removal at the head.
Students vote, then spend 3 minutes defending the choice. I add: “What if the data no longer fits in RAM?” — a bridge to the next lecture.

4. Mini-practice and questions (15 min).
A slide shows an operations table with some cells blank. We fill it together; then one student explains it to a neighbour. Open questions: “Why is binary search a poor fit for a list?” “Where does an array still lose even if inserts are rare?”

5. Close (10 min).
We write a one-sentence rule of thumb. Homework: describe a structure for your coursework project and estimate two key operations. Submissions may be in Kazakh or Russian.""",
        },
    },
    {
        "id": "online_courses",
        "teaching_context": "online_courses",
        "grade": "beginner",
        "material_type": "webinar",
        "subject": {
            "ru": "Python для начинающих",
            "kk": "Бастаушыларға арналған Python",
            "en": "Python for beginners",
        },
        "title": {
            "ru": "Python для начинающих · Вебинар",
            "kk": "Бастаушыларға арналған Python · Вебинар",
            "en": "Python for beginners · Webinar",
        },
        "text": {
            "ru": """Вебинар, 60 минут. Аудитория: взрослые начинающие, смешанный уровень, онлайн-курс.
Тема: переменные, типы и цикл for на простых задачах.
Цель: к концу занятия участник напишет короткий скрипт, который перебирает список и печатает результат, и сможет объяснить, чем список отличается от одной переменной.
Удержание внимания: чат, опросы, общий редактор кода, паузы на практику 3–4 минуты.

1. Подключение и разминка (7 мин).
Приветствие, правила чата («вопрос — в чат с префиксом ?»). Опрос: «Писали ли уже цикл?» Да / пробовал / нет. Показываю итоговый мини-проект вебинара: список покупок и сумма.

2. Переменные и типы (12 мин).
Живой ввод name, price, count. Спрашиваю в чате: «Что получится, если сложить "3" + 1?» Собираю ответы, затем показываю TypeError и аккуратно объясняю int / str. Прошу двух участников написать в чат свой пример переменной из жизни (цена урока, количество домашек).

3. Список и цикл for (18 мин).
Ввожу prices = [200, 150, 400]. Сначала пишу цикл вместе с аудиторией, затем скрываю тело цикла и прошу дописать его в общем документе за 3 минуты. Включаю микрофон 2 участников: «Расскажите, что делает каждая строка». Частая ошибка — забыть отступ; разбираем её доброжелательно.

4. Практика в комнатах или самостоятельно (15 мин).
Задача: дан список баллов [3, 4, 5, 4], посчитать среднее и вывести «есть пятёрка» / «нет пятёрки». Уровни: базовый — только сумма; основной — среднее; звёздочка — сообщение в зависимости от результата. Я мониторю чат и прикрепляю подсказки, не выдавая готовый код сразу.

5. Сборка и рефлексия (8 мин).
Разбор одного решения на экране, 2 комплимента за ясность и 1 точечный совет по именам переменных. Вопрос в чат: «Какую одну строку вы завтра покажете коллеге?» Домашнее: переписать задачу для своего контекста (оценки учеников, заказы, шаги). Запись вебинара и шпаргалка уйдут на почту.""",
            "kk": """Вебинар, 60 минут. Аудитория: ересек бастаушылар, аралас деңгей, онлайн-курс.
Тақырып: айнымалылар, типтер және қарапайым есептердегі for циклі.
Мақсат: сабақ соңында қатысушы тізімді аралап, нәтижені басып шығаратын қысқа скрипт жазады және тізімнің бір айнымалыдан айырмасын түсіндіре алады.
Назарды ұстау: чат, сауалнама, ортақ код редакторы, 3–4 минуттық практика үзілістері.

1. Қосылу және жылыну (7 мин).
Сәлемдесу, чат ережелері («сұрақ — ? префиксімен»). Сауалнама: «Цикл жаздыңыз ба?» Иә / байқадым / жоқ. Вебинардың қорытынды мини-жобасын көрсетемін: сатып алу тізімі және қосынды.

2. Айнымалылар мен типтер (12 мин).
name, price, count-ты тірідей енгіземін. Чатта сұраймын: «"3" + 1 қосқанда не болады?» Жауаптарды жинап, TypeError көрсетемін де, int / str-ды ұқыпты түсіндіремін. Екі қатысушыдан өмірден өз айнымалы мысалын чатқа жазуын өтінемін (сабақ бағасы, тапсырма саны).

3. Тізім және for циклі (18 мин).
prices = [200, 150, 400] енгіземін. Алдымен циклді аудиториямен бірге жазамын, сосын денесін жасырып, ортақ құжатқа 3 минутта толықтыруды өтінемін. 2 қатысушының микрофонын ашамын: «Әр жол не істейтінін айтыңыз». Жиі қате — шегіністі ұмыту; оны жұмсақ талдаймыз.

4. Бөлмелерде немесе өз бетінше практика (15 мин).
Есеп: [3, 4, 5, 4] ұпайлар тізімі берілген, орташасын есептеп, «бестік бар» / «бестік жоқ» деп шығару. Деңгейлер: базалық — тек қосынды; негізгі — орташа; жұлдызша — нәтижеге қарай хабар. Мен чатты бақылап, дайын кодты бірден бермей, кеңес бекітемін.

5. Жиынтық және рефлексия (8 мин).
Бір шешімді экранда талдаймыз, айқындық үшін 2 алғыс және айнымалы атаулары бойынша 1 нақты кеңес. Чатқа сұрақ: «Ертең әріптесіңізге қай бір жолды көрсетесіз?» Үй жұмысы: есепті өз контекстіне қайта жазу (оқушы бағалары, тапсырыстар, қадамдар). Вебинар жазбасы мен жаднама поштаға жіберіледі.""",
            "en": """Webinar, 60 minutes. Audience: adult beginners, mixed level, online course.
Topic: variables, types, and the for-loop through simple tasks.
Aim: by the end, a participant can write a short script that walks a list and prints a result, and can explain how a list differs from a single variable.
Attention: chat, polls, a shared code editor, and 3–4 minute practice pauses.

1. Arrival and warm-up (7 min).
Welcome and chat rules (“questions start with ?”). Poll: “Have you already written a loop?” Yes / tried / not yet. I show the webinar’s mini-project: a shopping list and a total.

2. Variables and types (12 min).
Live input of name, price, count. I ask in chat: “What happens if you add '3' + 1?” I collect answers, then show the TypeError and calmly explain int / str. Two participants type a real-life variable into the chat (a lesson price, a homework count).

3. Lists and for-loops (18 min).
I introduce prices = [200, 150, 400]. We write the loop together first; then I hide the body and give 3 minutes in the shared doc to finish it. I unmute two participants: “Tell us what each line does.” A common slip is forgetting the indent; we unpack it kindly.

4. Practice in rooms or solo (15 min).
Task: given scores [3, 4, 5, 4], compute the average and print “there is a five” / “no five”. Levels: basic — sum only; standard — average; stretch — a message that depends on the result. I watch the chat and pin hints without pasting a finished solution.

5. Wrap-up and reflection (8 min).
We review one solution on screen, give two compliments on clarity and one precise tip on variable names. Chat question: “Which one line will you show a colleague tomorrow?” Homework: rewrite the task for your own context (learner scores, orders, steps). The recording and a cheat-sheet will go out by email.""",
        },
    },
]


def list_samples() -> list[dict]:
    return [dict(item) for item in SAMPLES]


def get_sample(sample_id: str, language: str = "ru") -> dict | None:
    lang = language if language in {"ru", "kk", "en"} else "ru"
    for item in SAMPLES:
        if item["id"] == sample_id:
            return localize_sample(item, lang)
    return None


def localize_sample(item: dict, language: str = "ru") -> dict:
    lang = language if language in {"ru", "kk", "en"} else "ru"
    return {
        "id": item["id"],
        "teaching_context": item["teaching_context"],
        "grade": item["grade"],
        "material_type": item["material_type"],
        "subject": item["subject"][lang],
        "title": item["title"][lang],
        "text": item["text"][lang],
        "titles": dict(item["title"]),
        "subjects": dict(item["subject"]),
    }
