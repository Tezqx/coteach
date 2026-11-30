"""CoTeach rubric v1.1: behavioural descriptors for the six fixed criteria.

One data structure feeds the scoring prompt (English descriptors), the public
/api/rubric endpoint (RU/KK/EN tooltips) and chatgpt_edu/knowledge/CoTeach_rubric.md.

The six criterion ids are unchanged from v1 so old analyses, comparisons,
exports and the leaderboard keep working. Each criterion is anchored to an
observable construct (alignment, lesson flow, cognitive engagement, inclusive
support, interaction & checks for understanding, instruction clarity).
"""
from __future__ import annotations

from typing import Any

RUBRIC_VERSION = "v1.1"
# Fewer scored criteria than this → no overall score for the lesson (profile only).
MIN_SCORED_CRITERIA = 3

SCORE_LEVELS: dict[str, dict[str, str]] = {
    "1": {"en": "Not yet visible", "ru": "Пока не видно", "kk": "Әзірге көрінбейді"},
    "2": {"en": "Emerging, partial", "ru": "Намечается, частично", "kk": "Бастамасы бар, ішінара"},
    "3": {"en": "Consistent", "ru": "Стабильно", "kk": "Тұрақты"},
    "4": {"en": "Strong, students own it", "ru": "Сильный образец, ученики сами", "kk": "Үлгілі, оқушылар өздері"},
}

INSUFFICIENT_LABEL = {
    "ru": "Недостаточно данных",
    "kk": "Дерек жеткіліксіз",
    "en": "Insufficient data",
}

