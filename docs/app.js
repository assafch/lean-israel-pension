(function () {
  const saved = localStorage.getItem('lang') || 'he';
  function applyLang(lang) {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === 'he' ? 'rtl' : 'ltr';
    localStorage.setItem('lang', lang);
    document.querySelectorAll('[data-he]').forEach(el => {
      el.textContent = lang === 'he' ? el.dataset.he : (el.dataset.en || el.dataset.he);
    });
    document.querySelectorAll('[data-placeholder-he]').forEach(el => {
      el.placeholder = lang === 'he' ? el.dataset.placeholderHe : (el.dataset.placeholderEn || el.dataset.placeholderHe);
    });
    const btn = document.getElementById('lang-toggle');
    if (btn) btn.textContent = lang === 'he' ? 'English' : 'עברית';
  }
  document.addEventListener('DOMContentLoaded', () => {
    applyLang(saved);
    const btn = document.getElementById('lang-toggle');
    if (btn) {
      btn.addEventListener('click', () => {
        const next = document.documentElement.lang === 'he' ? 'en' : 'he';
        applyLang(next);
      });
    }
  });
})();
