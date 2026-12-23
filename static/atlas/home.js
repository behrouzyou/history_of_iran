(() => {
  const find = selector => document.querySelector('.vista ' + selector);
  const bot = find('.bot');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  function look(horizontal, vertical) {
    bot.style.setProperty('--yaw', horizontal * 24 + 'deg');
    bot.style.setProperty('--pitch', vertical * -20 + 'deg');
    bot.style.setProperty('--dx', horizontal * 6 + 'px');
    bot.style.setProperty('--dy', vertical * 5 + 'px');
  }
  window.addEventListener('pointermove', event => {
    if (reduced.matches || event.pointerType === 'touch') return;
    const box = bot.getBoundingClientRect();
    const horizontal = event.clientX - box.left - box.width / 2;
    const vertical = event.clientY - box.top - box.height / 2;
    const distance = Math.max(80, Math.hypot(horizontal, vertical));
    look(horizontal / distance, vertical / distance);
  });
  document.documentElement.addEventListener('pointerleave', () => look(0, 0));
  reduced.addEventListener('change', () => look(0, 0));

  const favorite = find('.favorite');
  const key = 'atlas:persepolis';
  try {
    favorite.setAttribute('aria-pressed', localStorage.getItem(key) === 'true');
  } catch {}
  favorite.onclick = () => {
    const saved = favorite.getAttribute('aria-pressed') !== 'true';
    favorite.setAttribute('aria-pressed', saved);
    try { localStorage.setItem(key, String(saved)); } catch {}
  };

  const timeZone = 'Asia/Tehran';
  const clock = new Intl.DateTimeFormat('fa-IR', { timeZone, hour:'2-digit', minute:'2-digit', hour12:false });
  const calendar = new Intl.DateTimeFormat('fa-IR', { timeZone, weekday:'long', day:'numeric', month:'long' });
  function updateTime() {
    const now = new Date();
    find('time').textContent = clock.format(now);
    find('#today').textContent = calendar.format(now);
  }
  updateTime();
  setInterval(updateTime, 10000);

  const stories = [
    ['دروازهٔ ملل', 'به پیکره‌های دو سوی گذرگاه نگاه کنید. در سمت شرقی، چهرهٔ انسان، بدن گاو و بال‌های پرنده در یک پیکره جمع شده‌اند.'],
    ['کاخ تچر', 'در کاخ داریوش، قاب‌های سنگی در و پنجره هنوز برپا هستند. به سطح صیقلی سنگ‌ها دقت کنید؛ همین ویژگی باعث شده تچر را تالار آینه هم بنامند.'],
    ['پلکان سنگی', 'روی پلکان آپادانا، نمایندگان سرزمین‌های گوناگون را می‌بینید. برای تشخیص هر گروه به شکل کلاه، چین لباس و هدیه‌ای که همراه دارد نگاه کنید.'],
    ['راهنمای تخت جمشید', 'از دروازهٔ ملل شروع کنید، نقش‌های پلکان آپادانا را ببینید و بعد به کاخ تچر بروید. در هر ایستگاه یک جزئیات را با هم پیدا می‌کنیم.']
  ];
  const dialog = find('dialog');
  const next = find('.next');
  function show(index) {
    find('#story-title').textContent = stories[index][0];
    find('dialog p').textContent = stories[index][1];
    const following = [2, 3, 1, 0][index];
    next.textContent = stories[following][0] + ' ←';
    next.onclick = () => show(following);
    if (!dialog.open) dialog.showModal();
  }
  document.querySelectorAll('[data-story]').forEach(button => {
    button.onclick = () => show(Number(button.dataset.story));
  });
})();