CRITERIA: list[dict[str, Any]] = [
    {
        "id": "objectives",
        "construct": "alignment",
        "label": {
            "en": "Clarity of learning objectives",
            "ru": "Ясность учебных целей",
            "kk": "Оқу мақсаттарының айқындығы",
        },
        "look_for": {
            "en": "A goal stated as what learners will be able to do; success criteria; tasks and the closing check aligned to that goal.",
            "ru": "Цель сформулирована как то, что учащиеся смогут сделать; критерии успеха; задания и финальная проверка ведут к этой цели.",
            "kk": "Мақсат оқушылар не істей алатыны ретінде жазылған; табыс критерийлері; тапсырмалар мен қорытынды тексеру осы мақсатқа бағытталған.",
        },
        "descriptors": {
            "1": {
                "en": "No goal, or only a topic name; tasks are not linked to any stated outcome.",
                "ru": "Цели нет или указана только тема; задания не связаны с ожидаемым результатом.",
                "kk": "Мақсат жоқ немесе тек тақырып аты бар; тапсырмалар күтілетін нәтижемен байланыспайды.",
            },
            "2": {
                "en": "A goal exists but is vague or activity-based (\"get acquainted\", \"develop thinking\"); no checkable success criteria, or tasks only partly serve the goal.",
                "ru": "Цель есть, но размыта или описывает деятельность («познакомить», «развивать мышление»); нет проверяемых критериев успеха или задания лишь частично ведут к цели.",
                "kk": "Мақсат бар, бірақ бұлыңғыр немесе әрекетті сипаттайды («таныстыру», «ойлауды дамыту»); тексерілетін табыс критерийлері жоқ немесе тапсырмалар мақсатқа ішінара ғана сай.",
            },
            "3": {
                "en": "Boundary 2→3: the goal is a checkable learner outcome AND the main task plus at least one check are aligned to it. Success criteria are stated in learner-friendly terms.",
                "ru": "Граница 2→3: цель — проверяемый результат учащегося И основное задание плюс хотя бы одна проверка ведут к ней. Критерии успеха понятны учащимся.",
                "kk": "2→3 шекарасы: мақсат — оқушының тексерілетін нәтижесі ЖӘНЕ негізгі тапсырма мен кемінде бір тексеру соған бағытталған. Табыс критерийлері оқушыға түсінікті.",
            },
            "4": {
                "en": "Goal, success criteria, tasks and the final check form one coherent line, and learners actively use the criteria (self- or peer-check) during the lesson.",
                "ru": "Цель, критерии успеха, задания и итоговая проверка образуют одну линию, и учащиеся сами используют критерии (само- или взаимопроверка) на уроке.",
                "kk": "Мақсат, табыс критерийлері, тапсырмалар мен қорытынды тексеру бір желі құрайды, оқушылар критерийлерді сабақта өздері қолданады (өзін-өзі не өзара тексеру).",
            },
        },
        "observability": {
            "en": "Usually visible in any material type.",
            "ru": "Обычно видно в любом типе материала.",
            "kk": "Әдетте кез келген материалда көрінеді.",
        },
    },
    {
        "id": "structure_pacing",
        "construct": "lesson_flow",
        "label": {
            "en": "Structure, pacing and attention management",
            "ru": "Структура, темп и управление вниманием",
            "kk": "Құрылым, қарқын және назарды басқару",
        },
        "look_for": {
            "en": "Clear stages with a purpose, realistic timing, transitions, and changes of activity that hold attention.",
            "ru": "Понятные этапы с назначением, реалистичный тайминг, переходы и смена деятельности, удерживающая внимание.",
            "kk": "Мақсаты бар айқын кезеңдер, шынайы уақыт бөлу, өтпелер және назарды ұстайтын әрекет ауысуы.",
        },
        "descriptors": {
            "1": {
                "en": "No recognisable stages or timing; the session is one undivided block.",
                "ru": "Этапов и тайминга не видно; занятие — один сплошной блок.",
                "kk": "Кезеңдер мен уақыт көрінбейді; сабақ — бір тұтас блок.",
            },
            "2": {
                "en": "Stages are named, but timing is unrealistic or lopsided (e.g. explanation takes most of the time) or transitions and closure are missing.",
                "ru": "Этапы названы, но тайминг нереалистичен или перекошен (например, объяснение занимает большую часть времени), либо нет переходов и завершения.",
                "kk": "Кезеңдер аталған, бірақ уақыт шынайы емес не біржақты (мысалы, түсіндіру уақыттың көбін алады) немесе өтпелер мен қорытынды жоқ.",
            },
            "3": {
                "en": "Boundary 2→3: every stage has a purpose AND realistic time, with a planned transition into practice and a closing stage. Activity changes at least every ~15–20 minutes.",
                "ru": "Граница 2→3: у каждого этапа есть назначение И реалистичное время, есть запланированный переход к практике и завершающий этап. Деятельность меняется хотя бы каждые ~15–20 минут.",
                "kk": "2→3 шекарасы: әр кезеңнің мақсаты ЖӘНЕ шынайы уақыты бар, практикаға жоспарлы өтпе және қорытынды кезең бар. Әрекет шамамен әр 15–20 минут сайын ауысады.",
            },
            "4": {
                "en": "Pacing is responsive: the plan or recording shows adjusting based on what learners show (a planned \"if… then…\" branch, a shortened or extended stage), with no dead time.",
                "ru": "Темп гибкий: видно, как ход меняется по тому, что показывают учащиеся (запланированная развилка «если… то…», сокращённый или продлённый этап), без пустого времени.",
                "kk": "Қарқын икемді: оқушылардың көрсеткеніне қарай сабақ барысы өзгереді (жоспарланған «егер… онда…» тармағы, қысқартылған не ұзартылған кезең), бос уақыт жоқ.",
            },
        },
        "observability": {
            "en": "A plan shows intended timing only; real pacing needs a transcript or audio. Slides alone rarely show timing.",
            "ru": "План показывает только задуманный тайминг; реальный темп виден по транскрипту или аудио. По одним слайдам тайминг редко виден.",
            "kk": "Жоспар тек көзделген уақытты көрсетеді; нақты қарқын транскрипт не аудиода көрінеді. Тек слайдтардан уақыт сирек көрінеді.",
        },
    },
    {
        "id": "explanation_practice",
        "construct": "cognitive_engagement",
        "label": {
            "en": "Balance of explanation vs student practice / active learning",
            "ru": "Баланс объяснения и самостоятельной практики / активного обучения",
            "kk": "Түсіндіру мен оқушы практикасы / белсенді оқыту теңгерімі",
        },
        "look_for": {
            "en": "How much of the thinking learners do themselves: practice time, tasks that require reasoning, application or explanation, not only copying.",
            "ru": "Какую часть мыслительной работы делают сами учащиеся: время на практику, задания на рассуждение, применение и объяснение, а не только переписывание.",
            "kk": "Ойлау жұмысының қаншасын оқушылар өздері жасайды: практика уақыты, пайымдау, қолдану және түсіндіру тапсырмалары, тек көшіру емес.",
        },
        "descriptors": {
            "1": {
                "en": "Almost entirely teacher explanation; learners listen or copy.",
                "ru": "Почти всё время объясняет преподаватель; учащиеся слушают или переписывают.",
                "kk": "Уақыттың көбін оқытушы түсіндіреді; оқушылар тыңдайды не көшіреді.",
            },
            "2": {
                "en": "Practice exists but is short or reproductive (repeat the model, fill in the blank); explanation dominates.",
                "ru": "Практика есть, но короткая или репродуктивная (повторить по образцу, заполнить пропуск); объяснение доминирует.",
                "kk": "Практика бар, бірақ қысқа не репродуктивті (үлгі бойынша қайталау, бос орынды толтыру); түсіндіру басым.",
            },
            "3": {
                "en": "Boundary 2→3: learners spend a substantial, protected block on practice AND at least one task asks them to apply, reason or explain, not only reproduce.",
                "ru": "Граница 2→3: у учащихся есть существенный, защищённый блок практики И хотя бы одно задание требует применить, рассуждать или объяснить, а не только воспроизвести.",
                "kk": "2→3 шекарасы: оқушыларда практикаға арналған едәуір, қорғалған блок бар ЖӘНЕ кемінде бір тапсырма тек қайталауды емес, қолдануды, пайымдауды не түсіндіруді талап етеді.",
            },
            "4": {
                "en": "Learners carry most of the thinking: they derive, justify, compare methods or explain to each other; the teacher's input is short and targeted. Not \"more technology\" or \"more group work\" by itself.",
                "ru": "Основную мыслительную работу делают учащиеся: выводят, обосновывают, сравнивают способы или объясняют друг другу; вклад преподавателя короткий и точечный. Само по себе «больше технологий» или «больше групповой работы» — не 4.",
                "kk": "Негізгі ойлау жұмысын оқушылар атқарады: қорытып шығарады, дәлелдейді, тәсілдерді салыстырады не бір-біріне түсіндіреді; оқытушы үлесі қысқа әрі нақты. «Технология көбірек» не «топтық жұмыс көбірек» өзі ғана 4 емес.",
            },
        },
        "observability": {
            "en": "Visible in plans (planned tasks) and transcripts (actual talk). Slides may show tasks but not how long learners worked.",
            "ru": "Видно в планах (задуманные задания) и транскриптах (реальная речь). Слайды могут показать задания, но не сколько учащиеся работали.",
            "kk": "Жоспарда (көзделген тапсырмалар) және транскриптте (нақты сөйлеу) көрінеді. Слайдтар тапсырмаларды көрсетуі мүмкін, бірақ оқушылардың қанша жұмыс істегенін көрсетпейді.",
        },
    },
    {
        "id": "differentiation",
        "construct": "inclusive_support",
        "label": {
            "en": "Differentiation / support for different levels",
            "ru": "Дифференциация / поддержка разных уровней",
            "kk": "Деңгейлеп оқыту / әртүрлі деңгейдегі қолдау",
        },
        "look_for": {
            "en": "Concrete support for learners who struggle (scaffolds, examples, word banks) and stretch for those who are ready, with time to use them.",
            "ru": "Конкретная поддержка для тех, кому трудно (опоры, образцы, словари), и усложнение для готовых, со временем на их использование.",
            "kk": "Қиналатындарға нақты қолдау (тірек, үлгі, сөздік) және дайындарға күрделендіру, оларды қолдануға уақыт бар.",
        },
        "descriptors": {
            "1": {
                "en": "The same task and support for everyone; no sign of different needs being considered.",
                "ru": "Одно и то же задание и поддержка для всех; разные потребности не учитываются.",
                "kk": "Барлығына бірдей тапсырма мен қолдау; әртүрлі қажеттіліктер ескерілмейді.",
            },
            "2": {
                "en": "Levels or support are mentioned (\"help weaker students\") but not made concrete: no specific scaffold, extension or time for it.",
                "ru": "Уровни или поддержка упомянуты («помочь слабым»), но не конкретизированы: нет определённой опоры, усложнения или времени на них.",
                "kk": "Деңгейлер не қолдау аталған («әлсіздерге көмектесу»), бірақ нақтыланбаған: белгілі тірек, күрделендіру не оған уақыт жоқ.",
            },
            "3": {
                "en": "Boundary 2→3: at least one concrete scaffold AND one concrete stretch exist for the main task, with time to use them.",
                "ru": "Граница 2→3: для основного задания есть хотя бы одна конкретная опора И одно конкретное усложнение, и на них выделено время.",
                "kk": "2→3 шекарасы: негізгі тапсырмаға кемінде бір нақты тірек ЖӘНЕ бір нақты күрделендіру бар, оларға уақыт бөлінген.",
            },
            "4": {
                "en": "Support is chosen from evidence of learning (a check decides who gets which path), learners can choose or move between levels, and support fades as they succeed.",
                "ru": "Поддержка выбирается по данным о понимании (проверка решает, кто какой путь получает), учащиеся могут выбирать или менять уровень, опоры постепенно убираются.",
                "kk": "Қолдау түсіну туралы деректерге қарай таңдалады (тексеру кімге қай жол екенін шешеді), оқушылар деңгейді таңдай не ауыстыра алады, тіректер біртіндеп алынады.",
            },
        },
        "observability": {
            "en": "Visible in plans and task sheets. In a short transcript excerpt it may be invisible.",
            "ru": "Видно в планах и раздаточных заданиях. В коротком фрагменте транскрипта может быть не видно.",
            "kk": "Жоспар мен тапсырма парақтарында көрінеді. Транскрипттің қысқа үзіндісінде көрінбеуі мүмкін.",
        },
    },
    {
        "id": "engagement",
        "construct": "interaction_and_checks_for_understanding",
        "label": {
            "en": "Engagement techniques",
            "ru": "Приёмы вовлечения учащихся",
            "kk": "Тартқыштық тәсілдері",
        },
        "look_for": {
            "en": "Whole-group participation (not only volunteers), open questions, checks for understanding during the lesson and use of what they show.",
            "ru": "Участие всей группы (не только желающих), открытые вопросы, проверка понимания по ходу урока и использование её результатов.",
            "kk": "Бүкіл топтың қатысуы (тек ниеттілер емес), ашық сұрақтар, сабақ барысында түсінуді тексеру және оның нәтижесін пайдалану.",
        },
        "descriptors": {
            "1": {
                "en": "Learners are mostly passive; there are no questions or only rhetorical ones.",
                "ru": "Учащиеся в основном пассивны; вопросов нет или они риторические.",
                "kk": "Оқушылар негізінен енжар; сұрақ жоқ не риторикалық қана.",
            },
            "2": {
                "en": "Questions or pair work exist, but only volunteers or a few learners respond, and understanding is checked by \"any questions?\" or a show of hands.",
                "ru": "Вопросы или работа в парах есть, но отвечают только желающие или несколько учащихся, а понимание проверяется фразой «вопросы есть?» или поднятием рук.",
                "kk": "Сұрақ не жұптық жұмыс бар, бірақ тек ниеттілер не бірнеше оқушы жауап береді, түсіну «сұрақ бар ма?» не қол көтеру арқылы тексеріледі.",
            },
            "3": {
                "en": "Boundary 2→3: a whole-group response technique (think-pair-share, mini-boards, poll, cold call, chat for everyone) AND at least one check for understanding during the lesson, not only at the end.",
                "ru": "Граница 2→3: есть приём ответа всей группы (думай-пара-делись, мини-доски, опрос, вызов без поднятой руки, чат для всех) И хотя бы одна проверка понимания по ходу урока, а не только в конце.",
                "kk": "2→3 шекарасы: бүкіл топ жауап беретін тәсіл бар (ойлан-жұптас-бөліс, шағын тақта, сауалнама, қол көтермей шақыру, барлығына чат) ЖӘНЕ сабақ барысында кемінде бір түсінуді тексеру, тек соңында емес.",
            },
            "4": {
                "en": "Results of checks visibly change what happens next (re-teach, regroup, skip ahead); learners question and give feedback to each other.",
                "ru": "Результаты проверок заметно меняют дальнейший ход (повторное объяснение, перегруппировка, переход дальше); учащиеся задают вопросы и дают обратную связь друг другу.",
                "kk": "Тексеру нәтижелері келесі қадамды айқын өзгертеді (қайта түсіндіру, қайта топтастыру, алға өту); оқушылар бір-біріне сұрақ қойып, кері байланыс береді.",
            },
        },
        "observability": {
            "en": "Oral checks, who answered and how the teacher reacted are only visible in a transcript or audio; slides and plans show only the intention.",
            "ru": "Устные проверки, кто отвечал и как реагировал преподаватель, видны только в транскрипте или аудио; слайды и планы показывают лишь замысел.",
            "kk": "Ауызша тексеру, кім жауап бергені және оқытушының реакциясы тек транскрипт не аудиода көрінеді; слайд пен жоспар тек ниетті көрсетеді.",
        },
    },
    {
        "id": "language_clarity",
        "construct": "instruction_clarity",
        "label": {
            "en": "Language and instruction clarity",
            "ru": "Ясность языка и инструкций",
            "kk": "Тіл мен нұсқаулардың айқындығы",
        },
        "look_for": {
            "en": "Clear explanations and task instructions, key terms introduced and used consistently, language fitted to this group's needs.",
            "ru": "Понятные объяснения и инструкции к заданиям, ключевые термины введены и используются последовательно, язык соответствует потребностям этой группы.",
            "kk": "Түсінікті түсіндіру мен тапсырма нұсқаулары, негізгі терминдер енгізіліп, бірізді қолданылады, тіл осы топтың қажеттілігіне сай.",
        },
        "descriptors": {
            "1": {
                "en": "Explanations or instructions are confusing or contradictory; learners could not tell what to do.",
                "ru": "Объяснения или инструкции путаные или противоречивые; учащимся непонятно, что делать.",
                "kk": "Түсіндіру не нұсқаулар шатасқан не қайшылықты; оқушыларға не істеу керегі түсініксіз.",
            },
            "2": {
                "en": "Mostly understandable, but key instructions are vague, overloaded or terms are used without being introduced.",
                "ru": "В целом понятно, но ключевые инструкции размыты или перегружены, либо термины используются без введения.",
                "kk": "Жалпы түсінікті, бірақ негізгі нұсқаулар бұлыңғыр не шамадан тыс, не терминдер енгізілмей қолданылады.",
            },
            "3": {
                "en": "Boundary 2→3: task instructions are short and actionable (what to do, how, how long) AND key terms are introduced and used consistently for this group.",
                "ru": "Граница 2→3: инструкции к заданиям короткие и выполнимые (что делать, как, сколько времени) И ключевые термины введены и используются последовательно для этой группы.",
                "kk": "2→3 шекарасы: тапсырма нұсқаулары қысқа әрі орындалатын (не істеу, қалай, қанша уақыт) ЖӘНЕ негізгі терминдер осы топқа енгізіліп, бірізді қолданылады.",
            },
            "4": {
                "en": "Language is deliberately adapted: instructions are checked for understanding, language supports (glossary, sentence starters, examples) fit the learners' needs, and learners use the terms themselves.",
                "ru": "Язык сознательно адаптирован: понимание инструкций проверяется, языковые опоры (глоссарий, речевые шаблоны, примеры) соответствуют потребностям учащихся, и учащиеся сами используют термины.",
                "kk": "Тіл саналы түрде бейімделген: нұсқаулардың түсінілуі тексеріледі, тілдік тіректер (глоссарий, сөйлем үлгілері, мысалдар) оқушы қажеттілігіне сай, оқушылар терминдерді өздері қолданады.",
            },
        },
        "observability": {
            "en": "Judge clarity and fit for THIS group's language needs. A one-language lesson, accent or code-switching between Kazakh and Russian are NOT penalties. Speech-recognition (ASR) errors in a transcript are not teacher errors.",
            "ru": "Оценивается ясность и соответствие языковым потребностям ЭТОЙ группы. Урок на одном языке, акцент или переключение между казахским и русским — НЕ минус. Ошибки распознавания речи в транскрипте — не ошибки преподавателя.",
            "kk": "ОСЫ топтың тілдік қажеттілігіне айқындығы мен сәйкестігі бағаланады. Бір тілдегі сабақ, акцент не қазақ пен орыс тілі арасында ауысу — минус ЕМЕС. Транскрипттегі сөйлеуді тану қателері — оқытушы қатесі емес.",
        },
    },
]

