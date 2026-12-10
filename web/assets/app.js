'use strict';
(() => {
  let language = 'en';
  const button = document.getElementById('language');
  const choose = (en, tr) => language === 'tr' ? tr : en;
  const age = () => {
    const time = Date.parse(document.getElementById('observed-at').dateTime);
    const hours = (Date.now() - time) / 3600000;
    document.getElementById('freshness').textContent = !Number.isFinite(hours) || hours < -0.05
      ? choose('Timestamp could not be verified', 'Zaman damgası doğrulanamadı')
      : hours > 30 ? choose(`Stale snapshot · ${Math.floor(hours)} hours old`, `Eski kayıt · ${Math.floor(hours)} saat önce`)
        : choose(`Snapshot age: ${Math.max(0, Math.floor(hours))} hours · daily sampling`, `Kayıt yaşı: ${Math.max(0, Math.floor(hours))} saat · günlük örnekleme`);
  };
  const filter = document.getElementById('asset-filter');
  const filterRows = () => {
    let count = 0;
    document.querySelectorAll('[data-event-ticker]').forEach(row => {
      row.hidden = filter.value !== 'all' && row.dataset.eventTicker !== filter.value;
      if (!row.hidden) count++;
    });
    document.getElementById('filter-count').textContent = choose(`${count} observed differences`, `${count} gözlenen fark`);
  };
  const setLanguage = value => {
    language = value;
    document.documentElement.lang = language;
    document.querySelectorAll('span[lang]').forEach(el => { el.hidden = el.lang !== language; });
    button.textContent = choose('Türkçe', 'English');
    button.setAttribute('aria-label', choose('Switch language to Turkish', 'Dili İngilizceye değiştir'));
    age(); filterRows();
    try { localStorage.setItem('equity-language', language); } catch (_) { /* Preferences optional. */ }
  };
  button.addEventListener('click', () => setLanguage(language === 'en' ? 'tr' : 'en'));
  filter.addEventListener('change', filterRows);
  let saved; try { saved = localStorage.getItem('equity-language'); } catch (_) {}
  setLanguage(saved === 'tr' ? 'tr' : 'en');
  setInterval(age, 60000);
})();
