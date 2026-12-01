/* Email verification banner, "forgot password" link copy and the profile badge. */
Object.assign(ACCOUNT_COPY.ru, { forgotPassword: "Забыли пароль?", verifyTitle: "Подтвердите почту", verifyText: "Мы отправили ссылку на {email}. Это поможет восстановить доступ, если вы забудете пароль.", verifyResend: "Отправить ещё раз", verifySent: "Письмо отправлено. Проверьте почту и папку «Спам».", verifyWait: "Отправить ещё раз можно через {s} с.", verifyLimit: "Слишком много писем за час. Попробуйте позже.", verifyFailed: "Не удалось отправить письмо. Попробуйте позже.", verifiedBadge: "Почта подтверждена", unverifiedBadge: "Почта не подтверждена" });
Object.assign(ACCOUNT_COPY.kk, { forgotPassword: "Құпиясөзді ұмыттыңыз ба?", verifyTitle: "Поштаңызды растаңыз", verifyText: "Сілтемені {email} мекенжайына жібердік. Құпиясөзді ұмытсаңыз, бұл қолжетімділікті қалпына келтіруге көмектеседі.", verifyResend: "Қайта жіберу", verifySent: "Хат жіберілді. Поштаңызды және «Спам» қалтасын тексеріңіз.", verifyWait: "Қайта жіберу {s} секундтан кейін мүмкін.", verifyLimit: "Бір сағатта тым көп хат жіберілді. Кейінірек көріңіз.", verifyFailed: "Хат жіберілмеді. Кейінірек көріңіз.", verifiedBadge: "Пошта расталған", unverifiedBadge: "Пошта расталмаған" });
Object.assign(ACCOUNT_COPY.en, { forgotPassword: "Forgot password?", verifyTitle: "Confirm your email", verifyText: "We sent a link to {email}. It helps you get back in if you ever forget your password.", verifyResend: "Send again", verifySent: "Email sent. Check your inbox and spam folder.", verifyWait: "You can send again in {s} s.", verifyLimit: "Too many emails this hour. Please try later.", verifyFailed: "Could not send the email. Please try later.", verifiedBadge: "Email confirmed", unverifiedBadge: "Email not confirmed" });

const verifyState = { status: "", until: 0, timer: null };
function verifyPending() {
  const user = accountState.user;
  return !!(user && user.mail_enabled && user.email_verified === false);
}
function updateVerifyBanner() {
  const banner = document.getElementById("verify-banner");
  if (!banner) return;
  if (!verifyPending()) { banner.classList.add("hidden"); banner.innerHTML = ""; return; }
  const i = ac();
  const wait = Math.max(0, Math.ceil((verifyState.until - Date.now()) / 1000));
  let status = "";
  if (verifyState.status === "limit") status = i.verifyLimit;
  else if (verifyState.status === "failed") status = i.verifyFailed;
  else if (wait > 0) status = verifyState.status === "sent" ? `${i.verifySent} ${i.verifyWait.replace("{s}", wait)}` : i.verifyWait.replace("{s}", wait);
  banner.innerHTML = `<span class="verify-banner-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg></span>
    <div class="verify-banner-text"><strong>${esc(i.verifyTitle)}</strong><span>${esc(i.verifyText.replace("{email}", accountState.user.email || ""))}</span>${status ? `<small>${esc(status)}</small>` : ""}</div>
    <button type="button" class="btn verify-banner-btn" id="verify-resend" ${wait > 0 || verifyState.status === "limit" ? "disabled" : ""}>${esc(i.verifyResend)}</button>`;
  banner.classList.remove("hidden");
  document.getElementById("verify-resend").onclick = resendVerification;
}
function tickVerify() {
  clearInterval(verifyState.timer);
  verifyState.timer = setInterval(() => {
    if (Date.now() >= verifyState.until) { clearInterval(verifyState.timer); if (verifyState.status !== "limit") verifyState.status = ""; }
    updateVerifyBanner();
  }, 1000);
}
async function resendVerification() {
  const btn = document.getElementById("verify-resend");
  if (btn) btn.disabled = true;
  try {
    const res = await fetch("/api/auth/verify/resend", { method: "POST" });
    const data = await res.json().catch(() => ({}));
    if (res.ok && data.already_verified) { accountState.user.email_verified = true; updateVerifyBanner(); return; }
    const retry = Number(res.headers.get("Retry-After") || data.retry_after || 60);
    if (res.status === 429) verifyState.status = retry > 120 ? "limit" : "wait";
    else verifyState.status = res.ok ? "sent" : "failed";
    verifyState.until = Date.now() + (res.ok || res.status === 429 ? retry : 0) * 1000;
  } catch { verifyState.status = "failed"; verifyState.until = 0; }
  updateVerifyBanner();
  if (verifyState.until > Date.now()) tickVerify();
}
function verifiedBadgeHtml() {
  const user = accountState.user;
  if (!user || !user.mail_enabled) return "";
  const i = ac();
  return user.email_verified
    ? `<small class="email-badge is-verified">✓ ${esc(i.verifiedBadge)}</small>`
    : `<small class="email-badge">${esc(i.unverifiedBadge)}</small>`;
}