CRITERIA_BY_ID = {item["id"]: item for item in CRITERIA}


def prompt_rubric_block() -> str:
    """English rubric text for the scoring prompt (descriptors + observability)."""
    lines: list[str] = []
    for item in CRITERIA:
        lines.append(f"### {item['id']} — {item['label']['en']} (construct: {item['construct']})")
        lines.append(f"Look for: {item['look_for']['en']}")
        for level in ("1", "2", "3", "4"):
            lines.append(f"  {level}: {item['descriptors'][level]['en']}")
        lines.append(f"Observability: {item['observability']['en']}")
        lines.append("")
    return "\n".join(lines).strip()


def public_rubric() -> dict[str, Any]:
    """Payload for /api/rubric (UI tooltips)."""
    return {
        "version": RUBRIC_VERSION,
        "min_scored_criteria": MIN_SCORED_CRITERIA,
        "levels": SCORE_LEVELS,
        "insufficient_label": INSUFFICIENT_LABEL,
        "criteria": [
            {
                "id": item["id"],
                "construct": item["construct"],
                "en": item["label"]["en"],
                "ru": item["label"]["ru"],
                "kk": item["label"]["kk"],
                "look_for": item["look_for"],
                "descriptors": item["descriptors"],
                "observability": item["observability"],
            }
            for item in CRITERIA
        ],
    }


