/* Audio goes to the provider only on submit. Source recordings are never stored. */
const AUDIO_COPY = {
  ru: ["Аудиоурок", "Загрузите аудиозапись урока", "MP3, WAV, M4A, OGG, FLAC · до 14 МБ и 60 минут", "ИИ определяет роли и время приблизительно. Тишина сама по себе не означает самостоятельную работу.", "У меня есть право передать запись AI-провайдеру. Я понимаю, что транскрипт и метрики сохранятся в истории моего аккаунта CoTeach.", "Слушаем запись, распознаём речь и готовим метрики… Это может занять несколько минут.", "Аудиоаналитика урока", "Оценка ИИ", "Длительность записи", "Учитель", "Ученики", "Не определено / пересечение голосов", "Распределение распознанной речи", "Доли рассчитаны от распознанной речи, а не всей записи. Паузы и нераспознанные интервалы — отдельно.", "Открытые вопросы", "Закрытые вопросы", "Самостоятельная работа", "Не определено", "Паузы / нет распознанной речи", "Речь на временной шкале", "Транскрипт с отметками времени", "Скачать текст", "Вопросы учителя", "Признаки самостоятельной работы", "В распознанной речи вопросы учителя не найдены.", "Ограничения распознавания", "Роли, вопросы и временные метки определены ИИ и могут содержать ошибки. Это наблюдения по записи, а не точная оценка всего урока. Исходное аудио не сохраняется; транскрипт и метрики доступны в истории."],
  en: ["Audio lesson", "Upload a lesson recording", "MP3, WAV, M4A, OGG, FLAC · up to 14 MB and 60 minutes", "AI estimates roles and timestamps. Silence alone is not evidence of independent work.", "I have permission to send this recording to the AI provider. I understand that the transcript and metrics will be saved in my private CoTeach account history.", "Listening, transcribing and preparing metrics… This may take several minutes.", "Lesson audio insights", "AI estimate", "Recording duration", "Teacher", "Students", "Unknown / overlapping voices", "Recognized speech balance", "Shares are based on recognized speech, not the entire recording. Pauses and unrecognized intervals are separate.", "Open questions", "Closed questions", "Independent work", "Not determined", "Pauses / no recognized speech", "Speech timeline", "Timestamped transcript", "Download text", "Teacher questions", "Independent work evidence", "No teacher questions identified in recognized speech.", "Recognition limitations", "AI estimates roles, questions and timestamps and can make mistakes. These observations describe this recording, not the whole lesson. Source audio is not saved; the transcript and metrics are saved in history."],
  kk: ["Аудиосабақ", "Сабақтың аудиожазбасын жүктеңіз", "MP3, WAV, M4A, OGG, FLAC · 14 МБ және 60 минутқа дейін", "Рөлдер мен уақытты ЖИ шамамен анықтайды. Тыныштық өздігінен жұмыстың дәлелі емес.", "Жазбаны ЖИ провайдеріне жіберуге құқығым бар. Транскрипт пен метрикалар CoTeach аккаунтымның жеке тарихында сақталатынын түсінемін.", "Жазба тыңдалып, мәтін мен метрикалар дайындалуда… Бірнеше минут кетуі мүмкін.", "Сабақтың аудиоталдауы", "ЖИ болжамы", "Жазба ұзақтығы", "Мұғалім", "Оқушылар", "Анықталмаған / қабаттасқан дауыстар", "Танылған сөйлеу арақатынасы", "Үлестер бүкіл жазбаға емес, танылған сөйлеу уақытына негізделген. Үзілістер мен танылмаған аралықтар бөлек көрсетілген.", "Ашық сұрақтар", "Жабық сұрақтар", "Өзіндік жұмыс", "Анықталмады", "Үзілістер / танылған сөйлеу жоқ", "Сөйлеудің уақыт шкаласы", "Уақыт белгілері бар транскрипт", "Мәтінді жүктеу", "Мұғалім сұрақтары", "Өзіндік жұмыс дәлелдері", "Танылған сөйлеуде мұғалім сұрақтары табылмады.", "Тану шектеулері", "Рөлдерді, сұрақтарды және уақытты ЖИ анықтайды, қателер болуы мүмкін. Бұл бүкіл сабақтың нақты бағасы емес, осы жазба бойынша бақылау. Аудио сақталмайды; транскрипт пен метрикалар тарихта сақталады."]
};
const AUDIO_KEYS = ["audioTab", "uploadTitle", "formats", "explainer", "consent", "analyzing", "title", "estimated", "duration", "teacher", "student", "unknown", "speech", "speechNote", "open", "closed", "independent", "notDetermined", "unclassified", "timeline", "transcript", "download", "questions", "evidence", "noneQuestions", "limitations", "notice"];
const AUDIO_ERRORS = {
  ru: { audio_format: "Выберите MP3, WAV, M4A, OGG или FLAC. Видео пока не поддерживается.", audio_size: "Нужна непустая запись до 14 МБ. Для длинного урока используйте сжатый MP3.", audio_invalid: "Не удалось прочитать аудио. Попробуйте другой файл или экспорт в MP3/WAV.", audio_duration: "Максимальная длительность — 60 минут. Выберите фрагмент урока.", audio_consent: "Подтвердите право на передачу записи для анализа.", audio_fields: "Укажите имя, предмет и аудиторию / уровень.", audio_key_required: "Для аудиоразбора нужен API-ключ на сервере. В демо-режиме метрики не выдумываются.", audio_no_speech: "Речь не распознана. Проверьте громкость и качество записи.", audio_provider_error: "Аудиоразбор не завершён. Попробуйте более короткую запись. При повторной ошибке проверьте квоту API и поддержку аудио моделью на сервере." },
  en: { audio_format: "Choose MP3, WAV, M4A, OGG or FLAC audio. Video is not supported yet.", audio_size: "Choose a non-empty recording up to 14 MB. Use compressed MP3 for longer lessons.", audio_invalid: "Could not read this audio. Try another recording or export to MP3/WAV.", audio_duration: "Maximum duration is 60 minutes. Choose an excerpt.", audio_consent: "Confirm permission to send this recording for analysis.", audio_fields: "Enter teacher name, subject and audience / level.", audio_key_required: "Audio analysis needs a server API key. Demo mode does not invent metrics.", audio_no_speech: "No intelligible speech detected. Check recording volume and quality.", audio_provider_error: "Audio analysis failed. Try a shorter recording. If this persists, check API quota and the server model’s audio support." },
  kk: { audio_format: "MP3, WAV, M4A, OGG немесе FLAC аудиосын таңдаңыз. Бейне әзірге қолдау таппайды.", audio_size: "Бос емес, 14 МБ-тан аспайтын жазбаны таңдаңыз. Ұзақ сабаққа сығылған MP3 қолданыңыз.", audio_invalid: "Аудионы оқу мүмкін болмады. Басқа жазбаны немесе MP3/WAV қолданыңыз.", audio_duration: "Ең ұзақ уақыт — 60 минут. Сабақ үзіндісін таңдаңыз.", audio_consent: "Жазбаны талдауға жіберу құқығыңызды растаңыз.", audio_fields: "Атыңызды, пәнді және аудитория / деңгейді енгізіңіз.", audio_key_required: "Аудиоталдауға серверде API кілті қажет. Демо режимде метрикалар ойдан шығарылмайды.", audio_no_speech: "Сөйлеу танылмады. Жазба дыбысы мен сапасын тексеріңіз.", audio_provider_error: "Аудиоталдау аяқталмады. Қысқалау жазбаны қолданыңыз. Қате қайталанса, API квотасын және сервер моделінің аудио қолдауын тексеріңіз." }
};
let audioObjectUrl = null;
function at() { return Object.fromEntries(AUDIO_KEYS.map((key,n) => [key, (AUDIO_COPY[state.lang] || AUDIO_COPY.ru)[n]])); }
function audioError(key) { const errors = AUDIO_ERRORS[state.lang] || AUDIO_ERRORS.ru; return errors[key] || errors.audio_provider_error; }
function applyAudioLanguage() { document.querySelectorAll("[data-ai18n]").forEach(el => el.textContent = at()[el.dataset.ai18n] || ""); }
function audioTime(seconds) {
  if (seconds == null) return at().notDetermined;
  const n = Math.round(seconds); return `${Math.floor(n / 60)}:${String(n % 60).padStart(2, "0")}`;
}
function clearAudio() {
  if (audioObjectUrl) URL.revokeObjectURL(audioObjectUrl);
  audioObjectUrl = null; $("audio-file").value = "";
  $("audio-player").removeAttribute("src"); $("audio-player").load();
  $("audio-preview").classList.add("hidden"); $("audio-consent").checked = false;
}
function initAudio() {
  $("mode-audio").onclick = () => setMaterialMode("audio");
  $("audio-remove").onclick = clearAudio;
  $("audio-file").onchange = () => {
    const file = $("audio-file").files[0];
    const error = !file ? "" : !/\.(mp3|wav|m4a|ogg|flac)$/i.test(file.name) ? "audio_format" : !file.size || file.size > 14 * 1024 * 1024 ? "audio_size" : "";
    if (audioObjectUrl) URL.revokeObjectURL(audioObjectUrl);
    audioObjectUrl = null; $("audio-consent").checked = false; $("audio-player").removeAttribute("src");
    $("audio-preview").classList.toggle("hidden", !file || Boolean(error));
    if (error) $("audio-file").value = "";
    else if (file) { audioObjectUrl = URL.createObjectURL(file); $("audio-player").src = audioObjectUrl; $("audio-filename").textContent = `${file.name} · ${(file.size / 1024 / 1024).toFixed(1)} MB`; }
    showError($("form-error"), error ? audioError(error) : "");
  };
}
async function analyzeAudio() {
  const file = $("audio-file").files[0];
  const error = !file ? "audio_format" : !$("audio-consent").checked ? "audio_consent" : "";
  showError($("form-error"), error ? audioError(error) : ""); if (error) return;
  setView("analyze"); $("feedback").classList.add("hidden");
  setStatus(at().analyzing); setBusyButton($("submit-btn"), at().analyzing);
  const form = new FormData(); form.append("file", file); form.append("audio_consent", "true"); form.append("language", state.lang);
  for (const [key, id] of [["teacher_name", "teacher-name"], ["subject", "subject"], ["grade", "grade"], ["teaching_context", "teaching-context"]]) form.append(key, ($(id)?.value || "").trim());
  try {
    const res = await fetch("/api/analyze-audio", { method: "POST", body: form });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(audioError(data.detail));
    state.lastResult = data; setView("analyze"); renderFeedback(data);
    $("feedback").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (err) { showError($("form-error"), err.message || audioError("audio_provider_error")); }
  finally { setStatus(""); setBusyButton($("submit-btn"), null); $("submit-btn").textContent = t().submit; }
}
function renderAudioAnalysis(result) {
  const audio = result.feedback?.audio_analysis; if (!audio?.metrics) return;
  const i = at(), m = audio.metrics;
  const share = role => m.talk_percent[role] == null ? "—" : `${m.talk_percent[role]}%`;
  const roles = { teacher: i.teacher, student: i.student, unknown: i.unknown };
  const questions = audio.segments.filter(s => s.role === "teacher" && s.question !== "none");
  const section = document.createElement("section"); section.className = "card audio-insights";
  section.innerHTML = `
    <div class="section-heading"><h2><i data-lucide="audio-lines"></i> ${esc(i.title)}</h2><span class="pill">${esc(i.estimated)}</span></div>
    <p class="meta">${esc(i.duration)}: ${audioTime(m.duration_seconds)}</p><h3>${esc(i.speech)}</h3>
    <div class="talk-balance">${Object.keys(roles).map(role => `<div><strong>${share(role)}</strong><span>${esc(roles[role])}</span><small>${audioTime(m.talk_seconds[role])}</small></div>`).join("")}</div>
    <div class="talk-bar" role="img" aria-label="${esc(Object.keys(roles).map(role => `${roles[role]}: ${share(role)}`).join(', '))}">${Object.keys(roles).map(role => `<span class="talk-${role}" style="width:${Number(m.talk_percent[role]) || 0}%"></span>`).join("")}</div>
    <p class="audio-explainer">${esc(i.speechNote)} ${esc(i.unclassified)}: ${audioTime(m.unclassified_seconds)}.</p>
    <div class="audio-kpis">${[[m.open_questions, i.open], [m.closed_questions, i.closed], [audioTime(m.independent_work_seconds), i.independent]].map(([value,label]) => `<div><strong>${esc(value)}</strong><span>${esc(label)}</span></div>`).join("")}</div>
    <h3>${esc(i.timeline)}</h3><div class="speech-timeline" role="img" aria-label="${esc(i.timeline)}">${m.timeline.map(s => `<span class="talk-${esc(s.role)}" title="${esc(roles[s.role])} ${audioTime(s.start)}–${audioTime(s.end)}" style="left:${100*s.start/m.duration_seconds}%;width:${100*(s.end-s.start)/m.duration_seconds}%"></span>`).join("")}</div><div class="timeline-labels"><span>0:00</span><span>${audioTime(m.duration_seconds)}</span></div>
    <h3>${esc(i.questions)}</h3>${questions.length ? `<ul class="audio-questions">${questions.map(s => `<li><time>${audioTime(s.start)}</time><span>${esc(s.text)}</span><small>${esc(s.question === "open" ? i.open : i.closed)}</small></li>`).join("")}</ul>` : `<p class="muted">${esc(i.noneQuestions)}</p>`}
    ${audio.independent_work.length ? `<details><summary>${esc(i.evidence)}</summary>${audio.independent_work.map(s => `<p>${audioTime(s.start)}–${audioTime(s.end)} · ${esc(s.evidence)}</p>`).join("")}</details>` : ""}
    <details class="audio-transcript"><summary>${esc(i.transcript)} · ${audio.segments.length}</summary><button type="button" class="text-button" id="download-transcript"><i data-lucide="download"></i>${esc(i.download)}</button>${audio.segments.map(s => `<div class="transcript-row"><time>${audioTime(s.start)}–${audioTime(s.end)}</time><strong>${esc(roles[s.role])}</strong><p>${esc(s.text)}</p></div>`).join("")}</details>
    ${audio.limitations?.length ? `<details><summary>${esc(i.limitations)}</summary><ul>${audio.limitations.map(s => `<li>${esc(s)}</li>`).join("")}</ul></details>` : ""}<p class="audio-explainer">${esc(i.notice)}</p>`;
  $("feedback").prepend(section);
  $("download-transcript").onclick = () => {
    const text = audio.segments.map(s => `[${audioTime(s.start)}–${audioTime(s.end)}] ${roles[s.role]}: ${s.text}`).join("\n");
    const url = URL.createObjectURL(new Blob([text], { type: "text/plain;charset=utf-8" }));
    const link = document.createElement("a"); link.href = url; link.download = `coteach-transcript-${result.id}.txt`; link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
}