def markdown_ru() -> str:
    """Russian knowledge file for the ChatGPT Edu package."""
    out = [
        f"# CoTeach — рубрика разбора урока ({RUBRIC_VERSION}, 6 критериев, 1–4)",
        "",
        "Рубрика та же, что в веб-версии CoTeach (`app/rubric.py`). Это инструмент коучинга, а не официальная оценка.",
        "",
        "**Шкала:** 1 — пока не видно · 2 — намечается, частично · 3 — стабильно · 4 — сильный образец, учащиеся делают сами.",
        "Каждый балл подтверждается короткой цитатой или точным пересказом из материала.",
        "",
        "**Недостаточно данных.** Если критерий нельзя честно увидеть в этом типе материала (например, устные проверки понимания по одним слайдам), "
        "ставится «недостаточно данных» с причиной, а не 1. Такой критерий не входит в среднее. "
        f"Если оценено меньше {MIN_SCORED_CRITERIA} критериев, общий балл урока не выставляется.",
        "",
        "**Порядок оценивания:** выписать свидетельства → проверить, наблюдаем ли критерий в этом материале → сопоставить с дескриптором → "
        "поискать контрпримеры → поставить балл или «недостаточно данных». Свидетельства не придумываются. "
        "4 — это не «больше технологий» и не «больше групповой работы», а то, что учащиеся сами несут мыслительную работу.",
        "",
        "| id | Русский | Қазақша | English |",
        "|---|---|---|---|",
    ]
    for item in CRITERIA:
        out.append(f"| {item['id']} | {item['label']['ru']} | {item['label']['kk']} | {item['label']['en']} |")
    out += ["", "## Дескрипторы", ""]
    for n, item in enumerate(CRITERIA, 1):
        out.append(f"### {n}. {item['id']} — {item['label']['ru']}")
        out.append(f"Что ищем: {item['look_for']['ru']}")
        for level in ("1", "2", "3", "4"):
            out.append(f"- **{level}:** {item['descriptors'][level]['ru']}")
        out.append(f"- *Наблюдаемость:* {item['observability']['ru']}")
        out.append("")
    out += [
        "## Формат результата",
        "Границы анализа (что видно / не видно в материале) → краткий итог → рубрика (балл или «недостаточно данных» + свидетельство) "
        "→ сильные стороны → зоны роста (до 3) → один главный фокус → микродействие (когда → что говорит/делает преподаватель → что делают учащиеся) "
        "→ фраза или задание для репетиции → как проверить эффект → что принести в следующий раз → план на 2 недели.",
        "",
        "Прошлые баллы не используются при выставлении новых; прогресс считается отдельно по сохранённой истории.",
        "",
    ]
    return "\n".join(out)
